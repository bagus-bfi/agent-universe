"""Shared parsing primitives for generated PRD implementation dossiers."""

from dataclasses import dataclass
from pathlib import Path
import re


ENTITY_HEADING = re.compile(
    r"(?m)^(?P<marks>#{1,6})\s+(?P<id>(?:FSD|TRD|ALIGN|US|REQ|AC|TEST|DEC|TASK|Q)-\d{3})\s*:\s*(?P<title>.+?)\s*$"
)
FIELD = re.compile(r"(?m)^\*\*(?P<name>[^*]+):\*\*\s*(?P<value>.*)$")
ANY_ID = re.compile(r"\b(?:FSD|TRD|ALIGN|US|REQ|AC|TEST|DEC|TASK|Q)-\d{3}\b")


@dataclass(frozen=True)
class Entity:
    entity_id: str
    title: str
    path: Path
    fields: dict[str, str]
    body: str


def parse_field(body: str, name: str) -> str | None:
    """Return a bold-labelled field value, matching the label case-insensitively."""
    return next(
        (
            match.group("value").strip()
            for match in FIELD.finditer(body)
            if match.group("name").strip().casefold() == name.casefold()
        ),
        None,
    )


def extract_ids(text: str) -> set[str]:
    """Extract all supported stable entity identifiers from Markdown text."""
    return set(ANY_ID.findall(text))


def normalize_body(text: str) -> str:
    """Normalize case and whitespace for stable content comparisons."""
    return " ".join(text.casefold().split())


def split_entity_sections(path: Path) -> list[Entity]:
    """Split a Markdown file into stable-ID entity sections."""
    text = path.read_text(encoding="utf-8")
    matches = list(ENTITY_HEADING.finditer(text))
    entities: list[Entity] = []
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        body = text[match.end() : end].strip()
        fields = {
            item.group("name").strip(): item.group("value").strip()
            for item in FIELD.finditer(body)
        }
        entities.append(Entity(match.group("id"), match.group("title").strip(), path, fields, body))
    return entities
