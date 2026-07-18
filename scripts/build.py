#!/usr/bin/env python3
"""Validate canonical rules and render client-specific rule sets."""

from __future__ import annotations

import argparse
import ipaddress
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR = ROOT / "rules" / "source"
DIST_DIR = ROOT / "dist"
PLATFORMS = ("mihomo", "quantumult-x", "surge", "loon", "shadowrocket")
SUPPORTED_TYPES = {
    "DOMAIN",
    "DOMAIN-SUFFIX",
    "DOMAIN-KEYWORD",
    "IP-CIDR",
    "IP-CIDR6",
}
QX_TYPE_MAP = {
    "DOMAIN": "HOST",
    "DOMAIN-SUFFIX": "HOST-SUFFIX",
    "DOMAIN-KEYWORD": "HOST-KEYWORD",
    "IP-CIDR": "IP-CIDR",
    "IP-CIDR6": "IP6-CIDR",
}
DOMAIN_RE = re.compile(r"^(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)*[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$", re.IGNORECASE)


class RuleError(ValueError):
    """Raised when a canonical rule is invalid."""


def parse_rule(line: str, source: Path, line_number: int) -> tuple[str, str]:
    try:
        kind, value = (part.strip() for part in line.split(",", 1))
    except ValueError as exc:
        raise RuleError(f"{source}:{line_number}: expected TYPE,value") from exc

    kind = kind.upper()
    if kind not in SUPPORTED_TYPES:
        raise RuleError(f"{source}:{line_number}: unsupported type {kind!r}")
    if not value:
        raise RuleError(f"{source}:{line_number}: value must not be empty")

    if kind in {"IP-CIDR", "IP-CIDR6"}:
        try:
            network = ipaddress.ip_network(value, strict=False)
        except ValueError as exc:
            raise RuleError(f"{source}:{line_number}: invalid network {value!r}") from exc
        expected_version = 4 if kind == "IP-CIDR" else 6
        if network.version != expected_version:
            raise RuleError(
                f"{source}:{line_number}: {kind} requires IPv{expected_version}"
            )
        value = str(network)
    elif kind in {"DOMAIN", "DOMAIN-SUFFIX"}:
        value = value.lower().rstrip(".")
        if not DOMAIN_RE.fullmatch(value):
            raise RuleError(f"{source}:{line_number}: invalid domain {value!r}")

    return kind, value


def load_sources() -> dict[str, list[tuple[str, str]]]:
    categories: dict[str, list[tuple[str, str]]] = {}
    global_owners: dict[tuple[str, str], str] = {}

    for source in sorted(SOURCE_DIR.glob("*.list")):
        category = source.stem
        rules: list[tuple[str, str]] = []
        local_seen: set[tuple[str, str]] = set()

        for line_number, raw_line in enumerate(source.read_text().splitlines(), start=1):
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            rule = parse_rule(line, source.relative_to(ROOT), line_number)
            if rule in local_seen:
                raise RuleError(f"{source.relative_to(ROOT)}:{line_number}: duplicate rule {rule}")
            if rule in global_owners:
                owner = global_owners[rule]
                raise RuleError(
                    f"{source.relative_to(ROOT)}:{line_number}: rule {rule} already belongs to {owner}"
                )
            local_seen.add(rule)
            global_owners[rule] = category
            rules.append(rule)

        categories[category] = rules

    if not categories:
        raise RuleError("no canonical .list files found")
    return categories


def render_plain(category: str, rules: list[tuple[str, str]], platform: str) -> str:
    lines = [f"# Generated from rules/source/{category}.list; do not edit."]
    for kind, value in rules:
        output_kind = QX_TYPE_MAP[kind] if platform == "quantumult-x" else kind
        lines.append(f"{output_kind},{value}")
    return "\n".join(lines) + "\n"


def render_mihomo(category: str, rules: list[tuple[str, str]]) -> str:
    payload = "payload:" if rules else "payload: []"
    lines = [
        f"# Generated from rules/source/{category}.list; do not edit.",
        payload,
    ]
    lines.extend(f"  - {kind},{value}" for kind, value in rules)
    return "\n".join(lines) + "\n"


def expected_outputs(categories: dict[str, list[tuple[str, str]]]) -> dict[Path, str]:
    outputs: dict[Path, str] = {}
    for category, rules in categories.items():
        outputs[Path("mihomo") / f"{category}.yaml"] = render_mihomo(category, rules)
        for platform in PLATFORMS[1:]:
            outputs[Path(platform) / f"{category}.list"] = render_plain(
                category, rules, platform
            )
    return outputs


def check_outputs(outputs: dict[Path, str]) -> int:
    failures: list[str] = []
    expected_paths = {DIST_DIR / relative for relative in outputs}
    existing_paths = {path for path in DIST_DIR.glob("**/*") if path.is_file()}

    for relative, content in outputs.items():
        destination = DIST_DIR / relative
        if not destination.exists():
            failures.append(f"missing {destination.relative_to(ROOT)}")
        elif destination.read_text() != content:
            failures.append(f"stale {destination.relative_to(ROOT)}")

    for extra in sorted(existing_paths - expected_paths):
        failures.append(f"unexpected {extra.relative_to(ROOT)}")

    if failures:
        print("Generated outputs are not current:", file=sys.stderr)
        for failure in failures:
            print(f"- {failure}", file=sys.stderr)
        return 1
    return 0


def write_outputs(outputs: dict[Path, str]) -> None:
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    expected_paths = {DIST_DIR / relative for relative in outputs}
    for existing in DIST_DIR.glob("**/*"):
        if existing.is_file() and existing not in expected_paths:
            existing.unlink()

    for relative, content in outputs.items():
        destination = DIST_DIR / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(content)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify committed outputs without modifying files",
    )
    args = parser.parse_args()

    try:
        categories = load_sources()
    except RuleError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    outputs = expected_outputs(categories)
    if args.check:
        return check_outputs(outputs)
    write_outputs(outputs)
    print(f"Generated {len(outputs)} files from {len(categories)} categories.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
