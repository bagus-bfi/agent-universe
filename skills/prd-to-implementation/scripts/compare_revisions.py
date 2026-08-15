"""Compare immutable PRD-to-implementation dossier revisions."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from dossier_common import Entity, normalize_body, parse_field, split_entity_sections


COMPARABLE_PREFIXES = {"FSD", "TRD", "ALIGN", "US", "REQ", "AC", "TEST", "DEC", "TASK"}
SOURCE_DECLARATION_FIELDS = (
    "FSD supplied",
    "Selected FSD",
    "Linked PRD",
    "TRD supplied",
    "TRD alignment status",
)
REPOSITORY_FINGERPRINT_FIELDS = ("Root", "Branch", "Commit SHA", "Dirty status")


def compare_revisions(old_revision: Path, new_revision: Path) -> dict[str, object]:
    """Return a deterministic, mechanical delta between two dossier revisions."""
    old_path = Path(old_revision)
    new_path = Path(new_revision)
    old_entities = _entities_by_id(old_path)
    new_entities = _entities_by_id(new_path)

    old_ids = set(old_entities)
    new_ids = set(new_entities)
    shared_ids = old_ids & new_ids

    modified = sorted(
        entity_id
        for entity_id in shared_ids
        if _entity_signature(old_entities[entity_id]) != _entity_signature(new_entities[entity_id])
    )
    moved = sorted(
        entity_id
        for entity_id in shared_ids
        if _normalized_field(old_entities[entity_id], "User stories")
        != _normalized_field(new_entities[entity_id], "User stories")
    )

    return {
        "old_revision": str(old_path),
        "new_revision": str(new_path),
        "added": sorted(new_ids - old_ids),
        "removed": sorted(old_ids - new_ids),
        "modified": modified,
        "moved": moved,
        "unchanged": sorted(shared_ids - set(modified)),
        "source_metadata_changed": _source_metadata_changed(old_path, new_path),
    }


def _entities_by_id(revision: Path) -> dict[str, Entity]:
    entities: dict[str, Entity] = {}
    for path in sorted(revision.rglob("*.md")):
        for entity in split_entity_sections(path):
            prefix = entity.entity_id.split("-", 1)[0]
            if prefix in COMPARABLE_PREFIXES:
                entities[entity.entity_id] = entity
    return entities


def _entity_signature(entity: Entity) -> str:
    return normalize_body(f"{entity.title}\n{entity.body}")


def _normalized_field(entity: Entity, name: str) -> str:
    return normalize_body(parse_field(entity.body, name) or "")


def _source_metadata_changed(old_revision: Path, new_revision: Path) -> bool:
    return _normalized_manifest(old_revision) != _normalized_manifest(new_revision)


def _normalized_manifest(revision: Path) -> str:
    manifest_path = revision / "00-source-manifest.md"
    if not manifest_path.is_file():
        return ""
    content = manifest_path.read_text(encoding="utf-8")
    declarations = tuple(
        (field, normalize_body(parse_field(content, field) or ""))
        for field in SOURCE_DECLARATION_FIELDS
    )
    repository = tuple(
        (field, normalize_body(parse_field(content, field) or ""))
        for field in REPOSITORY_FINGERPRINT_FIELDS
    )
    return repr((declarations, _product_source_rows(content), repository))


def _product_source_rows(manifest: str) -> tuple[tuple[str, ...], ...]:
    lines = manifest.splitlines()
    start = next(
        (index + 1 for index, line in enumerate(lines) if line.strip().casefold() == "## product sources"),
        None,
    )
    if start is None:
        return ()
    end = next((index for index in range(start, len(lines)) if lines[index].startswith("## ")), len(lines))
    rows: list[tuple[str, ...]] = []
    for line in lines[start:end]:
        stripped = line.strip()
        if not (stripped.startswith("|") and stripped.endswith("|")):
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if not cells or cells[0].casefold() == "role" or all(set(cell) <= {"-", ":"} for cell in cells):
            continue
        rows.append(tuple(normalize_body(cell) for cell in cells))
    return tuple(rows)


def main() -> int:
    """Print a JSON revision delta for two existing dossier directories."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("old_revision", type=Path)
    parser.add_argument("new_revision", type=Path)
    parser.add_argument("--indent", type=int, default=2)
    args = parser.parse_args()

    for path in (args.old_revision, args.new_revision):
        if not path.is_dir():
            parser.error(f"revision directory does not exist: {path}")

    print(json.dumps(compare_revisions(args.old_revision, args.new_revision), indent=args.indent, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
