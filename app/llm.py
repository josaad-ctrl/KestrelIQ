"""Async Gemini requests with strict output validation and bounded deadlines."""

import asyncio
import logging
from typing import Sequence

from google import genai
from google.genai import types
# SDK 3.7.0 keeps Interactions transport exceptions in this pinned private module.
from google.genai._interactions_errors import APIConnectionError, APITimeoutError
from pydantic import ValidationError

from app.config import Settings, get_gemini_api_key
from app.document_loader import PolicySection
from app.prompts import SYSTEM_INSTRUCTION, build_prompt
from app.schemas import PolicyResponse, REFUSAL_MESSAGE

logger = logging.getLogger(__name__)


class GenerationError(RuntimeError):
    """Sanitized technical failure; never turn this into a policy refusal."""


class GenerationTimeout(GenerationError):
    pass


class InvalidGeneration(GenerationError):
    pass


class GeminiGenerator:
    def __init__(self, client: genai.Client, settings: Settings):
        self.client = client
        self.settings = settings

    @classmethod
    def from_settings(cls, settings: Settings) -> "GeminiGenerator":
        client = genai.Client(
            api_key=get_gemini_api_key(), vertexai=False, enterprise=False,
            http_options=types.HttpOptions(
                timeout=int(settings.llm_timeout * 1000),
                retry_options=types.HttpRetryOptions(attempts=1),
            ),
        )
        return cls(client, settings)

    async def generate(self, question: str, evidence: Sequence[PolicySection]) -> PolicyResponse:
        prompt = build_prompt(question, evidence)
        schema = PolicyResponse.model_json_schema()
        # Combining long ID enums with large bounded strings/arrays can exceed
        # Gemini's grammar-state limit. Keep bounds in local Pydantic validation.
        schema["properties"]["answer"] = {"type": "string"}
        schema["properties"]["evidence_ids"] = {
            "type": "array", "items": {"type": "string", "enum": [item.chunk_id for item in evidence]},
        }
        try:
            async with asyncio.timeout(self.settings.llm_timeout):
                deadline = asyncio.get_running_loop().time() + self.settings.llm_timeout
                for attempt in range(2):
                    try:
                        interaction = await self.client.aio.interactions.create(
                            model=self.settings.llm_model,
                            input=prompt,
                            system_instruction=SYSTEM_INSTRUCTION,
                            response_format={
                                "type": "text", "mime_type": "application/json",
                                "schema": schema,
                            },
                            generation_config={
                                "temperature": self.settings.llm_temperature,
                                "max_output_tokens": 1200,
                            },
                            tools=[], store=False, background=False,
                            automatic_continuation=False,
                            timeout=max(0.001, deadline - asyncio.get_running_loop().time()),
                        )
                        break
                    except Exception as exc:
                        status = getattr(exc, "status_code", None)
                        if type(status) is not int:
                            status = getattr(exc, "code", None)
                        transient_status = type(status) is int and status in (502, 503)
                        transient_connection = isinstance(exc, APIConnectionError) and not isinstance(exc, APITimeoutError)
                        if (transient_status or transient_connection) and attempt == 0:
                            logger.warning("Transient Gemini failure type=%s status=%s; retrying once within deadline",
                                           type(exc).__name__, status if type(status) is int else "unavailable")
                            await asyncio.sleep(0.5)
                            continue
                        raise
        except (TimeoutError, APITimeoutError):
            raise GenerationTimeout("Model request timed out") from None
        except Exception as exc:
            # Provider exception text can contain sensitive URLs or headers.
            status = getattr(exc, "status_code", None)
            if type(status) is not int:
                status = getattr(exc, "code", None)
            logger.warning("Gemini request failed: type=%s status=%s", type(exc).__name__,
                           status if type(status) is int else "unavailable")
            raise GenerationError("Model provider request failed") from None
        if getattr(interaction, "status", None) != "completed":
            logger.warning("Gemini returned a non-completed interaction")
            raise GenerationError("Model did not complete the request")
        try:
            result = PolicyResponse.model_validate_json(interaction.output_text)
        except (ValidationError, TypeError, ValueError, AttributeError):
            logger.warning("Gemini returned invalid structured output")
            raise InvalidGeneration("Model returned invalid structured output") from None
        allowed = {item.chunk_id for item in evidence}
        if not set(result.evidence_ids) <= allowed:
            logger.warning("Gemini referenced evidence outside its supplied context")
            raise InvalidGeneration("Model referenced unknown evidence")
        if not result.answered:
            # A refusal must never pass through an appended guess from the model.
            return PolicyResponse(answered=False, answer=REFUSAL_MESSAGE, evidence_ids=[])
        return result

    async def aclose(self) -> None:
        try:
            await self.client.aio.aclose()
        finally:
            self.client.close()
