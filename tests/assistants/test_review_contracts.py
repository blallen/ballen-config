"""Structural tests for portable review-foundation contract fixtures."""

import hashlib
import json
import re
import subprocess
import sys
import unicodedata
from collections.abc import Mapping
from pathlib import Path, PurePosixPath
from typing import Any, Final
from urllib.parse import urlsplit

import pytest

_SHA256_PATTERN: Final[re.Pattern[str]] = re.compile(r"^[0-9a-f]{64}$")
_EXAMPLE_TOP_LEVEL_KEYS: Final[frozenset[str]] = frozenset(
    {
        "contract_version",
        "status",
        "source",
        "request",
        "repository_identity",
        "comparison",
        "workspace_fingerprint",
        "changes",
        "reviewable_diff",
        "coverage",
        "diagnostics",
        "scope_identity",
    }
)
_REVIEW_RESULT_TOP_LEVEL_KEYS: Final[frozenset[str]] = frozenset(
    {
        "contract_version",
        "reviewer",
        "scope_identity",
        "standards_inventory_ref",
        "applicability",
        "outcome",
        "coverage",
        "findings",
        "skips",
        "commands",
        "summary",
    }
)
_SELF_REVIEW_RESULT_TOP_LEVEL_KEYS: Final[frozenset[str]] = frozenset(
    {
        "contract_version",
        "result_id",
        "created_at",
        "result_digest",
        "repository_identity",
        "scope",
        "standards_inventory_ref",
        "reviewers",
        "findings",
        "commands",
        "skips",
        "diagnostics",
        "summary",
    }
)
_SELF_REVIEWER_ORDER: Final[tuple[str, ...]] = (
    "review-project-standards",
    "review-project-quality",
    "review-project-tests",
    "review-python-types",
)
_SELF_REVIEWER_NAMES: Final[frozenset[str]] = frozenset(_SELF_REVIEWER_ORDER)
_REMEDIATION_CASE_DIAGNOSTICS: Final[dict[str, str]] = {
    "valid_selected_finding": "ok",
    "prefix_selection": "ok",
    "missing_sibling": "artifact_path_invalid",
    "short_prefix_selection": "selected_finding_unknown",
    "malformed_json": "artifact_json_malformed",
    "result_digest_mismatch": "artifact_result_digest_mismatch",
    "finding_id_tamper": "artifact_finding_id_mismatch",
    "repository_identity_unavailable": "repository_identity_unavailable",
    "repository_identity_mismatch": "repository_identity_mismatch",
    "stale_workspace_fingerprint": "workspace_fingerprint_mismatch",
    "standards_inventory_changed": "standards_inventory_changed",
    "broader_than_finding": "remediation_broader_than_finding",
}
_REMEDIATION_SUPPLEMENTAL_DIAGNOSTICS: Final[dict[str, str]] = {
    "rehashed_out_of_scope_path": "selected_finding_scope_mismatch",
    "rehashed_in_scope_wrong_location": "finding_evidence_not_reproduced",
}
_REMEDIATION_PROCEED_CASES: Final[frozenset[str]] = frozenset(
    {"valid_selected_finding", "prefix_selection"}
)
_FINDING_SELECTION_PATTERN: Final[re.Pattern[str]] = re.compile(r"^[0-9a-f]{1,64}$")
_FINDING_PREFIX_LENGTH: Final[int] = 12
_REMEDIATION_DIAGNOSTIC_VOCABULARY: Final[frozenset[str]] = frozenset(
    {
        "ok",
        "artifact_path_invalid",
        "artifact_json_malformed",
        "artifact_contract_unsupported",
        "artifact_structure_invalid",
        "artifact_result_id_mismatch",
        "artifact_result_digest_mismatch",
        "artifact_finding_id_mismatch",
        "repository_identity_unavailable",
        "repository_identity_mismatch",
        "scope_identity_mismatch",
        "workspace_fingerprint_mismatch",
        "standards_inventory_changed",
        "selection_invalid",
        "selected_finding_unknown",
        "selected_finding_ambiguous",
        "selected_finding_scope_mismatch",
        "finding_evidence_not_reproduced",
        "remediation_broader_than_finding",
        "verification_incomplete",
        "fresh_review_incomplete",
    }
)
_SELF_REVIEW_SEVERITY_HEADINGS: Final[dict[str, str]] = {
    "blocker": "Blockers",
    "actionable": "Actionable",
    "advisory": "Advisories",
}
_UTC_RFC3339_PATTERN: Final[re.Pattern[str]] = re.compile(
    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$"
)
_REMOTE_CASE_NAMES: Final[frozenset[str]] = frozenset(
    {
        "single_remote",
        "tracked_upstream",
        "origin_fallback",
        "ambiguous_multi_remote",
        "ambiguous_tracked_remotes",
        "no_remote",
    }
)
_CHANGE_TYPES: Final[frozenset[str]] = frozenset({"add", "modify", "delete", "rename"})
_CONTENT_KINDS: Final[frozenset[str]] = frozenset(
    {"text", "binary", "symlink", "submodule", "conflict", "unknown"}
)
_DIFF_STATES: Final[frozenset[str]] = frozenset(
    {"complete", "binary-marker", "unavailable"}
)
_COVERAGE_STATES: Final[frozenset[str]] = frozenset(
    {"complete", "partial", "unavailable"}
)
_PROHIBITED_KEY_TERMS: Final[frozenset[str]] = frozenset(
    {
        "api_key",
        "auth",
        "absolute_path",
        "credential",
        "credentials",
        "raw_diff",
        "raw_output",
        "command_output",
        "session",
        "sessions",
        "secret",
        "token",
        "trust",
    }
)


@pytest.fixture
def change_scope_reference_root(repo_root: Path) -> Path:
    """Return the canonical change-scope reference directory."""
    return repo_root / "assistants/shared/skills/resolve-change-scope/references"


@pytest.fixture
def self_review_example_path(repo_root: Path) -> Path:
    """Return the canonical self-review example JSON path."""
    return (
        repo_root
        / "assistants/shared/skills/conduct-self-review/references"
        / "self-review-result.example.json"
    )


def _load_json(path: Path) -> dict[str, Any]:
    """Load a JSON object from a contract fixture."""
    loaded = json.loads(path.read_text())
    assert isinstance(loaded, dict)
    return loaded


def _render_finding_location(finding: dict[str, Any]) -> str:
    """Render the contract's human location for one finding."""
    if finding["path"] is None:
        return "repository"
    start = finding["location"]["start_line"]
    end = finding["location"]["end_line"]
    return f"{finding['path']}:{start}" + ("" if start == end else f"-{end}")


