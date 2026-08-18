#!/usr/bin/env python3
"""Maintain the local mapping from project roots to Notion Kanban boards."""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Any


SCHEMA_VERSION = 1


def codex_home() -> Path:
    configured = os.environ.get("CODEX_HOME")
    if configured:
        return Path(configured).expanduser()
    return Path.home() / ".codex"


NEW_DEFAULT_REGISTRY = codex_home() / "notion-kanban" / "boards.json"
LEGACY_DEFAULT_REGISTRY = codex_home() / "taskboard" / "boards.json"


def default_registry() -> Path:
    if NEW_DEFAULT_REGISTRY.exists() or not LEGACY_DEFAULT_REGISTRY.exists():
        return NEW_DEFAULT_REGISTRY
    return LEGACY_DEFAULT_REGISTRY


class RegistryError(ValueError):
    pass


def normalized_path(value: str) -> str:
    return str(Path(value).expanduser().resolve())


def empty_registry() -> dict[str, Any]:
    return {"schema_version": SCHEMA_VERSION, "projects": []}


def load_registry(path: Path) -> dict[str, Any]:
    if not path.exists():
        return empty_registry()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RegistryError(f"Cannot read registry: {exc}") from exc
    validate_registry(data)
    return data


def validate_registry(data: Any) -> None:
    if not isinstance(data, dict) or data.get("schema_version") != SCHEMA_VERSION:
        raise RegistryError(f"Registry must use schema_version {SCHEMA_VERSION}")
    projects = data.get("projects")
    if not isinstance(projects, list):
        raise RegistryError("Registry projects must be a list")

    seen_ids: set[str] = set()
    seen_roots: set[str] = set()
    for project in projects:
        if not isinstance(project, dict):
            raise RegistryError("Each project mapping must be an object")
        project_id = project.get("id")
        roots = project.get("roots")
        board_url = project.get("board_url")
        if not isinstance(project_id, str) or not project_id.strip():
            raise RegistryError("Each project needs a non-empty id")
        if project_id in seen_ids:
            raise RegistryError(f"Duplicate project id: {project_id}")
        seen_ids.add(project_id)
        if not isinstance(roots, list) or not roots:
            raise RegistryError(f"Project {project_id} needs at least one root")
        for root in roots:
            if not isinstance(root, str) or not Path(root).is_absolute():
                raise RegistryError(f"Project {project_id} has a non-absolute root")
            normalized = normalized_path(root)
            if normalized in seen_roots:
                raise RegistryError(f"Duplicate project root: {normalized}")
            seen_roots.add(normalized)
        if not isinstance(board_url, str) or not board_url.startswith("https://"):
            raise RegistryError(f"Project {project_id} needs an https board_url")
        database_url = project.get("database_url")
        if database_url is not None and (
            not isinstance(database_url, str) or not database_url.startswith("https://")
        ):
            raise RegistryError(f"Project {project_id} database_url must use https")


def write_registry(path: Path, data: dict[str, Any]) -> None:
    validate_registry(data)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    with tempfile.NamedTemporaryFile(
        "w", encoding="utf-8", dir=path.parent, delete=False
    ) as handle:
        handle.write(payload)
        temporary = Path(handle.name)
    os.chmod(temporary, 0o600)
    temporary.replace(path)


def project_for_path(data: dict[str, Any], candidate: str) -> dict[str, Any] | None:
    target = Path(normalized_path(candidate))
    matches: list[tuple[int, dict[str, Any]]] = []
    for project in data["projects"]:
        for root_value in project["roots"]:
            root = Path(normalized_path(root_value))
            try:
                target.relative_to(root)
            except ValueError:
                continue
            matches.append((len(root.parts), project))
    if not matches:
        return None
    matches.sort(key=lambda item: item[0], reverse=True)
    return matches[0][1]


def nearest_existing_parent(path: Path) -> Path:
    candidate = path
    while not candidate.exists() and candidate != candidate.parent:
        candidate = candidate.parent
    return candidate


