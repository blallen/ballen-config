"""Compute v1 review identities from captured scope and standards inputs."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
from typing import TypedDict, cast
from unicodedata import normalize


class ScopeInput(TypedDict):
    """Fields needed from the full, live change scope."""

    contract_version: str
    status: str
    source: str
    request: dict[str, object]
    repository_identity: dict[str, object]
    comparison: dict[str, object]
    changes: list[dict[str, str | None]]
    coverage: dict[str, object]
    reviewable_diff: dict[str, object]


class ComparisonIdentity(TypedDict):
    """A resolved or unavailable comparison endpoint."""

    state: str
    value: str | None


class Source(TypedDict):
    """A pinned repository-relative file and its content hash."""

    path: str
    content_digest: str


class AdditionalSource(Source):
    """A standards file from an explicitly selected repository revision."""

    source: str
    revision: str


class Tool(TypedDict):
    """A repository-selected tool and the files used to configure it."""

    name: str
    config_sources: list[Source]


class LocalInventory(TypedDict):
    """Canonical input groups for the local standards reference."""

    instruction_sources: list[Source]
    standards_sources: list[Source]
    selected_tools: list[Tool]


def normalize_json(value: object) -> object:
    """Normalize text without changing the semantic order of arrays."""
    if isinstance(value, str):
        return normalize("NFC", value)
    if isinstance(value, list):
        return [normalize_json(item) for item in value]
    if isinstance(value, dict):
        return {
            normalize("NFC", key): normalize_json(item) for key, item in value.items()
        }
    return value


def digest(material: object) -> str:
    """Hash the v1 canonical JSON representation."""
    encoded = json.dumps(
        normalize_json(material),
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode()
    return hashlib.sha256(encoded).hexdigest()


def scope_identities(scope: ScopeInput) -> dict[str, object]:
    """Compute a fingerprint and scope ID from a live capture."""
    if scope["contract_version"] != "v1":
        raise ValueError("Unsupported scope contract")
    mode = scope["request"]["mode"]
    comparison = dict(scope["comparison"])
    bases = sorted(
        cast(list[ComparisonIdentity], comparison["base_identities"]),
        key=lambda base: base["value"] or "",
    )
    comparison["base_identities"] = bases
    changes = sorted(
        scope["changes"],
        key=lambda item: tuple(
            normalize("NFC", item[key] or "")
            for key in ("path", "previous_path", "change_type")
        ),
    )
    fingerprint = None
    if scope["status"] != "blocked":
        fingerprint = digest(
            {
                "source": scope["source"],
                "mode": mode,
                "base_identities": [
                    base["value"] for base in bases if base["state"] == "resolved"
                ],
                "changes": changes,
                "diff_coverage": scope["coverage"],
            }
        )
    material = {
        "contract_version": scope["contract_version"],
        "source": scope["source"],
        "mode": mode,
        "repository_identity": {
            key: scope["repository_identity"][key] for key in ("state", "value")
        },
        "comparison": comparison,
        "workspace_fingerprint": fingerprint,
        "diff_digest": scope["reviewable_diff"]["digest"],
        "coverage": scope["coverage"],
    }
    return {"workspace_fingerprint": fingerprint, "scope_identity": digest(material)}


def file_path(source: Source) -> str:
    """Return a normalized repository-relative file path for ordering."""
    path = normalize("NFC", source["path"])
    if (
        not path
        or PurePosixPath(path).is_absolute()
        or ".." in PurePosixPath(path).parts
    ):
        raise ValueError("Expected a repository-relative source path")
    return path


def standards_identities(
    local: LocalInventory, additional: list[AdditionalSource]
) -> dict[str, object]:
    """Return ordered input material and both standards references."""
    ordered_local: LocalInventory = {
        "instruction_sources": local["instruction_sources"],
        "standards_sources": local["standards_sources"],
        "selected_tools": [
            {
                "name": tool["name"],
                "config_sources": sorted(tool["config_sources"], key=file_path),
            }
            for tool in sorted(local["selected_tools"], key=lambda tool: tool["name"])
        ],
    }
    groups: dict[tuple[str, str], list[AdditionalSource]] = {}
    for item in additional:
        groups.setdefault((item["source"], item["revision"]), []).append(item)
    ordered_additional = [
        item for group in groups.values() for item in sorted(group, key=file_path)
    ]
    local_ref = digest(ordered_local)
    combined = {
        "local_inventory_ref": local_ref,
        "additional_standards": ordered_additional,
    }
    return {
        "local_inventory": ordered_local,
        **combined,
        "standards_inventory_ref": digest(combined)
        if ordered_additional
        else local_ref,
    }


def main() -> None:
    """Compute or check identities without modifying evidence files."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=("scope", "standards"))
    parser.add_argument("input", type=Path)
    parser.add_argument(
        "--check", action="store_true", help="require matching recorded fields"
    )
    options = parser.parse_args()
    try:
        data = json.loads(options.input.read_text(encoding="utf-8"))
        if options.kind == "scope":
            result = scope_identities(cast(ScopeInput, data))
        else:
            result = standards_identities(
                data["local_inventory"], data["additional_standards"]
            )
        if options.check:
            mismatched = [
                field for field, value in result.items() if data.get(field) != value
            ]
            if mismatched:
                parser.error("Canonical fields differ: " + ", ".join(mismatched))
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
        parser.error(
            f"Cannot compute {options.kind} identities ({type(error).__name__})"
        )
    print(json.dumps(normalize_json(result), ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