def _render_self_review_markdown(result: dict[str, Any], json_name: str) -> list[str]:
    """Render the artifact contract's Markdown template for the example's cases."""
    assert result["diagnostics"] == []
    assert all(reviewer["outcome"] == "completed" for reviewer in result["reviewers"])
    counts = result["summary"]["counts"]
    scope = result["scope"]
    lines = [
        f"# Self-review: {result['summary']['verdict']}",
        "",
        f"- Findings: {counts['blocker']} blocker, "
        f"{counts['actionable']} actionable, {counts['advisory']} advisory",
        f"- Scope: {scope['status']}, {scope['source']}, "
        f"{len(scope['changed_paths'])} changed paths, "
        f"scope `{scope['scope_identity'][:12]}`",
        f"- Result: `{result['result_id'][:12]}` ([machine result]({json_name}))",
        "",
        "## Limitations",
        "",
        *(
            [
                f"- `{skip['check']}` ({skip['effect']}): {skip['reason']}"
                for skip in result["skips"]
            ]
            or ["None."]
        ),
    ]
    for severity, heading in _SELF_REVIEW_SEVERITY_HEADINGS.items():
        findings = [
            finding for finding in result["findings"] if finding["severity"] == severity
        ]
        if not findings:
            continue
        lines += ["", f"## {heading}", ""]
        for index, finding in enumerate(findings):
            if index:
                lines.append("")
            category = finding["category"]
            if finding["rule"] is not None:
                category += f"/`{finding['rule']}`"
            lines += [
                f"### `{finding['finding_id'][:12]}` "
                f"`{_render_finding_location(finding)}` "
                f"· {category} "
                f"· {', '.join(finding['contributors'])}",
                "",
                "**What is wrong**",
                "",
                *finding["evidence"].splitlines(),
            ]
            if finding["remediation"] is not None:
                lines += [
                    "",
                    "**How to fix**",
                    "",
                    *finding["remediation"].splitlines(),
                ]
    lines += [
        "",
        "## Coverage",
        "",
        "| Reviewer | Applicability | Outcome | Checks |",
        "| --- | --- | --- | --- |",
    ]
    for reviewer in result["reviewers"]:
        checks = ", ".join(
            f"{check['check']}: {check['completion']}"
            for check in reviewer["coverage"]["checks"]
        )
        lines.append(
            f"| {reviewer['reviewer']} | {reviewer['applicability']} "
            f"| {reviewer['outcome']} | {checks} |"
        )
    return lines


