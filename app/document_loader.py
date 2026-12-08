"""Parse policy sections while retaining exact character spans for citations."""

import re
from dataclasses import dataclass
from pathlib import Path

DOCUMENT_TITLE = re.compile(r"^# ([^\r\n]+)", re.MULTILINE)
SECTION_HEADING = re.compile(r"^##[ \t]+(\d+)\.[ \t]+([^\r\n]+)", re.MULTILINE)
TOP_LEVEL_HEADING = re.compile(r"^##(?:[ \t]+|$)", re.MULTILINE)


@dataclass(frozen=True)
class PolicySection:
    doc_id: str
    document_title: str
    section: str
    section_title: str
    text: str
    source_start: int
    source_end: int

    @property
    def chunk_id(self) -> str:
        return f"{self.doc_id}#{self.section}"

    @property
    def embedding_text(self) -> str:
        """Enrich search input without altering the original citation text."""
        return f"{self.document_title}\n{self.text}"


def parse_document(path: Path) -> list[PolicySection]:
    # Reading bytes avoids newline conversion, keeping source spans exact.
    source = path.read_bytes().decode("utf-8")
    titles = list(DOCUMENT_TITLE.finditer(source))
    headings = list(SECTION_HEADING.finditer(source))
    if len(titles) != 1 or not titles[0].group(1).strip():
        raise ValueError(f"{path.name}: expected one document title")
    if not headings:
        raise ValueError(f"{path.name}: no numbered sections")
    if titles[0].start() >= headings[0].start():
        raise ValueError(f"{path.name}: document title must precede sections")
    if len(headings) != len(list(TOP_LEVEL_HEADING.finditer(source))):
        raise ValueError(f"{path.name}: malformed section heading")
    sections = []
    seen = set()
    for index, heading in enumerate(headings):
        number, title = heading.groups()
        identity = int(number)
        if identity < 1 or identity in seen or not title.strip():
            raise ValueError(f"{path.name}: invalid or duplicate section number")
        seen.add(identity)
        end = headings[index + 1].start() if index + 1 < len(headings) else len(source)
        if not source[heading.end():end].strip():
            raise ValueError(f"{path.name}: empty section {number}")
        sections.append(PolicySection(
            doc_id=path.stem,
            document_title=titles[0].group(1).strip(),
            section=number,
            section_title=title.strip(),
            text=source[heading.start():end],
            source_start=heading.start(),
            source_end=end,
        ))
    return sections


def load_policies(directory: Path) -> list[PolicySection]:
    """Load only direct Markdown children of the explicit policy directory."""
    if not directory.is_dir():
        raise ValueError("Policy directory does not exist")
    paths = sorted(directory.glob("*.md"))
    if not paths:
        raise ValueError("Policy directory contains no Markdown documents")
    sections = [section for path in paths for section in parse_document(path)]
    identifiers = [section.chunk_id for section in sections]
    if len(set(identifiers)) != len(identifiers):
        raise ValueError("Duplicate policy section identifiers")
    return sections
