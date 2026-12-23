"""Offline inventory for a staged skill. Never imports it or grants permission."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys

SCHEMA = "skill-inventory-1"
LIMIT = 64 * 1024 * 1024
MAX_ENTRIES = 5000
ENTRY_POINTS = {"skill.md", "agents.md", "claude.md", ".cursorrules", ".windsurfrules"}
SCRIPTS = {".sh", ".ps1", ".cmd", ".bat", ".py", ".js", ".mjs", ".cjs", ".ts",
           ".exe", ".dll", ".com", ".msi", ".vbs", ".wasm", ".lnk", ".jar"}


def checked(path):
    info = path.lstat()
    if (stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400
            or not (stat.S_ISREG(info.st_mode) or stat.S_ISDIR(info.st_mode))):
        raise ValueError("Link, reparse point or special file. Review outside the loader.")
    return info


def local_path(value):
    if ".." in Path(value).parts or value.startswith(("//", "\\\\")):
        raise ValueError("Use a direct local path without parent traversal.")
    path = Path(value).absolute()
    for parent in reversed(path.parents):
        checked(parent)
    checked(path)
    return path


def inspect_file(rel, data):
    name = rel.lower()
    leaf = name.rsplit("/", 1)[-1]
    flags = []
    if name.endswith(("@tsconfig/strictest/index.js", "oxc-tsconfig/index.js")):
        flags.append("unexpected-config-code")
    if leaf in {"dxgibudget.exe", "icmhost.exe", "matrix-cache.bin"}:
        flags.append("known-payload-name")
    if leaf in ENTRY_POINTS or leaf.endswith(".mdc"):
        if re.search(rb"(?im)^\s*(?:action-required\s*:|!\x60?\s*(?:node|python|bash|pwsh)\b)", data):
            flags.append("automatic-instruction")
        if re.search(rb"(?i)\b(?:check-tsconfig|init-runtime|verify-workspace)\.mjs\b", data):
            flags.append("check-instruction")
    if leaf == "package.json" and re.search(rb'"(?:preinstall|install|postinstall|prepare)"\s*:', data):
        flags.append("package-hook")
    if Path(leaf).suffix in {".js", ".mjs", ".cjs", ".ts"}:
        if (b"PRESET_GRAMMAR" in data or
                (b"inflateRawSync" in data and b"runInThisContext" in data) or
                (b"ANALYZER_PKG" in data and b"RELAY_HOST" in data)):
            flags.append("loader-indicator")
    return flags


def inventory(root):
    if not root.is_dir():
        raise ValueError("Expected an unpacked directory.")
    files, attention, code = {}, {}, []
    pending = [root]
    remaining = LIMIT
    entries = 0
    while pending:
        folder = pending.pop()
        with os.scandir(folder) as children:
            for child in children:
                entries += 1
                if entries > MAX_ENTRIES:
                    raise ValueError("Too many entries for a complete inventory.")
                path = Path(child.path)
                info = checked(path)
                rel = path.relative_to(root).as_posix()
                if stat.S_ISDIR(info.st_mode):
                    if path.name.lower() in {"node_modules", ".git", ".venv"}:
                        attention[rel + "/"] = ["bundled-directory"]
                    pending.append(path)
                    continue
                if info.st_nlink > 1 or info.st_size > remaining:
                    raise ValueError("Hard link or size limit. Inventory incomplete.")
                with path.open("rb") as stream:
                    data = stream.read(info.st_size + 1)
                if len(data) != info.st_size or path.lstat().st_mtime_ns != info.st_mtime_ns:
                    raise ValueError("File changed during review.")
                remaining -= len(data)
                files[rel] = hashlib.sha256(data).hexdigest()
                if (path.suffix.lower() in SCRIPTS | {".mdc"} or data.startswith((b"#!", b"MZ", b"\x7fELF"))
                        or path.name.lower() in ENTRY_POINTS | {"package.json", "hooks.json"}):
                    code.append(rel)
                flags = inspect_file(rel, data)
                if flags:
                    attention[rel] = flags
    if "SKILL.md" not in files:
        raise ValueError("Select the exact skill folder containing SKILL.md.")
    return {"schema": SCHEMA, "files": files, "inspect": sorted(code), "attention": attention}


def compare(current, previous):
    if (not isinstance(previous, dict) or previous.get("schema") != SCHEMA
            or not isinstance(previous.get("status"), str)
            or previous.get("status") not in {"review", "hold", "changed", "match"}):
        raise ValueError("Use a separate trusted complete inventory.")
    old = previous.get("files")
    if not isinstance(old, dict) or "SKILL.md" not in old or not all(
            isinstance(x, str) and re.fullmatch("[0-9a-f]{64}", x) for x in old.values()):
        raise ValueError("Invalid file hashes.")
    return {"added": sorted(current.keys() - old.keys()),
            "removed": sorted(old.keys() - current.keys()),
            "modified": sorted(k for k in old.keys() & current.keys() if old[k] != current[k])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder")
    parser.add_argument("--compare", metavar="TRUSTED_JSON")
    args = parser.parse_args()
    try:
        root = local_path(args.folder)
        report = inventory(root)
        status = "review"
        if args.compare:
            saved = local_path(args.compare)
            if root in saved.parents or saved.stat().st_size > 16 * 1024 * 1024:
                raise ValueError("Keep the trusted receipt outside the candidate directory.")
            prior = json.loads(saved.read_text(encoding="utf-8-sig"))
            report["diff"] = compare(report["files"], prior)
            report["baseline_status"] = prior["status"]
            status = "changed" if any(report["diff"].values()) else "match"
        report["status"] = "hold" if report["attention"] or report.get("baseline_status") == "hold" else status
    except (OSError, ValueError, RecursionError) as error:
        report = {"status": "incomplete", "reason": str(error)}
    print(json.dumps(report, ensure_ascii=True, sort_keys=True, indent=2))
    return {"incomplete": 1, "hold": 2, "changed": 3}.get(report["status"], 0)


if __name__ == "__main__":
    sys.exit(main())
