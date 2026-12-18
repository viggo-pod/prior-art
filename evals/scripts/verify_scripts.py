#!/usr/bin/env python3
"""Coverage and smoke verification of prior-art scripts (scripts/vet_repo.py).

Verifies command-line options, parsing logic, and standard behavior.
Usage: python3 verify_scripts.py
Exit code 0 = all checks pass, 1 = failures.
"""

from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path


def _find_root(p: Path, depth: int = 0) -> Path:
    if (p / "skills" / "prior-art").is_dir():
        return p
    if depth >= 5:
        raise RuntimeError("prior-art repo root not found within 5 levels")
    return _find_root(p.parent, depth + 1)


ROOT = _find_root(Path(__file__).resolve().parent)
VET_SCRIPT = ROOT / "skills" / "prior-art" / "scripts" / "vet_repo.py"

passed = []
failed = []


def check(name: str, cond: bool, detail: str = "") -> None:
    if cond:
        passed.append(name)
        print(f"  PASS  {name}{(' — ' + detail) if detail else ''}")
    else:
        failed.append(name)
        print(f"  FAIL  {name}{(' — ' + detail) if detail else ''}")


def main() -> int:
    print("Testing vet_repo.py...")

    # 1. Existence and execution check
    check("vet_repo.py exists", VET_SCRIPT.is_file(), str(VET_SCRIPT))

    # 2. Syntax / Compilation check
    proc = subprocess.run([sys.executable, "-m", "py_compile", str(VET_SCRIPT)], capture_output=True, text=True)
    check("vet_repo.py compiles cleanly", proc.returncode == 0, proc.stderr.strip())

    # 3. CLI --help check
    proc = subprocess.run([sys.executable, str(VET_SCRIPT), "--help"], capture_output=True, text=True)
    check("CLI --help exits 0", proc.returncode == 0)
    check("CLI --help contains usage", "vet_repo.py" in proc.stdout or "usage" in proc.stdout.lower())

    # 4. Import and test internal parsing routines
    sys.path.insert(0, str(VET_SCRIPT.parent))
    try:
        import vet_repo  # type: ignore

        # GitHub parsing
        gh1 = vet_repo._parse_github_repo("gh:astral-sh/ruff")
        gh2 = vet_repo._parse_github_repo("https://github.com/pallets/click.git")
        gh3 = vet_repo._parse_github_repo("https://github.com/torvalds/linux/blob/master/README")
        gh_invalid = vet_repo._parse_github_repo("invalid_target")

        check("parse gh: prefix", gh1 == "astral-sh/ruff", f"got {gh1}")
        check("parse github url with .git", gh2 == "pallets/click", f"got {gh2}")
        check("parse github url with extra path", gh3 == "torvalds/linux", f"got {gh3}")
        check("reject invalid target", gh_invalid is None)

        # Days since helper
        now_iso = datetime.now(timezone.utc).isoformat()
        past_10d_iso = (datetime.now(timezone.utc) - timedelta(days=10)).isoformat()
        check("days_since now is 0", vet_repo._days_since(now_iso) == 0)
        check("days_since 10d ago is 10", vet_repo._days_since(past_10d_iso) == 10)
        check("days_since None is None", vet_repo._days_since(None) is None)

    except Exception as exc:
        check("import vet_repo module", False, str(exc))

    # Summary
    print("-" * 50)
    print(f"Summary: {len(passed)} passed, {len(failed)} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
