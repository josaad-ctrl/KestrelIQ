"""Separate internal model output from the public API contract."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

REFUSAL_MESSAGE = "The policy documents do not contain information about this."


class PolicyResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    answered: bool
    answer: str = Field(min_length=1, max_length=4000)
    evidence_ids: list[Annotated[str, Field(min_length=1)]] = Field(max_length=48)

    @field_validator("answer")
    @classmethod
    def nonblank_answer(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Answer must not be blank")
        return value

    @model_validator(mode="after")
    def consistent_evidence(self) -> "PolicyResponse":
        if self.answered != bool(self.evidence_ids):
            raise ValueError("Answered responses require evidence; refusals require none")
        if len(set(self.evidence_ids)) != len(self.evidence_ids):
            raise ValueError("Evidence IDs must be unique")
        return self


class AskRequest(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    question: str = Field(min_length=1, max_length=1000)

    @field_validator("question")
    @classmethod
    def nonblank_question(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Question must not be blank")
        return value  # Preserve the original question, including whitespace.


class Citation(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    doc_id: str = Field(min_length=1)
    section: str = Field(min_length=1)
    quote: str = Field(min_length=1)


class AskResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    question: str = Field(min_length=1, max_length=1000)
    answered: bool
    answer: str = Field(min_length=1, max_length=4000)
    citations: list[Citation]

    @model_validator(mode="after")
    def consistent_citations(self) -> "AskResponse":
        if not self.question.strip() or not self.answer.strip():
            raise ValueError("Question and answer must not be blank")
        if self.answered != bool(self.citations):
            raise ValueError("Answers require citations; refusals require none")
        return self