def _canonical_sha256(material: object) -> str:
    """Hash canonical UTF-8 JSON with the contract's stable encoding."""
    encoded = json.dumps(
        _normalize_canonical_value(material),
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode()
    return hashlib.sha256(encoded).hexdigest()


def _normalize_canonical_value(value: object) -> object:
    """Normalize strings recursively before canonical JSON serialization."""
    if isinstance(value, str):
        return unicodedata.normalize("NFC", value)
    if isinstance(value, Mapping):
        return {
            unicodedata.normalize("NFC", key): _normalize_canonical_value(nested)
            for key, nested in value.items()
        }
    if isinstance(value, list):
        return [_normalize_canonical_value(nested) for nested in value]
    return value


def _assert_sha256(value: object) -> None:
    """Require a lowercase hexadecimal SHA-256 value."""
    assert isinstance(value, str)
    assert _SHA256_PATTERN.fullmatch(value)


def _assert_repository_relative_path(value: object) -> None:
    """Require an NFC-normalized repository-relative POSIX path."""
    assert isinstance(value, str)
    assert value == unicodedata.normalize("NFC", value)
    assert "\\" not in value
    path = PurePosixPath(value)
    assert value not in {"", "."}
    assert not path.is_absolute()
    assert ".." not in path.parts


def _assert_comparison_identity(value: object) -> None:
    """Require the exact comparison-identity shape and state coupling."""
    assert isinstance(value, dict)
    assert set(value) == {"state", "value"}
    assert value["state"] in {"resolved", "unavailable"}
    if value["state"] == "resolved":
        assert isinstance(value["value"], str)
        assert value["value"]
    else:
        assert value["value"] is None


def _walk_key_values(value: object) -> list[tuple[str, object]]:
    """Flatten nested mapping keys without interpreting contract prose."""
    pairs: list[tuple[str, object]] = []
    if isinstance(value, Mapping):
        for key, nested in value.items():
            assert isinstance(key, str)
            pairs.append((key, nested))
            pairs.extend(_walk_key_values(nested))
    elif isinstance(value, list):
        for nested in value:
            pairs.extend(_walk_key_values(nested))
    return pairs


def _walk_strings(value: object) -> list[str]:
    """Collect nested string values for portable-value validation."""
    strings: list[str] = []
    if isinstance(value, str):
        strings.append(value)
    elif isinstance(value, Mapping):
        for key, nested in value.items():
            strings.append(key)
            strings.extend(_walk_strings(nested))
    elif isinstance(value, list):
        for nested in value:
            strings.extend(_walk_strings(nested))
    return strings


def _assert_portable_string(value: str) -> None:
    """Reject absolute paths and remote URLs in portable contract values."""
    assert re.search(r"(?<![A-Za-z0-9._~-])/[^\s]+", value) is None
    assert re.search(r"\b[A-Za-z]:[\\/][^\s]*", value) is None
    assert re.search(r"\b[A-Za-z][A-Za-z0-9+.-]*://", value) is None
    assert re.search(r"\b[^@\s]+@[^:\s]+:[^\s]+", value) is None


def _finding_identity_material(
    reviewer: str,
    finding: dict[str, Any],
) -> dict[str, object]:
    """Build the semantic material for a stable finding identity."""
    location = (
        None
        if finding["path"] is None
        else {
            "path": finding["path"],
            "start_line": (
                finding["location"]["start_line"]
                if finding["location"] is not None
                else None
            ),
            "end_line": (
                finding["location"]["end_line"]
                if finding["location"] is not None
                else None
            ),
        }
    )
    evidence = unicodedata.normalize(
        "NFC",
        finding["evidence"].replace("\r\n", "\n").replace("\r", "\n"),
    )
    evidence_digest = hashlib.sha256(evidence.encode()).hexdigest()
    return {
        "reviewer": reviewer,
        "category": finding["category"],
        "rule": finding["rule"],
        "location": location,
        "evidence_digest": evidence_digest,
    }


def _select_remote(case: dict[str, Any]) -> tuple[str | None, str | None]:
    """Apply the contract's non-guessing remote-selection precedence."""
    remotes = case["remotes"]
    remote_names = {remote["name"] for remote in remotes}
    tracked = set(case["tracked_remote_candidates"])
    assert tracked.issubset(remote_names)
    if len(tracked) > 1:
        return None, "repository_identity_ambiguous"
    if tracked:
        return tracked.pop(), None
    if "origin" in remote_names:
        return "origin", None
    if len(remote_names) == 1:
        return next(iter(remote_names)), None
    if not remote_names:
        return None, "repository_identity_no_remote"
    return None, "repository_identity_ambiguous"


def _normalized_remote_material(url: str) -> dict[str, str]:
    """Normalize a credential-free Git URL into path-free identity material."""
    parsed = urlsplit(url)
    assert parsed.scheme in {"http", "https", "ssh"}
    assert parsed.username is None
    assert parsed.password is None
    assert parsed.query == ""
    assert parsed.fragment == ""
    host = parsed.hostname
    assert host is not None
    port = parsed.port
    if port is not None and not (
        (parsed.scheme == "http" and port == 80)
        or (parsed.scheme == "https" and port == 443)
        or (parsed.scheme == "ssh" and port == 22)
    ):
        host = f"{host}:{port}"
    namespace = unicodedata.normalize("NFC", parsed.path.strip("/"))
    if namespace.endswith(".git"):
        namespace = namespace[:-4]
    assert namespace
    return {
        "host": host.lower(),
        "namespace": namespace,
        "vcs": "git",
    }


@pytest.mark.parametrize(
    "value",
    [
        "/tmp/review",
        "output=/tmp/review",
        "see(/tmp/review)",
        r"C:\review\result.json",
        "https://example.invalid/repository",
        "git@example.invalid:owner/repository.git",
    ],
)
def test_portable_string_rejects_absolute_paths_and_remote_urls(value: str) -> None:
    """Reject portable-result leaks regardless of surrounding punctuation."""
    with pytest.raises(AssertionError):
        _assert_portable_string(value)


def test_change_scope_example_is_portable_persisted_projection(
    change_scope_reference_root: Path,
) -> None:
    """Validate the persisted example without pinning human-authored prose."""
    example = _load_json(change_scope_reference_root / "change-scope.example.json")

    assert set(example) == _EXAMPLE_TOP_LEVEL_KEYS
    assert example["contract_version"] == "v1"
    assert example["status"] in {"resolved", "empty", "partial", "blocked"}
    assert example["source"] in {"git", "jujutsu", "supplied"}
    assert set(example["request"]) == {"mode", "selector"}
    assert example["request"]["mode"] in {"current", "explicit", "supplied"}
    assert set(example["repository_identity"]) == {"state", "vcs", "value", "code"}
    assert example["repository_identity"]["state"] in {
        "complete",
        "unavailable",
    }
    assert example["repository_identity"]["vcs"] in {
        "git",
        "jujutsu",
        "supplied",
    }
    if example["repository_identity"]["state"] == "complete":
        _assert_sha256(example["repository_identity"]["value"])
        assert example["repository_identity"]["code"] is None
    else:
        assert example["repository_identity"]["value"] is None
        assert example["repository_identity"]["code"] in {
            "repository_identity_unparseable",
            "repository_identity_ambiguous",
            "repository_identity_no_remote",
        }
    assert set(example["comparison"]) == {
        "kind",
        "base_identities",
        "target_identity",
        "resolved_selector",
    }
    for identity in example["comparison"]["base_identities"]:
        _assert_comparison_identity(identity)
    _assert_comparison_identity(example["comparison"]["target_identity"])
    if example["workspace_fingerprint"] is not None:
        _assert_sha256(example["workspace_fingerprint"])
    _assert_sha256(example["scope_identity"])
    assert set(example["reviewable_diff"]) == {
        "state",
        "format",
        "content",
        "digest",
        "unavailable_paths",
    }
    assert example["reviewable_diff"]["state"] in _COVERAGE_STATES
    assert example["reviewable_diff"]["format"] in {
        "unified",
        "supplied-unified",
        "none",
    }
    if example["reviewable_diff"]["digest"] is not None:
        _assert_sha256(example["reviewable_diff"]["digest"])
    assert example["reviewable_diff"]["content"] is None

    for change in example["changes"]:
        assert set(change) == {
            "path",
            "change_type",
            "previous_path",
            "content_kind",
            "diff_state",
            "content_digest",
        }
        _assert_repository_relative_path(change["path"])
        assert change["change_type"] in _CHANGE_TYPES
        assert change["content_kind"] in _CONTENT_KINDS
        assert change["diff_state"] in _DIFF_STATES
        if change["previous_path"] is not None:
            _assert_repository_relative_path(change["previous_path"])
        if change["content_digest"] is not None:
            _assert_sha256(change["content_digest"])
    for path in example["reviewable_diff"]["unavailable_paths"]:
        _assert_repository_relative_path(path)
    for path in example["coverage"]["unreviewable_paths"]:
        _assert_repository_relative_path(path)
    assert set(example["coverage"]) == {
        "entries",
        "textual_diff",
        "overall",
        "unreviewable_paths",
    }
    assert {
        example["coverage"]["entries"],
        example["coverage"]["textual_diff"],
        example["coverage"]["overall"],
    }.issubset(_COVERAGE_STATES)
    for diagnostic in example["diagnostics"]:
        assert set(diagnostic) == {"code", "path", "detail"}
        assert isinstance(diagnostic["code"], str)
        assert diagnostic["code"]
        assert isinstance(diagnostic["detail"], str)
        assert diagnostic["detail"]
        if diagnostic["path"] is not None:
            _assert_repository_relative_path(diagnostic["path"])

    serialized = json.dumps(example, sort_keys=True)
    assert "/Users/" not in serialized
    assert "\\\\Users\\\\" not in serialized
    assert not {key.casefold() for key, _ in _walk_key_values(example)}.intersection(
        _PROHIBITED_KEY_TERMS
    )


def test_change_scope_vectors_freeze_canonical_identities_and_filename_prefix(
    change_scope_reference_root: Path,
) -> None:
    """Recompute canonical hashes and the shortest unique scope prefix."""
    fixture = _load_json(change_scope_reference_root / "change-scope-vectors.json")
    assert fixture["canonicalization"] == {
        "encoding": "utf-8",
        "ensure_ascii": False,
        "sort_keys": True,
        "separators": [",", ":"],
        "path_normalization": "NFC repository-relative POSIX",
        "digest": "sha256-lowercase-hex",
    }
    vectors = fixture["vectors"]
    assert {vector["purpose"] for vector in vectors} == {
        "workspace_fingerprint",
        "scope_identity",
    }
    for vector in vectors:
        _assert_sha256(vector["expected_sha256"])
        assert _canonical_sha256(vector["material"]) == vector["expected_sha256"]

    unicode_vector = next(
        vector for vector in vectors if vector["name"] == "unicode_path_normalization"
    )
    unicode_path = unicode_vector["material"]["changes"][0]["path"]
    assert unicode_path != unicodedata.normalize("NFC", unicode_path)
    raw_encoded = json.dumps(
        unicode_vector["material"],
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode()
    assert hashlib.sha256(raw_encoded).hexdigest() != unicode_vector["expected_sha256"]

    scope_vector = next(
        vector for vector in vectors if vector["purpose"] == "scope_identity"
    )
    scope_id = scope_vector["expected_sha256"]
    existing_scope_ids = fixture["existing_scope_ids"]
    assert scope_id in existing_scope_ids
    assert all(_SHA256_PATTERN.fullmatch(value) for value in existing_scope_ids)
    expected_prefix = fixture["expected_filename_prefix"]
    assert len(expected_prefix) >= 12
    assert [
        value for value in existing_scope_ids if value.startswith(expected_prefix)
    ] == [scope_id]
    assert (
        len(expected_prefix) == 12
        or len(
            [
                value
                for value in existing_scope_ids
                if value.startswith(expected_prefix[:-1])
            ]
        )
        != 1
    )


def _review_identities(
    repo_root: Path, tmp_path: Path, kind: str, data: dict[str, Any], *flags: str
) -> subprocess.CompletedProcess[str]:
    script = (
        repo_root
        / "assistants/shared/skills/resolve-change-scope/scripts/review_identity.py"
    )
    source = tmp_path / "input.json"
    source.write_text(json.dumps(data), encoding="utf-8")
    return subprocess.run(
        [sys.executable, str(script), kind, str(source), *flags],
        capture_output=True,
        text=True,
        check=False,
    )


def test_review_identity_cli_checks_the_scope_vector(
    repo_root: Path, change_scope_reference_root: Path, tmp_path: Path
) -> None:
    """Use diff_coverage for workspace identity and coverage for scope identity."""
    workspace, _, scope = _load_json(
        change_scope_reference_root / "change-scope-vectors.json"
    )["vectors"]
    material = scope["material"]
    observed = {
        "contract_version": "v1",
        "status": "partial",
        "source": material["source"],
        "request": {"mode": material["mode"], "selector": None},
        "repository_identity": dict(
            material["repository_identity"], vcs="jujutsu", code=None
        ),
        "comparison": material["comparison"],
        "changes": list(reversed(workspace["material"]["changes"])),
        "coverage": material["coverage"],
        "reviewable_diff": {"digest": material["diff_digest"]},
        "workspace_fingerprint": workspace["expected_sha256"],
        "scope_identity": scope["expected_sha256"],
    }
    accepted = _review_identities(repo_root, tmp_path, "scope", observed, "--check")
    assert accepted.returncode == 0, accepted.stderr
    assert json.loads(accepted.stdout) == {
        "scope_identity": scope["expected_sha256"],
        "workspace_fingerprint": workspace["expected_sha256"],
    }
    wrong = dict(workspace["material"])
    wrong["coverage"] = wrong.pop("diff_coverage")
    observed["workspace_fingerprint"] = _canonical_sha256(wrong)
    observed["scope_identity"] = _canonical_sha256(
        dict(material, workspace_fingerprint=observed["workspace_fingerprint"])
    )
    rejected = _review_identities(repo_root, tmp_path, "scope", observed, "--check")
    assert rejected.returncode != 0
    assert "workspace_fingerprint" in rejected.stderr


def test_review_identity_cli_preserves_standards_selection_order(
    repo_root: Path, tmp_path: Path
) -> None:
    """Order files within each selected source and detect a self-consistent bad hash."""
    data = _load_json(
        repo_root
        / "assistants/shared/skills/conduct-self-review/references/standards-inventory.example.json"
    )
    first = dict(data["additional_standards"][0], source="github.com/example/z")
    second = dict(first, path="AGENTS.md")
    third = dict(first, source="github.com/example/a")
    data["additional_standards"] = [first, second, third]
    data["standards_inventory_ref"] = _canonical_sha256(
        {
            "local_inventory_ref": data["local_inventory_ref"],
            "additional_standards": data["additional_standards"],
        }
    )
    rejected = _review_identities(repo_root, tmp_path, "standards", data, "--check")
    assert rejected.returncode != 0
    assert "additional_standards" in rejected.stderr
    computed = _review_identities(repo_root, tmp_path, "standards", data)
    assert computed.returncode == 0, computed.stderr
    normalized = json.loads(computed.stdout)
    assert normalized["additional_standards"] == [second, first, third]
    assert normalized["standards_inventory_ref"] != data["standards_inventory_ref"]
    assert (
        _review_identities(
            repo_root, tmp_path, "standards", normalized, "--check"
        ).returncode
        == 0
    )


def test_change_scope_vectors_freeze_remote_selection_and_identity(
    change_scope_reference_root: Path,
) -> None:
    """Validate remote precedence without falling through ambiguous choices."""
    fixture = _load_json(change_scope_reference_root / "change-scope-vectors.json")
    cases = fixture["repository_identity_cases"]
    assert {case["name"] for case in cases} == _REMOTE_CASE_NAMES

    for case in cases:
        selected_name, diagnostic_code = _select_remote(case)
        assert selected_name == case["expected_selected_name"]
        assert diagnostic_code == case["diagnostic_code"]
        if selected_name is None:
            assert case["expected_state"] == "unavailable"
            assert case["expected_material"] is None
            assert case["expected_identity_digest"] is None
            continue

        assert case["expected_state"] == "complete"
        remote = next(
            remote for remote in case["remotes"] if remote["name"] == selected_name
        )
        material = _normalized_remote_material(remote["url"])
        assert material == case["expected_material"]
        assert _canonical_sha256(material) == case["expected_identity_digest"]


def test_review_result_example_is_portable_and_internally_consistent(
    change_scope_reference_root: Path,
) -> None:
    """Validate the common result envelope without judging review prose."""
    result = _load_json(change_scope_reference_root / "review-result.example.json")

    assert set(result) == _REVIEW_RESULT_TOP_LEVEL_KEYS
    assert result["contract_version"] == "v1"
    assert result["reviewer"] == "review-project-quality"
    _assert_sha256(result["scope_identity"])
    _assert_sha256(result["standards_inventory_ref"])
    assert result["applicability"] in {
        "applicable",
        "not_applicable",
        "unknown",
    }
    assert result["outcome"] in {
        "completed",
        "incomplete",
        "unavailable",
        "blocked",
    }

    coverage = result["coverage"]
    assert set(coverage) == {"scope", "inputs", "checks"}
    assert coverage["scope"] in _COVERAGE_STATES
    assert coverage["inputs"] in _COVERAGE_STATES
    for check in coverage["checks"]:
        assert set(check) == {"check", "required", "selected_scope", "completion"}
        assert isinstance(check["check"], str)
        assert isinstance(check["required"], bool)
        assert check["selected_scope"] in {"changed", "full", "none"}
        assert check["completion"] in {
            "completed",
            "incomplete",
            "unavailable",
            "skipped",
        }

    for finding in result["findings"]:
        assert set(finding) == {
            "finding_id",
            "category",
            "severity",
            "source_severity",
            "path",
            "location",
            "rule",
            "evidence",
            "remediation",
            "contributors",
        }
        _assert_sha256(finding["finding_id"])
        assert finding["severity"] in {"blocker", "actionable", "advisory"}
        if finding["path"] is not None:
            _assert_repository_relative_path(finding["path"])
        else:
            assert finding["location"] is None
        if finding["location"] is not None:
            assert set(finding["location"]) == {"start_line", "end_line"}
            assert finding["location"]["start_line"] >= 1
            assert finding["location"]["start_line"] <= finding["location"]["end_line"]
        assert finding["contributors"] == sorted(set(finding["contributors"]))
        assert finding["contributors"]
        material = _finding_identity_material(result["reviewer"], finding)
        assert _canonical_sha256(material) == finding["finding_id"]

    for skip in result["skips"]:
        assert set(skip) == {"check", "reason", "effect"}
        assert skip["effect"] in {"none", "incomplete", "unavailable", "blocked"}

    for command in result["commands"]:
        assert set(command) == {
            "invocation_id",
            "provenance",
            "selected_scope",
            "completion",
            "exit_status",
            "evidence",
            "unrun_reason",
        }
        _assert_sha256(command["invocation_id"])
        assert command["selected_scope"] in {"changed", "full", "none"}
        provenance_path = command["provenance"].split(":", maxsplit=1)[0]
        _assert_repository_relative_path(provenance_path)
        assert command["completion"] in {
            "completed",
            "incomplete",
            "unavailable",
            "skipped",
        }
        assert command["exit_status"] is None or isinstance(command["exit_status"], int)
        assert "\n" not in command["evidence"]
        if command["completion"] == "completed":
            assert command["exit_status"] is not None
            assert command["unrun_reason"] is None
        else:
            assert command["unrun_reason"] is not None

    counts = result["summary"]["counts"]
    assert set(counts) == {"blocker", "actionable", "advisory"}
    assert counts == {
        severity: sum(finding["severity"] == severity for finding in result["findings"])
        for severity in ("blocker", "actionable", "advisory")
    }
    assert result["summary"]["verdict"] in {
        "blocked",
        "unavailable",
        "incomplete",
        "blockers_found",
        "needs_attention",
        "advisories",
        "clean",
    }
    assert result["summary"]["verdict"] == "needs_attention"

    serialized = json.dumps(result, sort_keys=True)
    assert "/Users/" not in serialized
    assert "\\\\Users\\\\" not in serialized
    for value in _walk_strings(result):
        _assert_portable_string(value)
    assert not {key.casefold() for key, _ in _walk_key_values(result)}.intersection(
        _PROHIBITED_KEY_TERMS
    )


def test_remediation_vectors_freeze_validation_and_authority_boundaries(
    repo_root: Path,
) -> None:
    """Validate remediation gates without implementing the editing workflow."""
    fixture_path = (
        repo_root
        / "assistants/shared/skills/address-self-review/references"
        / "remediation-vectors.json"
    )
    fixture = _load_json(fixture_path)

    assert set(fixture) == {
        "contract_version",
        "canonicalization",
        "diagnostic_vocabulary",
        "baseline",
        "vectors",
        "supplemental_vectors",
        "companion_vectors",
    }
    assert fixture["contract_version"] == "v1"
    assert fixture["canonicalization"] == {
        "encoding": "utf-8",
        "ensure_ascii": False,
        "sort_keys": True,
        "separators": [",", ":"],
        "string_normalization": "NFC",
        "digest": "sha256-lowercase-hex",
    }
    assert fixture["diagnostic_vocabulary"] == sorted(
        _REMEDIATION_DIAGNOSTIC_VOCABULARY
    )
    assert set(_REMEDIATION_CASE_DIAGNOSTICS.values()).issubset(
        _REMEDIATION_DIAGNOSTIC_VOCABULARY
    )
    assert set(_REMEDIATION_SUPPLEMENTAL_DIAGNOSTICS.values()).issubset(
        _REMEDIATION_DIAGNOSTIC_VOCABULARY
    )

    baseline = fixture["baseline"]
    assert set(baseline) == {
        "artifact_files",
        "artifact_result",
        "selected_finding_reviewer",
        "reviewed_state",
    }
    assert baseline["artifact_files"] == ["json", "markdown"]
    baseline_result = baseline["artifact_result"]
    assert set(baseline_result) == _SELF_REVIEW_RESULT_TOP_LEVEL_KEYS
    semantic_material = {
        key: value
        for key, value in baseline_result.items()
        if key not in {"created_at", "result_id", "result_digest"}
    }
    assert _canonical_sha256(semantic_material) == baseline_result["result_id"]
    digest_material = {
        key: value for key, value in baseline_result.items() if key != "result_digest"
    }
    assert _canonical_sha256(digest_material) == baseline_result["result_digest"]

    baseline_reviewers = baseline_result["reviewers"]
    assert [reviewer["reviewer"] for reviewer in baseline_reviewers] == list(
        _SELF_REVIEWER_ORDER
    )
    for reviewer in baseline_reviewers:
        assert set(reviewer) == _REVIEW_RESULT_TOP_LEVEL_KEYS
        assert reviewer["scope_identity"] == baseline_result["scope"]["scope_identity"]
        assert (
            reviewer["standards_inventory_ref"]
            == baseline_result["standards_inventory_ref"]
        )
        assert reviewer["summary"]["counts"] == {
            severity: sum(
                finding["severity"] == severity for finding in reviewer["findings"]
            )
            for severity in ("blocker", "actionable", "advisory")
        }

    assert len(baseline_result["findings"]) == 1
    baseline_finding = baseline_result["findings"][0]
    baseline_finding_id = baseline_finding["finding_id"]
    baseline_reviewer = baseline["selected_finding_reviewer"]
    source_result = next(
        reviewer
        for reviewer in baseline_result["reviewers"]
        if reviewer["reviewer"] == baseline_reviewer
    )
    source_finding = next(
        finding
        for finding in source_result["findings"]
        if finding["finding_id"] == baseline_finding_id
    )
    assert baseline_finding == source_finding
    assert (
        _canonical_sha256(_finding_identity_material(baseline_reviewer, source_finding))
        == baseline_finding_id
    )
    assert baseline_result["summary"]["counts"] == {
        severity: sum(
            finding["severity"] == severity for finding in baseline_result["findings"]
        )
        for severity in ("blocker", "actionable", "advisory")
    }
    assert baseline_result["summary"]["verdict"] == "needs_attention"

    reviewed_state = baseline["reviewed_state"]
    assert set(reviewed_state) == {
        "repository_identity",
        "scope",
        "workspace",
        "standards_inventory_ref",
        "finding_evidence",
    }
    assert (
        reviewed_state["repository_identity"] == baseline_result["repository_identity"]
    )
    assert (
        reviewed_state["scope"]["scope_identity"]
        == baseline_result["scope"]["scope_identity"]
    )
    assert (
        _canonical_sha256(reviewed_state["scope"]["material"])
        == reviewed_state["scope"]["scope_identity"]
    )
    assert (
        _canonical_sha256(reviewed_state["workspace"]["material"])
        == reviewed_state["workspace"]["fingerprint"]
    )
    assert (
        reviewed_state["scope"]["material"]["workspace_fingerprint"]
        == reviewed_state["workspace"]["fingerprint"]
    )
    assert (
        reviewed_state["scope"]["material"]["reviewable_diff_digest"]
        == baseline_result["scope"]["diff_digest"]
    )
    assert (
        reviewed_state["standards_inventory_ref"]
        == baseline_result["standards_inventory_ref"]
    )

    vectors = fixture["vectors"]
    assert {vector["name"] for vector in vectors} == set(_REMEDIATION_CASE_DIAGNOSTICS)
    assert len(vectors) == len(_REMEDIATION_CASE_DIAGNOSTICS)
    supplemental_vectors = fixture["supplemental_vectors"]
    assert {vector["name"] for vector in supplemental_vectors} == set(
        _REMEDIATION_SUPPLEMENTAL_DIAGNOSTICS
    )
    assert len(supplemental_vectors) == len(_REMEDIATION_SUPPLEMENTAL_DIAGNOSTICS)
    expected_diagnostics = {
        **_REMEDIATION_CASE_DIAGNOSTICS,
        **_REMEDIATION_SUPPLEMENTAL_DIAGNOSTICS,
    }
    for vector in [*vectors, *supplemental_vectors]:
        assert set(vector) == {
            "name",
            "artifact",
            "current_state",
            "selected_finding_ids",
            "requested_edit",
            "expected",
        }
        name = vector["name"]
        artifact = vector["artifact"]
        assert set(artifact) == {
            "base",
            "files",
            "json_state",
            "result_id",
            "result_digest",
            "finding_id",
            "path",
            "location",
        }
        assert artifact["base"] == "baseline"
        assert artifact["json_state"] in {"valid", "malformed"}
        artifact_files = (
            baseline["artifact_files"]
            if artifact["files"] == "inherit"
            else artifact["files"]
        )
        artifact_result_id = (
            baseline_result["result_id"]
            if artifact["result_id"] == "inherit"
            else artifact["result_id"]
        )
        artifact_result_digest = (
            baseline_result["result_digest"]
            if artifact["result_digest"] == "inherit"
            else artifact["result_digest"]
        )
        artifact_finding_id = (
            baseline_finding_id
            if artifact["finding_id"] == "inherit"
            else artifact["finding_id"]
        )
        artifact_path = (
            baseline_finding["path"]
            if artifact["path"] == "inherit"
            else artifact["path"]
        )
        artifact_location = (
            baseline_finding["location"]
            if artifact["location"] == "inherit"
            else artifact["location"]
        )
        _assert_repository_relative_path(artifact_path)
        assert set(artifact_location) == {"start_line", "end_line"}
        assert artifact_location["start_line"] >= 1
        assert artifact_location["start_line"] <= artifact_location["end_line"]

        result_id_valid = False
        result_digest_valid = False
        finding_id_valid = False
        if artifact["json_state"] == "valid":
            _assert_sha256(artifact_result_id)
            _assert_sha256(artifact_result_digest)
            _assert_sha256(artifact_finding_id)
            materialized = json.loads(json.dumps(baseline_result))
            for finding in materialized["findings"]:
                if finding["finding_id"] == baseline_finding_id:
                    finding["finding_id"] = artifact_finding_id
                    finding["path"] = artifact_path
                    finding["location"] = artifact_location
            for reviewer in materialized["reviewers"]:
                for finding in reviewer["findings"]:
                    if finding["finding_id"] == baseline_finding_id:
                        finding["finding_id"] = artifact_finding_id
                        finding["path"] = artifact_path
                        finding["location"] = artifact_location
            materialized["result_id"] = artifact_result_id
            materialized["result_digest"] = artifact_result_digest

            semantic_material = {
                key: value
                for key, value in materialized.items()
                if key not in {"created_at", "result_id", "result_digest"}
            }
            result_id_valid = _canonical_sha256(semantic_material) == artifact_result_id
            digest_material = {
                key: value
                for key, value in materialized.items()
                if key != "result_digest"
            }
            result_digest_valid = (
                _canonical_sha256(digest_material) == artifact_result_digest
            )
            materialized_source = next(
                reviewer
                for reviewer in materialized["reviewers"]
                if reviewer["reviewer"] == baseline_reviewer
            )
            materialized_finding = materialized_source["findings"][0]
            finding_id_valid = (
                _canonical_sha256(
                    _finding_identity_material(
                        baseline_reviewer,
                        materialized_finding,
                    )
                )
                == artifact_finding_id
            )
        else:
            assert artifact_result_id is None
            assert artifact_result_digest is None
            assert artifact_finding_id is None

        current_state_input = vector["current_state"]
        assert set(current_state_input) == {
            "base",
            "repository_identity",
            "scope",
            "workspace",
            "standards_inventory_ref",
            "finding_evidence",
        }
        assert current_state_input["base"] == "reviewed"
        current_state = json.loads(json.dumps(reviewed_state))
        for field in (
            "repository_identity",
            "scope",
            "workspace",
            "standards_inventory_ref",
            "finding_evidence",
        ):
            if current_state_input[field] != "inherit":
                current_state[field] = current_state_input[field]
        repository_identity = current_state["repository_identity"]
        assert set(repository_identity) == {"state", "vcs", "value", "code"}
        assert repository_identity["state"] in {"complete", "unavailable"}
        if repository_identity["value"] is not None:
            _assert_sha256(repository_identity["value"])

        scope = current_state["scope"]
        assert set(scope) == {"material", "scope_identity"}
        _assert_sha256(scope["scope_identity"])
        assert _canonical_sha256(scope["material"]) == scope["scope_identity"]
        workspace = current_state["workspace"]
        assert set(workspace) == {"material", "fingerprint"}
        _assert_sha256(workspace["fingerprint"])
        assert _canonical_sha256(workspace["material"]) == workspace["fingerprint"]
        _assert_sha256(current_state["standards_inventory_ref"])

        for evidence in current_state["finding_evidence"]:
            assert set(evidence) == {"finding_id", "path", "location", "evidence"}
            _assert_sha256(evidence["finding_id"])
            _assert_repository_relative_path(evidence["path"])
            assert set(evidence["location"]) == {"start_line", "end_line"}
            assert evidence["location"]["start_line"] >= 1
            assert (
                evidence["location"]["start_line"] <= evidence["location"]["end_line"]
            )

        selected_finding_ids = vector["selected_finding_ids"]
        assert selected_finding_ids
        assert selected_finding_ids == sorted(set(selected_finding_ids))
        for finding_id in selected_finding_ids:
            assert _FINDING_SELECTION_PATTERN.fullmatch(finding_id)

        requested_edit = vector["requested_edit"]
        assert set(requested_edit) == {"paths", "authority_paths"}
        assert requested_edit["paths"] == sorted(set(requested_edit["paths"]))
        assert requested_edit["authority_paths"] == sorted(
            set(requested_edit["authority_paths"])
        )
        for path in requested_edit["paths"] + requested_edit["authority_paths"]:
            _assert_repository_relative_path(path)

        expected = vector["expected"]
        assert set(expected) == {"decision", "diagnostic_code"}
        assert expected["diagnostic_code"] == expected_diagnostics[name]
        assert expected["decision"] == (
            "proceed" if name in _REMEDIATION_PROCEED_CASES else "block"
        )

        if name in _REMEDIATION_PROCEED_CASES:
            assert artifact_files == baseline["artifact_files"]
            assert result_id_valid
            assert result_digest_valid
            assert finding_id_valid
            assert current_state == reviewed_state
            assert set(requested_edit["paths"]).issubset(
                requested_edit["authority_paths"]
            )
            if name == "prefix_selection":
                assert selected_finding_ids == [
                    baseline_finding_id[:_FINDING_PREFIX_LENGTH]
                ]
        elif name == "missing_sibling":
            assert artifact_files == ["json"]
        elif name == "short_prefix_selection":
            (short_prefix,) = selected_finding_ids
            assert len(short_prefix) < _FINDING_PREFIX_LENGTH
            assert baseline_finding_id.startswith(short_prefix)
        elif name == "malformed_json":
            assert artifact["json_state"] == "malformed"
        elif name == "result_digest_mismatch":
            assert result_id_valid
            assert not result_digest_valid
        elif name == "finding_id_tamper":
            assert result_id_valid
            assert result_digest_valid
            assert not finding_id_valid
        elif name == "repository_identity_unavailable":
            assert repository_identity["state"] == "unavailable"
            assert scope["scope_identity"] != reviewed_state["scope"]["scope_identity"]
        elif name == "repository_identity_mismatch":
            assert repository_identity["state"] == "complete"
            assert (
                repository_identity["value"]
                != reviewed_state["repository_identity"]["value"]
            )
            assert scope["scope_identity"] != reviewed_state["scope"]["scope_identity"]
        elif name == "stale_workspace_fingerprint":
            assert (
                workspace["fingerprint"] != reviewed_state["workspace"]["fingerprint"]
            )
            assert scope["scope_identity"] == reviewed_state["scope"]["scope_identity"]
        elif name == "standards_inventory_changed":
            assert (
                current_state["standards_inventory_ref"]
                != reviewed_state["standards_inventory_ref"]
            )
        elif name == "broader_than_finding":
            assert not set(requested_edit["paths"]).issubset(
                requested_edit["authority_paths"]
            )
        elif name == "rehashed_out_of_scope_path":
            assert result_id_valid
            assert result_digest_valid
            assert finding_id_valid
            assert artifact_path not in baseline_result["scope"]["changed_paths"]
        elif name == "rehashed_in_scope_wrong_location":
            assert result_id_valid
            assert result_digest_valid
            assert finding_id_valid
            assert artifact_path in baseline_result["scope"]["changed_paths"]
            assert artifact_location != baseline_finding["location"]
            assert not any(
                evidence["finding_id"] == artifact_finding_id
                and evidence["path"] == artifact_path
                and evidence["location"] == artifact_location
                for evidence in current_state["finding_evidence"]
            )

    for value in _walk_strings(fixture):
        _assert_portable_string(value)
    assert not {key.casefold() for key, _ in _walk_key_values(fixture)}.intersection(
        _PROHIBITED_KEY_TERMS
    )


def test_remediation_companion_vectors_keep_the_review_scope_fixed(
    repo_root: Path,
) -> None:
    """Validate companion edit authority independently of finding scope."""
    fixture = _load_json(
        repo_root
        / "assistants/shared/skills/address-self-review/references/remediation-vectors.json"
    )["companion_vectors"]
    baseline = fixture["baseline"]
    reviewed = baseline["reviewed_paths"]
    assert reviewed == [baseline["finding_path"]]
    cases = fixture["cases"]
    assert {case["name"] for case in cases} == {
        "required_stack_test",
        "required_documentation",
        "new_companion_test",
        "explicit_standalone",
        "standalone_without_grant",
        "unrelated_test",
        "production_helper",
        "generated_documentation",
        "other_layer",
    }
    for case in cases:
        candidate = {**baseline["companion"], **case.get("companion", {})}
        _assert_repository_relative_path(candidate["path"])
        assert candidate["path"] not in reviewed
        granted = (
            case.get("authority", "stack_cleanup")
            in {"stack_cleanup", "explicit_companions"}
            and candidate["directly_required"]
            and candidate["kind"] in {"test", "documentation"}
            and candidate["layer"] == baseline["owning_layer"]
        )
        assert case["expected"] == ("proceed" if granted else "block"), case["name"]


def test_review_result_vectors_freeze_finding_identity(
    change_scope_reference_root: Path,
) -> None:
    """Recompute every stable finding ID from canonical semantic material."""
    fixture = _load_json(change_scope_reference_root / "review-result-vectors.json")

    assert fixture["contract_version"] == "v1"
    assert fixture["vectors"]
    for vector in fixture["vectors"]:
        assert set(vector) == {"name", "material", "expected_sha256"}
        _assert_sha256(vector["expected_sha256"])
        assert _canonical_sha256(vector["material"]) == vector["expected_sha256"]


def test_review_result_vectors_freeze_verdict_precedence(
    change_scope_reference_root: Path,
) -> None:
    """Freeze named precedence cases without implementing a second evaluator."""
    fixture = _load_json(change_scope_reference_root / "review-result-vectors.json")

    vectors = fixture["verdict_vectors"]
    by_name = {vector["name"]: vector for vector in vectors}
    assert {name: vector["expected_verdict"] for name, vector in by_name.items()} == {
        "blocked_precedes_findings": "blocked",
        "unavailable_precedes_blockers": "unavailable",
        "unknown_applicability_is_incomplete": "incomplete",
        "partial_scope_is_incomplete": "incomplete",
        "skip_prevents_clean": "incomplete",
        "unavailable_check_prevents_clean": "unavailable",
        "blocker_finding": "blockers_found",
        "actionable_finding": "needs_attention",
        "advisory_finding": "advisories",
        "clean_requires_complete_coverage": "clean",
    }
    for vector in vectors:
        assert set(vector) == {
            "name",
            "applicability",
            "outcome",
            "coverage",
            "skips",
            "counts",
            "expected_verdict",
        }

    assert by_name["blocked_precedes_findings"]["outcome"] == "blocked"
    assert by_name["blocked_precedes_findings"]["counts"]["actionable"] == 1
    assert by_name["unavailable_precedes_blockers"]["outcome"] == "unavailable"
    assert by_name["unavailable_precedes_blockers"]["counts"]["blocker"] == 1

    clean = by_name["clean_requires_complete_coverage"]
    assert clean["applicability"] == "applicable"
    assert clean["outcome"] == "completed"
    assert clean["coverage"]["scope"] == "complete"
    assert clean["coverage"]["inputs"] == "complete"
    assert all(
        check["completion"] == "completed" for check in clean["coverage"]["checks"]
    )
    assert clean["skips"] == []
    assert clean["counts"] == {"blocker": 0, "actionable": 0, "advisory": 0}


def test_ponytail_quality_contract_is_bounded_and_canonical(
    repo_root: Path,
) -> None:
    """Keep Ponytail normalization explicit without expanding artifact v1."""
    path = (
        repo_root
        / "assistants/shared/skills/review-project-quality/references"
        / "ponytail-review-v1.json"
    )
    contract = json.loads(path.read_text(encoding="utf-8"))

    assert contract == {
        "contract_version": "v1",
        "reviewer": "ponytail-review",
        "invocation": {
            "check": "ponytail-review-native",
            "count": 1,
            "mode": "diff",
            "scope": "supplied-change-scope",
        },
        "lean_signal": "Lean already. Ship.",
        "tags": {
            "delete": {"rule": "ponytail/delete", "severity": "actionable"},
            "native": {"rule": "ponytail/native", "severity": "actionable"},
            "shrink": {"rule": "ponytail/shrink", "severity": "advisory"},
            "stdlib": {"rule": "ponytail/stdlib", "severity": "actionable"},
            "yagni": {"rule": "ponytail/yagni", "severity": "actionable"},
        },
        "finding_identity": {
            "envelope_reviewer": "review-project-quality",
            "category": "simplicity",
            "contributors": ["review-project-quality"],
            "source_severity": "ponytail-tag",
        },
        "parse": {
            "finding_pattern": "optional-path:Lstart[-end]",
            "location_fields": ["path", "start_line", "end_line"],
            "net_line": "ignore",
            "net_line_prefix": "net:",
            "out_of_scope_path": "malformed",
            "pathless_multiple_paths": "malformed",
            "pathless_unique_path": "bind",
        },
        "forbidden_skills": [
            "ponytail-audit",
            "ponytail-debt",
            "ponytail-gain",
        ],
        "availability": {
            "claude-code": "required",
            "codex": "required",
            "cursor": "optional",
            "unknown": "unavailable",
        },
        "outcomes": {
            "empty_or_ambiguous_lean": "incomplete",
            "lean": "completed",
            "malformed_or_unbounded": "incomplete",
            "missing_optional_skill": "skipped",
            "missing_required_skill": "unavailable",
            "scope_drift": "blocked",
        },
        "optional_encoding": {
            "missing": {
                "check_completion": "skipped",
                "clean_verdict_limitation": False,
                "required": False,
                "selected_scope": "none",
                "skip_record": False,
            },
            "present": {
                "required": False,
                "selected_scope": "changed",
            },
        },
        "blocked_encoding": {
            "scope_drift": {
                "check_completion": "incomplete",
                "skip_effect": "blocked",
            }
        },
    }

    assert len(_SELF_REVIEWER_ORDER) == 4
    assert "ponytail-review" not in _SELF_REVIEWER_NAMES


def test_standards_inventory_reconstructs_the_reference_and_binds_the_review(
    repo_root: Path,
) -> None:
    """Check the standards evidence that crosses review and remediation stages."""
    directory = repo_root / "assistants/shared/skills/conduct-self-review/references"
    sidecar = _load_json(directory / "standards-inventory.example.json")
    assert sidecar["contract_version"] == "v1"
    assert set(sidecar) == {
        "contract_version",
        "result_id",
        "scope_identity",
        "local_inventory",
        "local_inventory_ref",
        "additional_standards",
        "standards_inventory_ref",
    }
    local = sidecar["local_inventory"]
    assert set(local) == {"instruction_sources", "standards_sources", "selected_tools"}
    local_sources = local["instruction_sources"] + local["standards_sources"]
    for tool in local["selected_tools"]:
        assert tool["name"] and set(tool) == {"name", "config_sources"}
        local_sources.extend(tool["config_sources"])
    for source in local_sources:
        assert set(source) == {"path", "content_digest"}
        _assert_repository_relative_path(source["path"])
        _assert_sha256(source["content_digest"])

    additional = sidecar["additional_standards"]
    assert additional
    for source in additional:
        assert set(source) == {"source", "revision", "path", "content_digest"}
        _assert_repository_relative_path(source["path"])
        _assert_sha256(source["content_digest"])

    review = _load_json(directory / "self-review-result.example.json")
    assert set(review) == _SELF_REVIEW_RESULT_TOP_LEVEL_KEYS
    assert "local_inventory_ref" not in review
    reviewed_scope = {"scope_identity": sidecar["scope_identity"]}
    reviewed_result = {"result_id": sidecar["result_id"], "scope": reviewed_scope}
    for field in ("result_id", "scope_identity", "standards_inventory_ref"):
        _assert_sha256(sidecar[field])

    def matches_result(inventory: dict[str, Any], result: dict[str, Any]) -> bool:
        """Evaluate the documented sidecar bindings for these examples."""
        local_ref = _canonical_sha256(inventory["local_inventory"])
        combined_ref = _canonical_sha256(
            {
                "local_inventory_ref": local_ref,
                "additional_standards": inventory["additional_standards"],
            }
        )
        return (
            inventory["result_id"] == result["result_id"]
            and inventory["scope_identity"] == result["scope"]["scope_identity"]
            and inventory["local_inventory_ref"] == local_ref
            and inventory["standards_inventory_ref"] == combined_ref
            and result["standards_inventory_ref"] == combined_ref
        )

    reviewed_result["standards_inventory_ref"] = sidecar["standards_inventory_ref"]
    assert matches_result(sidecar, reviewed_result)
    assert not matches_result(sidecar, dict(reviewed_result, result_id="0" * 64))
    changed_inputs = dict(
        local, instruction_sources=[{"path": "AGENTS.md", "content_digest": "0" * 64}]
    )
    assert not matches_result(
        dict(sidecar, local_inventory=changed_inputs), reviewed_result
    )
    assert (
        _canonical_sha256({"additional_standards": additional})
        != sidecar["standards_inventory_ref"]
    )
    for value in _walk_strings(sidecar):
        _assert_portable_string(value)


def test_self_review_artifact_example_is_portable_and_internally_consistent(
    self_review_example_path: Path,
) -> None:
    """Validate persisted review integrity without pinning summary prose."""
    result = _load_json(self_review_example_path)

    assert set(result) == _SELF_REVIEW_RESULT_TOP_LEVEL_KEYS
    assert result["contract_version"] == "v1"
    _assert_sha256(result["result_id"])
    _assert_sha256(result["result_digest"])
    assert _UTC_RFC3339_PATTERN.fullmatch(result["created_at"])

    semantic_material = {
        key: value
        for key, value in result.items()
        if key not in {"created_at", "result_id", "result_digest"}
    }
    assert _canonical_sha256(semantic_material) == result["result_id"]
    digest_material = {
        key: value for key, value in result.items() if key != "result_digest"
    }
    assert _canonical_sha256(digest_material) == result["result_digest"]

    repository_identity = result["repository_identity"]
    assert set(repository_identity) == {"state", "vcs", "value", "code"}
    assert repository_identity["state"] in {"complete", "unavailable"}
    if repository_identity["value"] is not None:
        _assert_sha256(repository_identity["value"])

    scope = result["scope"]
    assert set(scope) == {
        "status",
        "source",
        "request",
        "comparison",
        "target_change_id",
        "scope_identity",
        "changed_paths",
        "diff_digest",
        "coverage",
    }
    assert scope["status"] in {"resolved", "empty", "partial", "blocked"}
    assert scope["source"] in {"git", "jujutsu", "supplied"}
    _assert_sha256(scope["scope_identity"])
    if scope["diff_digest"] is not None:
        _assert_sha256(scope["diff_digest"])
    assert scope["changed_paths"] == sorted(scope["changed_paths"])
    for path in scope["changed_paths"]:
        _assert_repository_relative_path(path)

    _assert_sha256(result["standards_inventory_ref"])
    reviewers = result["reviewers"]
    assert [reviewer["reviewer"] for reviewer in reviewers] == list(
        _SELF_REVIEWER_ORDER
    )
    assert {reviewer["reviewer"] for reviewer in reviewers} == _SELF_REVIEWER_NAMES
    for reviewer in reviewers:
        assert set(reviewer) == _REVIEW_RESULT_TOP_LEVEL_KEYS
        assert reviewer["contract_version"] == "v1"
        assert reviewer["scope_identity"] == scope["scope_identity"]
        assert reviewer["standards_inventory_ref"] == result["standards_inventory_ref"]
        checks = reviewer["coverage"]["checks"]
        assert checks == sorted(
            checks, key=lambda check: (check["check"], check["selected_scope"])
        )
        reviewer_counts = reviewer["summary"]["counts"]
        assert reviewer_counts == {
            severity: sum(
                finding["severity"] == severity for finding in reviewer["findings"]
            )
            for severity in ("blocker", "actionable", "advisory")
        }

    standards_severity_map = {
        "Critical": "blocker",
        "Suggestion": "actionable",
        "Nit": "advisory",
    }
    standards_result = next(
        reviewer
        for reviewer in reviewers
        if reviewer["reviewer"] == "review-project-standards"
    )
    for finding in standards_result["findings"]:
        source_severity = finding["source_severity"]
        if source_severity in standards_severity_map:
            assert finding["severity"] == standards_severity_map[source_severity]

    findings = result["findings"]
    assert len({finding["finding_id"] for finding in findings}) == len(findings)
    for finding in findings:
        _assert_sha256(finding["finding_id"])
        assert finding["contributors"] == sorted(set(finding["contributors"]))
        assert set(finding["contributors"]).issubset(_SELF_REVIEWER_NAMES)
        if finding["path"] is not None:
            _assert_repository_relative_path(finding["path"])

    severity_rank = {"advisory": 0, "actionable": 1, "blocker": 2}
    finding_groups: dict[tuple[object, ...], list[dict[str, Any]]] = {}
    for reviewer in reviewers:
        for finding in reviewer["findings"]:
            location = finding["location"] or {}
            dedup_key = (
                unicodedata.normalize("NFC", finding["category"]),
                unicodedata.normalize("NFC", finding["rule"]),
                finding["path"],
                location.get("start_line"),
                location.get("end_line"),
                unicodedata.normalize("NFC", finding["evidence"]),
            )
            finding_groups.setdefault(dedup_key, []).append(finding)

    assert len(findings) == len(finding_groups)
    for finding in findings:
        location = finding["location"] or {}
        dedup_key = (
            unicodedata.normalize("NFC", finding["category"]),
            unicodedata.normalize("NFC", finding["rule"]),
            finding["path"],
            location.get("start_line"),
            location.get("end_line"),
            unicodedata.normalize("NFC", finding["evidence"]),
        )
        members = finding_groups[dedup_key]
        assert finding["finding_id"] == min(member["finding_id"] for member in members)
        highest_severity = max(
            (member["severity"] for member in members),
            key=severity_rank.__getitem__,
        )
        assert finding["severity"] == highest_severity
        detail_donor = min(
            (member for member in members if member["severity"] == highest_severity),
            key=lambda member: member["finding_id"],
        )
        assert finding["source_severity"] == detail_donor["source_severity"]
        assert finding["remediation"] == detail_donor["remediation"]
        assert finding["contributors"] == sorted(
            {
                contributor
                for member in members
                for contributor in member["contributors"]
            }
        )

    counts = result["summary"]["counts"]
    assert counts == {
        severity: sum(finding["severity"] == severity for finding in findings)
        for severity in ("blocker", "actionable", "advisory")
    }
    assert result["summary"]["verdict"] == "needs_attention"

    command_ids = [command["invocation_id"] for command in result["commands"]]
    assert len(command_ids) == len(set(command_ids))
    for invocation_id in command_ids:
        _assert_sha256(invocation_id)

    serialized = json.dumps(result, sort_keys=True)
    assert "diff --git" not in serialized
    assert "\n@@ " not in serialized
    prohibited_artifact_keys = {
        "patch",
        "raw_patch",
        "reviewable_diff",
        "raw_diff",
        "raw_output",
    }
    assert not {key.casefold() for key, _ in _walk_key_values(result)}.intersection(
        prohibited_artifact_keys
    )
    for value in _walk_strings(result):
        _assert_portable_string(value)
    assert not {key.casefold() for key, _ in _walk_key_values(result)}.intersection(
        _PROHIBITED_KEY_TERMS
    )


def test_self_review_example_markdown_renders_its_json_result(
    self_review_example_path: Path,
) -> None:
    """Keep the human Markdown a faithful, complete rendering of its JSON."""
    result = _load_json(self_review_example_path)
    markdown = self_review_example_path.with_suffix(".md").read_text(encoding="utf-8")

    assert markdown.splitlines() == _render_self_review_markdown(
        result, self_review_example_path.name
    )
