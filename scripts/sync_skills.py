#!/usr/bin/env python3
"""Install and verify the SE skill bundle plus SE-Codex-local skills."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

SCHEMA_VERSION = 1
MANIFEST = "manifest.json"
LOCAL_SKILLS = {"se-kernel", "se-memory", "se-recover", "se-git"}


class SyncError(Exception):
    pass


def normalized_bytes(path: Path) -> bytes:
    data = path.read_bytes()
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return data
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    final_newline = text.endswith("\n")
    normalized = "\n".join(line.rstrip(" \t") for line in text.split("\n"))
    if final_newline and not normalized.endswith("\n"):
        normalized += "\n"
    return normalized.encode("utf-8")


def file_hash(path: Path) -> str:
    return hashlib.sha256(normalized_bytes(path)).hexdigest()


def read_json(path: Path) -> dict[str, Any]:
    try:
        with path.open("r", encoding="utf-8", newline="") as stream:
            value = json.load(stream)
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise SyncError(f"Cannot read {path}: {error}") from error
    if not isinstance(value, dict):
        raise SyncError(f"{path} must be a JSON object")
    return value


def write_json(path: Path, value: dict[str, Any]) -> None:
    with path.open("w", encoding="utf-8", newline="") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def _manifest_files(root: Path) -> list[dict[str, str]]:
    return [
        {"path": path.relative_to(root).as_posix(), "sha256": file_hash(path)}
        for path in sorted(root.rglob("*"))
        if path.is_file() and path.name != MANIFEST
    ]


def validate(root: Path) -> list[str]:
    problems: list[str] = []
    path = root / MANIFEST
    if not path.is_file():
        return [f"Missing {MANIFEST}"]
    try:
        manifest = read_json(path)
    except SyncError as error:
        return [str(error)]
    required = {"schema_version", "bundle_version", "source_repo", "source_commit", "local_source", "files"}
    for key in sorted(required - manifest.keys()):
        problems.append(f"manifest is missing field: {key}")
    if manifest.get("schema_version") != SCHEMA_VERSION:
        problems.append(f"Unsupported schema_version: {manifest.get('schema_version')!r}")
    items = manifest.get("files")
    if not isinstance(items, list):
        return [*problems, "manifest files must be an array"]
    expected: dict[str, str] = {}
    for index, item in enumerate(items):
        if not isinstance(item, dict) or set(item) != {"path", "sha256"}:
            problems.append(f"files[{index}] has an invalid format")
            continue
        relative, digest = item["path"], item["sha256"]
        candidate = Path(relative) if isinstance(relative, str) else Path()
        if not relative or "\\" in relative or candidate.is_absolute() or ".." in candidate.parts:
            problems.append(f"files[{index}] has an invalid path: {relative!r}")
        elif relative in expected:
            problems.append(f"manifest has a duplicate path: {relative}")
        elif not isinstance(digest, str) or len(digest) != 64:
            problems.append(f"files[{index}] has an invalid sha256: {relative}")
        else:
            expected[relative] = digest
    actual = {
        path.relative_to(root).as_posix()
        for path in root.rglob("*")
        if path.is_file() and path.name != MANIFEST
    }
    for relative in sorted(expected.keys() - actual):
        problems.append(f"Missing file: {relative}")
    for relative in sorted(actual - expected.keys()):
        problems.append(f"Unexpected file: {relative}")
    for relative in sorted(actual & expected.keys()):
        digest = file_hash(root / relative)
        if digest != expected[relative]:
            problems.append(f"Hash mismatch: {relative} (expected {expected[relative]}, actual {digest})")
    return problems


def _git_value(root: Path, *arguments: str) -> str:
    result = subprocess.run(
        ["git", "-c", f"safe.directory={root.as_posix()}", *arguments],
        cwd=root,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if result.returncode:
        raise SyncError(f"git {' '.join(arguments)} failed: {result.stderr.strip()}")
    return result.stdout.strip()


def _copy_skill(source: Path, destination: Path) -> None:
    if not (source / "SKILL.md").is_file():
        raise SyncError(f"Skill is missing SKILL.md: {source}")
    shutil.copytree(source, destination)


def _refuse_to_drop_translation(dest: Path) -> None:
    """The published skills are a translation; the upstream bundle is not."""
    if not (dest / MANIFEST).is_file():
        return
    translation = read_json(dest / MANIFEST).get("translation")
    if translation:
        language = translation.get("language") if isinstance(translation, dict) else translation
        raise SyncError(f"{dest} holds a translated edition ({language}); installing the bundle would replace it. "
                        "Use another --dest to compare, or pass --replace-translation to overwrite it")


def install(bundle: Path, local: Path, dest: Path, with_extended: bool, replace_translation: bool = False) -> None:
    if not replace_translation:
        _refuse_to_drop_translation(dest)
    source_manifest = read_json(bundle / MANIFEST)
    required = {"schema_version", "bundle_version", "source_repo", "source_commit", "files"}
    if required - source_manifest.keys():
        raise SyncError("SE bundle manifest is missing required fields")
    expected_source = {item["path"]: item["sha256"] for item in source_manifest["files"]}
    for relative, digest in expected_source.items():
        path = bundle / relative
        if not path.is_file() or file_hash(path) != digest:
            raise SyncError(f"SE bundle verification failed: {relative}")

    core = sorted(path for path in bundle.glob("se-*") if path.is_dir())
    if len(core) != 9:
        raise SyncError(f"SE bundle must contain 9 core skills, found {len(core)}")
    local_paths = sorted(path for path in local.glob("se-*") if path.is_dir())
    if {path.name for path in local_paths} != LOCAL_SKILLS:
        raise SyncError("skills-local must contain exactly se-kernel, se-memory, se-recover, and se-git")
    core_names = {path.name for path in core}
    # The bundle may retain extended variants of core skills for compatibility. The
    # canonical top-level core wins; --with-extended adds only distinct skill names.
    extended = (sorted(path for path in (bundle / "extended").glob("se-*")
                       if path.is_dir() and path.name not in core_names)
                if with_extended else [])
    names = [path.name for path in [*core, *extended, *local_paths]]
    duplicates = sorted({name for name in names if names.count(name) > 1})
    if duplicates:
        raise SyncError("Skill name conflict: " + ", ".join(duplicates))

    parent = dest.parent.resolve()
    parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=f".{dest.name}.stage-", dir=parent))
    backup = parent / f".{dest.name}.backup-{os.getpid()}"
    try:
        for source in [*core, *extended, *local_paths]:
            _copy_skill(source, stage / source.name)
        local_root = local.parent.resolve()
        combined = {
            "schema_version": SCHEMA_VERSION,
            "bundle_version": source_manifest["bundle_version"],
            "source_repo": source_manifest["source_repo"],
            "source_commit": source_manifest["source_commit"],
            "local_source": {
                "path": local.relative_to(local_root).as_posix(),
                "source_repo": _git_value(local_root, "remote", "get-url", "origin"),
                "source_commit": _git_value(local_root, "rev-parse", "HEAD"),
                "skills": sorted(LOCAL_SKILLS),
            },
            "with_extended": with_extended,
            "files": _manifest_files(stage),
        }
        write_json(stage / MANIFEST, combined)
        problems = validate(stage)
        if problems:
            raise SyncError("Staging directory verification failed:\n" + "\n".join(problems))
        if backup.exists():
            shutil.rmtree(backup)
        if dest.exists():
            os.replace(dest, backup)
        try:
            os.replace(stage, dest)
        except OSError:
            if backup.exists() and not dest.exists():
                os.replace(backup, dest)
            raise
        if backup.exists():
            shutil.rmtree(backup)
    finally:
        if stage.exists():
            shutil.rmtree(stage, ignore_errors=True)
        if backup.exists() and dest.exists():
            shutil.rmtree(backup, ignore_errors=True)


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description=__doc__)
    commands = result.add_subparsers(dest="command", required=True)
    install_parser = commands.add_parser("install")
    install_parser.add_argument("--bundle", type=Path, required=True)
    install_parser.add_argument("--dest", type=Path, required=True)
    install_parser.add_argument("--local", type=Path, default=Path(__file__).resolve().parents[1] / "skills-local")
    install_parser.add_argument("--with-extended", action="store_true")
    install_parser.add_argument("--replace-translation", action="store_true",
                                help="Overwrite a translated destination with the bundle's original text")
    check_parser = commands.add_parser("check")
    check_parser.add_argument("--dest", type=Path, required=True)
    return result


def main(argv: list[str] | None = None) -> int:
    arguments = parser().parse_args(argv)
    try:
        if arguments.command == "install":
            install(arguments.bundle.resolve(), arguments.local.resolve(), arguments.dest.resolve(), arguments.with_extended,
                    arguments.replace_translation)
        else:
            problems = validate(arguments.dest.resolve())
            if problems:
                raise SyncError("Verification failed:\n" + "\n".join(problems))
    except (OSError, SyncError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
