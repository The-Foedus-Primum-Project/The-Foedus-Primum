#!/usr/bin/env python3
"""
Single verification gate for The Foedus Primum.

Runs, in order, and fails if any step fails:
  0. release discovery                         every root-level release file matching RELEASE_FILE_RE
                                               (The_Foedus_Primum_vX.Y.md or _vX.Y.Z.md) is found
  1. scripts/verify_book1_lock.py              Book I SHA-256 lock (hard invariant) on every root
                                               release (v6.0.0, ...) and the archived v5.3.0, v5.2.1,
                                               and v5.2.0 releases
  2. scripts/verify_book1_lock.py --self-test  proves the lock trips on tampering
  3. scripts/check_cross_refs.py               every internal citation resolves (every root release
                                               and the v5.3.0 and v5.2.1 archives)
  4. scripts/check_cross_refs.py --self-test   proves the checker catches broken citations
  5. scripts/verify_book1_refs.py              Book I outward-reference and anchor lock on the
                                               newest root release (v6.0.0) against the archived
                                               v5.3.0 baseline
  6. scripts/verify_book1_refs.py --self-test  proves the anchor lock trips on mutation
  7. every suite listed in SUITES              formal verification battery

A text check passes only if it exits 0 and its output names every release file
it is required to cover (every discovered root release for the lock and the
cross-reference check; the newest root release for the anchor lock), so a
release file can never again be skipped silently by a filename pattern.

A suite passes only if it exits 0 and, where it prints JSON, every "status"
field in that JSON reads "PASS". Child processes run with `-E`, which drops
PYTHONOPTIMIZE, and never with `-O`: the suites encode their invariants as
`assert` statements, so they must run with assertions enabled.

The gate also fails if a .py file under tests/ is neither listed in SUITES nor
declared in NON_SUITE_MODULES. A newly added verification file therefore cannot
be skipped by accident: it must be registered here.

Usage:
  python3 scripts/run_verification.py [--out-dir DIR]

  --out-dir DIR  also write each step's stdout to DIR/<step>.out

Exit status: 0 if every step passes, 1 otherwise. Pure Python 3 stdlib.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Iterator, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent

# Root-level treaty release files: both vX.Y and vX.Y.Z filenames are accepted.
RELEASE_FILE_RE = re.compile(r"^The_Foedus_Primum_v(\d+)\.(\d+)(?:\.(\d+))?\.md$")

# Text-integrity checks, each run plain and with --self-test, before the suites.
# The second field names the release files the plain run must report on:
# "all" = every discovered root release; "latest" = the newest root release.
TEXT_CHECKS: Tuple[Tuple[str, str], ...] = (
    ("scripts/verify_book1_lock.py", "all"),
    ("scripts/check_cross_refs.py", "all"),
    ("scripts/verify_book1_refs.py", "latest"),
)

# Formal verification battery, in execution order (repo-relative paths).
SUITES: Tuple[str, ...] = (
    "tests/verification_suite/bench_cross_check.py",
    "tests/verification_suite/sim_fiscal_waterfall.py",
    "tests/verification_suite/fuzz_state_machine.py",
    "tests/verification_suite/fuzz_clocks_and_exits.py",
    "tests/verification_suite/fuzz_restraint_and_defense_clocks.py",
    "tests/verification_suite/sim_v6_breakers_and_floors.py",
    "tests/verification_suite/fuzz_v6_vaults_and_grids.py",
    "tests/verification_suite/fuzz_v6_intake_and_court.py",
)

# .py files under tests/ that are imported helpers, not runnable suites.
NON_SUITE_MODULES: Tuple[str, ...] = ()


def statuses(node: object) -> Iterator[object]:
    """Yield every value stored under a "status" key, at any depth."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "status":
                yield value
            yield from statuses(value)
    elif isinstance(node, list):
        for item in node:
            yield from statuses(item)


def release_files() -> List[Path]:
    """Root-level release files, oldest to newest by version number."""
    found = []
    for p in REPO_ROOT.iterdir():
        m = RELEASE_FILE_RE.match(p.name)
        if p.is_file() and m:
            found.append((tuple(int(g or 0) for g in m.groups()), p))
    return [p for _, p in sorted(found)]