def command_bind(args: argparse.Namespace) -> dict[str, Any]:
    path = Path(args.registry)
    data = load_registry(path)
    roots = [normalized_path(root) for root in args.root]
    project = {
        "id": args.project,
        "roots": roots,
        "board_url": args.board_url,
    }
    if args.database_url:
        project["database_url"] = args.database_url

    remaining = [item for item in data["projects"] if item["id"] != args.project]
    conflicting = {
        normalized_path(root)
        for item in remaining
        for root in item["roots"]
    }.intersection(roots)
    if conflicting:
        raise RegistryError(f"Project root already bound: {sorted(conflicting)[0]}")
    remaining.append(project)
    data["projects"] = sorted(remaining, key=lambda item: item["id"])
    write_registry(path, data)
    return {"status": "bound", "project": project, "registry": str(path)}


def command_resolve(args: argparse.Namespace) -> dict[str, Any]:
    path = Path(args.registry)
    data = load_registry(path)
    project = project_for_path(data, args.path)
    if project is None:
        return {
            "status": "unbound",
            "path": normalized_path(args.path),
            "registry": str(path),
        }
    return {"status": "resolved", "project": project, "registry": str(path)}


def command_list(args: argparse.Namespace) -> dict[str, Any]:
    path = Path(args.registry)
    data = load_registry(path)
    return {"status": "ok", "projects": data["projects"], "registry": str(path)}


def command_unbind(args: argparse.Namespace) -> dict[str, Any]:
    path = Path(args.registry)
    data = load_registry(path)
    before = len(data["projects"])
    data["projects"] = [item for item in data["projects"] if item["id"] != args.project]
    if len(data["projects"]) == before:
        return {"status": "not_found", "project": args.project, "registry": str(path)}
    write_registry(path, data)
    return {"status": "unbound", "project": args.project, "registry": str(path)}


def command_validate(args: argparse.Namespace) -> dict[str, Any]:
    path = Path(args.registry)
    data = load_registry(path)
    return {
        "status": "valid",
        "project_count": len(data["projects"]),
        "registry": str(path),
    }


def command_doctor(args: argparse.Namespace) -> dict[str, Any]:
    path = Path(args.registry)
    data = load_registry(path)
    probe = nearest_existing_parent(path.parent)
    writable = os.access(probe, os.W_OK)
    project = project_for_path(data, args.path)
    issues: list[dict[str, str]] = []
    if not writable:
        issues.append(
            {
                "code": "REGISTRY_NOT_WRITABLE",
                "message": f"Registry parent is not writable: {probe}",
            }
        )
    if project is None:
        issues.append(
            {
                "code": "PROJECT_UNBOUND",
                "message": "Run /nk init to bind this project to a Notion board.",
            }
        )
    return {
        "status": "ready" if not issues else "needs_attention",
        "local_registry": {
            "path": str(path),
            "exists": path.exists(),
            "writable": writable,
            "project_count": len(data["projects"]),
        },
        "project_path": normalized_path(args.path),
        "project": project,
        "issues": issues,
        "notion_access": "check_with_connector_or_authenticated_browser",
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", default=str(default_registry()))
    subparsers = parser.add_subparsers(dest="command", required=True)

    bind = subparsers.add_parser("bind")
    bind.add_argument("--project", required=True)
    bind.add_argument("--root", action="append", required=True)
    bind.add_argument("--board-url", required=True)
    bind.add_argument("--database-url")
    bind.set_defaults(handler=command_bind)

    resolve = subparsers.add_parser("resolve")
    resolve.add_argument("--path", required=True)
    resolve.set_defaults(handler=command_resolve)

    listing = subparsers.add_parser("list")
    listing.set_defaults(handler=command_list)

    unbind = subparsers.add_parser("unbind")
    unbind.add_argument("--project", required=True)
    unbind.set_defaults(handler=command_unbind)

    validate = subparsers.add_parser("validate")
    validate.set_defaults(handler=command_validate)

    doctor = subparsers.add_parser("doctor")
    doctor.add_argument("--path", required=True)
    doctor.set_defaults(handler=command_doctor)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        result = args.handler(args)
    except RegistryError as exc:
        print(json.dumps({"status": "error", "error": str(exc)}, ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
