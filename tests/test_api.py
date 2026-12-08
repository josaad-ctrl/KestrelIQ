import asyncio
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import httpx2
import pytest
from fastapi.testclient import TestClient

from app.assistant import GroundedAssistant, PolicyAssistant
from app.citations import CitationResolver
from app.config import get_settings
from app.document_loader import PolicySection
from app.llm import GeminiGenerator, GenerationError, GenerationTimeout
from app.main import create_app
from app.schemas import AskResponse, REFUSAL_MESSAGE
from app.vector_store import SearchHit


@pytest.fixture
def service():
    async def answer(question):
        return AskResponse(question=question, answered=False, answer=REFUSAL_MESSAGE, citations=[])

    return SimpleNamespace(ask=AsyncMock(side_effect=answer), aclose=AsyncMock())


@pytest.fixture
def client(service):
    with TestClient(create_app(lambda settings: service), raise_server_exceptions=False) as client:
        yield client


def test_health_contract_and_lifecycle(service):
    factory = Mock(return_value=service)
    app = create_app(factory)
    with TestClient(app) as client:
        for _ in range(2):
            response = client.get("/health")
            assert response.status_code == 200
            assert response.json() == {"status": "ok"}
            assert response.headers["content-type"] == "application/json"
        client.post("/ask", json={"question": "Q"})
        factory.assert_called_once()
    service.aclose.assert_awaited_once()
    assert app.state.service is None


def test_health_does_not_claim_ready_before_startup(service):
    with TestClient(create_app(lambda settings: service)) as client:
        client.app.state.service = None
        response = client.get("/health")
        assert response.status_code == 503
        assert response.json() == {"error": "Service not ready"}


@pytest.mark.parametrize("question", ["x", "x" * 1000, "🙂" * 1000, "  Original question  "])
def test_valid_input_boundaries_and_exact_echo(client, question):
    response = client.post("/ask", json={"question": question})
    assert response.status_code == 200
    assert response.json() == {"question": question, "answered": False,
                               "answer": REFUSAL_MESSAGE, "citations": []}
    assert response.headers["content-type"] == "application/json"


@pytest.mark.parametrize("body", [
    {}, {"question": None}, {"question": 1}, {"question": True},
    {"question": 1.5}, {"question": []}, {"question": {}},
    {"question": ""}, {"question": " \n\t"}, {"question": "x" * 1001},
    {"question": "Q", "extra": 1}, [], "question", None,
])
def test_invalid_inputs_have_short_json_errors_without_provider_call(client, service, body):
    response = client.post("/ask", json=body)
    assert response.status_code == 422
    assert set(response.json()) == {"error"}
    assert response.headers["content-type"] == "application/json"
    service.ask.assert_not_called()


def test_malformed_json(client, service):
    response = client.post("/ask", content=b'{"question":', headers={"Content-Type": "application/json"})
    assert response.status_code == 422 and set(response.json()) == {"error"}
    service.ask.assert_not_called()


@pytest.mark.parametrize("error", [GenerationError("sensitive details"),
                                  GenerationTimeout("sensitive details"), RuntimeError("sensitive details")])
def test_failures_are_500_not_refusals(client, service, error):
    service.ask.side_effect = error
    response = client.post("/ask", json={"question": "Q"})
    assert response.status_code == 500
    assert set(response.json()) == {"error"}
    assert "sensitive" not in response.text


def test_response_validation_failure_is_sanitized(client, service):
    service.ask.side_effect = None
    service.ask.return_value = {"question": "Q", "answered": True, "answer": "A", "citations": []}
    response = client.post("/ask", json={"question": "Q"})
    assert response.status_code == 500
    assert response.json() == {"error": "Internal service failure"}


def test_startup_failure_is_not_served_and_is_sanitized():
    factory = Mock(side_effect=RuntimeError("sensitive startup details"))
    with pytest.raises(RuntimeError, match="initialization failed") as exc:
        with TestClient(create_app(factory)):
            pytest.fail("Startup should not complete")
    assert "sensitive" not in str(exc.value)


def test_http_deadline_cancels_slow_service(service):
    async def slow(question):
        await asyncio.sleep(10)

    service.ask.side_effect = slow
    settings = replace(get_settings(), request_timeout=0.02)
    with TestClient(create_app(lambda config: service, settings=settings)) as client:
        response = client.post("/ask", json={"question": "Q"})
    assert response.status_code == 500
    assert response.json() == {"error": "Request timed out"}


def test_deadline_includes_slow_body_read(service):
    async def scenario():
        settings = replace(get_settings(), request_timeout=0.02)
        app = create_app(lambda config: service, settings=settings)

        async def body():
            await asyncio.sleep(10)
            yield b'{"question":"Q"}'

        async with app.router.lifespan_context(app):
            async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app), base_url="http://test") as client:
                response = await client.post("/ask", content=body(), headers={"Content-Type": "application/json"})
        assert response.status_code == 500
        assert response.json() == {"error": "Request timed out"}
        service.ask.assert_not_called()

    asyncio.run(scenario())


def test_real_pipeline_answer_and_malformed_provider_output():
    section = PolicySection("policy", "Policy", "1", "Rule", "A policy rule.", 0, 14)
    retriever = Mock()
    retriever.retrieve.return_value = [SearchHit(section, 0.5)]
    create = AsyncMock(return_value=SimpleNamespace(status="completed", output_text=
        '{"answered":true,"answer":"A policy rule.","evidence_ids":["policy#1:E01"]}'))
    sdk = SimpleNamespace(aio=SimpleNamespace(interactions=SimpleNamespace(create=create), aclose=AsyncMock()), close=Mock())
    generator = GeminiGenerator(sdk, get_settings())
    grounded = GroundedAssistant(PolicyAssistant(retriever, generator), CitationResolver([section]))
    with TestClient(create_app(lambda config: grounded)) as client:
        response = client.post("/ask", json={"question": "  Q  "})
        assert response.status_code == 200
        assert response.json() == {"question": "  Q  ", "answered": True, "answer": "A policy rule.",
                                   "citations": [{"doc_id": "policy", "section": "1", "quote": "A policy rule."}]}
        create.return_value.output_text = '{"answered":true,"answer":"A","evidence_ids":["invented"]}'
        failure = client.post("/ask", json={"question": "Q"})
        assert failure.status_code == 500 and set(failure.json()) == {"error"}
        create.return_value.output_text = "malformed JSON"
        assert client.post("/ask", json={"question": "Q"}).status_code == 500