def unregistered_test_files() -> List[str]:
    known = set(SUITES) | set(NON_SUITE_MODULES)
    found = (
        p.relative_to(REPO_ROOT).as_posix()
        for p in (REPO_ROOT / "tests").rglob("*.py")
        if "__pycache__" not in p.parts and p.name != "__init__.py"
    )
    return sorted(f for f in found if f not in known)


def run_step(label: str, argv: List[str], out_dir: Optional[Path], parse_json: bool,
             must_cover: Tuple[str, ...] = ()) -> bool:
    env = {k: v for k, v in os.environ.items() if k != "PYTHONOPTIMIZE"}
    started = time.monotonic()
    proc = subprocess.run(
        [sys.executable, "-E", *argv],
        cwd=REPO_ROOT,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    elapsed = time.monotonic() - started

    problems: List[str] = []
    if proc.returncode != 0:
        problems.append(f"exit {proc.returncode}")
    uncovered = [name for name in must_cover if name not in proc.stdout]
    if uncovered:
        problems.append(f"did not check release file(s): {uncovered}")
    if parse_json and proc.returncode == 0:
        try:
            found = list(statuses(json.loads(proc.stdout)))
        except json.JSONDecodeError as exc:
            problems.append(f"stdout is not valid JSON ({exc})")
        else:
            if not found:
                problems.append('no "status" field in JSON output')
            bad = [s for s in found if s != "PASS"]
            if bad:
                problems.append(f"non-PASS status value(s): {bad}")

    if out_dir is not None:
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / f"{Path(argv[0]).stem}{'_selftest' if '--self-test' in argv else ''}.out").write_text(
            proc.stdout, encoding="utf-8"
        )

    passed = not problems
    print(f"[{'PASS' if passed else 'FAIL'}] {label}  ({elapsed:.1f}s)" + ("" if passed else f"  -- {'; '.join(problems)}"))
    if not parse_json or not passed:
        for line in proc.stdout.rstrip().splitlines():
            print(f"    {line}")
    if not passed and proc.stderr.strip():
        for line in proc.stderr.rstrip().splitlines()[-20:]:
            print(f"    stderr: {line}")
    return passed


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Run the Book I locks, the cross-reference check, and the formal verification battery.")
    parser.add_argument("--out-dir", type=Path, default=None, help="write each step's stdout to this directory")
    args = parser.parse_args(argv)
    out_dir = args.out_dir.resolve() if args.out_dir else None

    print(f"Foedus Primum verification gate -- {sys.executable} (Python {sys.version.split()[0]})")
    results: List[bool] = []

    orphans = unregistered_test_files()
    print(f"[{'FAIL' if orphans else 'PASS'}] suite registry: {len(SUITES)} registered suite(s)" + (f"; unregistered under tests/: {orphans}" if orphans else ""))
    results.append(not orphans)

    releases = release_files()
    names = [p.name for p in releases]
    print(f"[{'PASS' if releases else 'FAIL'}] release discovery: {len(releases)} root release file(s): {names}")
    results.append(bool(releases))

    missing = [s for s in SUITES if not (REPO_ROOT / s).is_file()]
    if missing:
        print(f"[FAIL] registered suite(s) missing on disk: {missing}")
        results.append(False)

    for script, scope in TEXT_CHECKS:
        cover = tuple(names) if scope == "all" else tuple(names[-1:])
        results.append(run_step(script, [script], out_dir, parse_json=False, must_cover=cover))
        results.append(run_step(f"{script} --self-test", [script, "--self-test"], out_dir, parse_json=False))
    for suite in SUITES:
        if suite not in missing:
            results.append(run_step(suite, [suite], out_dir, parse_json=True))

    failed = results.count(False)
    if failed:
        print(f"GATE: FAIL -- {failed} of {len(results)} step(s) failed.")
        return 1
    print(f"GATE: PASS -- {len(results)}/{len(results)} steps green.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
