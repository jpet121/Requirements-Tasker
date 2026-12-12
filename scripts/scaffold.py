#!/usr/bin/env python3
"""Install missing program files without overwriting existing user material."""
import argparse
import contextlib
import hashlib
import json
from pathlib import Path
import shutil
import sys

sys.dont_write_bytecode = True
from tasker import SafetyError, safe_component, writer

PROGRAM = ['.gitattributes', '.github/workflows/ci.yml', '.gitignore', '.tasker.json', 'AGENTS.md', 'CHANGELOG.md', 'CONTRIBUTING.md', 'DECISIONS.md', 'LICENSE', 'PUBLIC_FILES.json', 'README.md', 'SECURITY.md', 'START_HERE.md', 'TASKER.md', 'VERSION', 'docs/DEBUG-LEARNING.md', 'docs/HUMAN-FIRST.md', 'docs/PRIVACY.md', 'docs/RECORDS.md', 'docs/RELEASING.md', 'docs/VERIFICATION.md', 'examples/REQUEST.md', 'examples/REQUIREMENTS.md', 'learning/lessons.json', 'references/README.md', 'repository-metadata.json', 'scripts/check_public.py', 'scripts/package_release.py', 'scripts/quality.py', 'scripts/scaffold.py', 'scripts/tasker.py', 'scripts/test_controls.py', 'scripts/test_public.py', 'scripts/test_quality.py', 'scripts/test_redteam.py', 'scripts/test_upgrade.py', 'stages/01-draft.md', 'stages/02-review-repair.md']


def install(source, target):
    target = Path(target).absolute()
    for path in [*reversed(target.parents), target]:
        safe_component(path)
    if (target / ".tasker.json").exists():
        marker = json.loads((target / ".tasker.json").read_text(encoding="utf-8"))
        if marker.get("kind") != "requirements-tasker":
            raise SafetyError("Conflicting target marker; reconcile before installing")
    target.mkdir(parents=True, exist_ok=True)
    for relative in ("runs", "archives", "references", "stages", "scripts", ".control", "learning", "docs", "verification", "build", "build/checkpoints"):
        path = target / relative
        safe_component(path)
        path.mkdir(exist_ok=True)
    result = {"added": [], "preserved": [], "different_preserved": []}
    guard = writer(target) if (target / ".tasker.json").exists() else contextlib.nullcontext()
    with guard:
        for relative in PROGRAM:
            src, dest = source / relative, target / relative
            cursor = target
            for part in Path(relative).parent.parts:
                cursor = cursor / part
                safe_component(cursor)
                cursor.mkdir(exist_ok=True)
            safe_component(dest.parent)
            safe_component(dest)
            if not src.is_file():
                continue
            payload = (b'{"format":1,"lessons":[],"history":[]}\n'
                       if relative == 'learning/lessons.json' else src.read_bytes())
            if dest.exists():
                if not dest.is_file():
                    raise SafetyError(f"Conflicting destination type: {dest}")
                key = "preserved" if hashlib.sha256(payload).digest() == hashlib.sha256(dest.read_bytes()).digest() else "different_preserved"
                result[key].append(relative)
            else:
                # Exclusive create: a concurrent user edit is not overwritten.
                with dest.open("xb") as stream:
                    stream.write(payload)
                result["added"].append(relative)
    return result


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--target", required=True)
    selected = args.parse_args()
    try:
        print(json.dumps(install(Path(__file__).resolve().parent.parent, Path(selected.target)), indent=2))
    except (SafetyError, OSError, ValueError) as exc:
        print(json.dumps({"error": str(exc)}))
        sys.exit(2)
