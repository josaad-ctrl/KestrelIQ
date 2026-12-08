"""Stage 05 orchestration returning an internal draft, not a public API response."""

import asyncio
from dataclasses import dataclass

from app.document_loader import PolicySection
from app.citations import CitationResolver, extract_evidence
from app.llm import GeminiGenerator, GenerationTimeout
from app.retriever import Retriever
from app.schemas import AskResponse, PolicyResponse


@dataclass(frozen=True)
class DraftAnswer:
    question: str
    response: PolicyResponse
    evidence: tuple[PolicySection, ...]


class PolicyAssistant:
    def __init__(self, retriever: Retriever, generator: GeminiGenerator, timeout: float = 45):
        self.retriever = retriever
        self.generator = generator
        self.timeout = timeout

    async def ask(self, question: str) -> DraftAnswer:
        try:
            async with asyncio.timeout(self.timeout):
                # CPU encoding is synchronous, so keep it off the async event loop.
                hits = await asyncio.to_thread(self.retriever.retrieve, question)
                evidence = extract_evidence([hit.section for hit in hits])
                response = await self.generator.generate(question, evidence)
                return DraftAnswer(question=question, response=response, evidence=evidence)
        except TimeoutError:
            raise GenerationTimeout("Assistant request timed out") from None


class GroundedAssistant:
    """Resolve the internal draft to the public schema within the total budget."""

    def __init__(self, assistant: PolicyAssistant, resolver: CitationResolver):
        self.assistant = assistant
        self.resolver = resolver

    async def ask(self, question: str) -> AskResponse:
        try:
            async with asyncio.timeout(self.assistant.timeout):
                draft = await self.assistant.ask(question)
                return self.resolver.resolve(draft.question, draft.response, draft.evidence)
        except TimeoutError:
            raise GenerationTimeout("Assistant request timed out") from None

    async def aclose(self) -> None:
        await self.assistant.generator.aclose()
