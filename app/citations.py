"""Select exact source excerpts and resolve model IDs to trusted citations."""

import re
from dataclasses import dataclass
from typing import Sequence

from app.document_loader import PolicySection
from app.llm import InvalidGeneration
from app.schemas import AskResponse, Citation, PolicyResponse, REFUSAL_MESSAGE


@dataclass(frozen=True)
class EvidenceItem(PolicySection):
    evidence_number: int

    @property
    def chunk_id(self) -> str:
        return f"{self.doc_id}#{self.section}:E{self.evidence_number:02}"


def extract_evidence(sections: Sequence[PolicySection]) -> tuple[EvidenceItem, ...]:
    """Keep each paragraph/bullet and its continuation lines as an exact span."""
    items = []
    for section in sections:
        blocks = []
        start = None
        position = 0
        for line in section.text.splitlines(keepends=True):
            heading = bool(re.match(r"^#{1,6}\s", line))
            blank = not line.strip()
            bullet = bool(re.match(r"^\s*[-*+]\s", line))
            if heading or blank or bullet:
                if start is not None:
                    blocks.append((start, position))
                    start = None
            if not heading and not blank and start is None:
                start = position
            position += len(line)
        if start is not None:
            blocks.append((start, len(section.text)))
        for number, (start, end) in enumerate(blocks, 1):
            while start < end and section.text[start].isspace():
                start += 1
            while end > start and section.text[end - 1].isspace():
                end -= 1
            if start == end:
                continue
            items.append(EvidenceItem(
                doc_id=section.doc_id, document_title=section.document_title,
                section=section.section, section_title=section.section_title,
                text=section.text[start:end],
                source_start=section.source_start + start,
                source_end=section.source_start + end,
                evidence_number=number,
            ))
    if len({item.chunk_id for item in items}) != len(items):
        raise InvalidGeneration("Duplicate evidence identifiers")
    return tuple(items)


class CitationResolver:
    def __init__(self, sections: Sequence[PolicySection]):
        self.sections = {section.chunk_id: section for section in sections}
        if not sections or len(self.sections) != len(sections):
            raise ValueError("Citation corpus must contain unique policy sections")

    def resolve(self, question: str, result: PolicyResponse,
                evidence: Sequence[PolicySection]) -> AskResponse:
        by_id = {item.chunk_id: item for item in evidence}
        if len(by_id) != len(evidence):
            raise InvalidGeneration("Duplicate citation evidence")
        citations = []
        seen = set()
        for evidence_id in result.evidence_ids:
            item = by_id.get(evidence_id)
            if item is None:
                raise InvalidGeneration("Citation evidence is unknown")
            source = self.sections.get(f"{item.doc_id}#{item.section}")
            if source is None:
                raise InvalidGeneration("Citation document or section is unknown")
            start = item.source_start - source.source_start
            end = item.source_end - source.source_start
            if (not 0 <= start < end <= len(source.text)
                    or source.text[start:end] != item.text
                    or not item.text.strip()
                    or item.document_title != source.document_title
                    or item.section_title != source.section_title):
                raise InvalidGeneration("Citation does not match its original source span")
            key = (item.doc_id, item.section, item.text)
            if key not in seen:
                citations.append(Citation(doc_id=item.doc_id, section=item.section, quote=item.text))
                seen.add(key)
        return AskResponse(
            question=question, answered=result.answered,
            answer=result.answer if result.answered else REFUSAL_MESSAGE,
            citations=citations,
        )
