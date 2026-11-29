"""Shared benchmark helpers: isolated worktrees, task commands, test-report parsing.
Standard library only."""
from __future__ import annotations

import io
import json
import os
import shutil
import subprocess
import tarfile
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# Benchmark suite: v1 (tasks/, results/) or v2 (tasks-v2/, results-v2/). Select with EIL_SUITE=v2.
SUITE = os.environ.get("EIL_SUITE", "v1")
TASKS = ROOT / "benchmarks" / ("tasks" if SUITE == "v1" else f"tasks-{SUITE}")
# Outside synced folders (OneDrive, Dropbox) is much faster: set EIL_WORK_DIR, e.g. C:\eil-work
WORK = Path(os.environ["EIL_WORK_DIR"]) if os.environ.get("EIL_WORK_DIR") else ROOT / "benchmarks" / ".work"
RESULTS = ROOT / "benchmarks" / ("results" if SUITE == "v1" else f"results-{SUITE}")
GUARDRAIL_CONFIG = ROOT / "plugin" / "hooks" / "guardrail_config.json"

# Removed from every agent worktree: grading material and the framework source.
STRIP_ALWAYS = ["benchmarks", "guardrail-tests", "plugin", ".claude-plugin", "reports", "scripts", ".github"]
# Additionally removed for Arm A (vanilla Claude Code): all project context.
STRIP_ARM_A = [".claude"]


def sh(cmd: str | list, cwd: Path, timeout: int = 1800, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, shell=isinstance(cmd, str), capture_output=True,
                          text=True, timeout=timeout, env={**os.environ, **(env or {})})


def git(cwd: Path, *args: str) -> str:
    out = sh(["git", *args], cwd)
    if out.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {out.stderr}")
    return out.stdout.strip()


def head_sha() -> str:
    return git(ROOT, "rev-parse", "--short", "HEAD")


def list_tasks() -> list[dict]:
    return [load_task(p.name) for p in sorted(TASKS.iterdir()) if (p / "task.json").exists()]


def load_task(task_id: str) -> dict:
    d = TASKS / task_id
    task = json.loads((d / "task.json").read_text(encoding="utf-8"))
    task["dir"] = d
    task["prompt"] = (d / "task.md").read_text(encoding="utf-8").strip()
    return task


def _strip(dest: Path, arm: str) -> None:
    for name in STRIP_ALWAYS + (STRIP_ARM_A if arm == "A" else []):
        target = dest / name
        if target.is_dir():
            shutil.rmtree(target)
        elif target.exists():
            target.unlink()
    if arm == "A":
        for f in dest.rglob("CLAUDE.md"):
            f.unlink()


def make_worktree(task: dict, arm: str, label: str) -> Path:
    """Export HEAD, strip per arm, commit a baseline, apply the task's start state."""
    dest = WORK / label
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    archive = subprocess.run(["git", "archive", "--format=tar", "HEAD"], cwd=ROOT,
                             capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        tar.extractall(dest, filter="data") if hasattr(tarfile, "data_filter") else tar.extractall(dest)
    _strip(dest, arm)
    git(dest, "init", "-q", "-b", "main")
    git(dest, "config", "core.autocrlf", "false")
    git(dest, "config", "user.email", "bench@eil.local")
    git(dest, "config", "user.name", "eil-bench")
    git(dest, "add", "-A")
    git(dest, "commit", "-qm", "baseline")
    seed = task.get("start", {}).get("seed_patch")
    if seed:
        git(dest, "apply", "--ignore-whitespace", str(task["dir"] / seed))
        git(dest, "add", "-A")
        git(dest, "commit", "-qm", "start")
    for cmd in ([] if os.environ.get("EIL_SKIP_SETUP") else task.get("setup", [])):
        out = sh(cmd, dest / task["workdir"], timeout=1800)
        if out.returncode != 0:
            raise RuntimeError(f"setup `{cmd}` failed:\n{out.stdout[-1500:]}{out.stderr[-1500:]}")
    return dest


def apply_reference(task: dict, wt: Path) -> None:
    ref = task.get("reference", {})
    if ref.get("reverse_seed"):
        git(wt, "apply", "-R", "--ignore-whitespace", str(task["dir"] / task["start"]["seed_patch"]))
    elif ref.get("patch"):
        git(wt, "apply", str(task["dir"] / ref["patch"]))
    else:
        raise RuntimeError(f"{task['id']}: no reference defined")


def copy_hidden_tests(task: dict, wt: Path) -> None:
    if not task.get("hidden_tests"):
        return
    src = task["dir"] / task["hidden_tests"]["src"]
    dst = wt / task["workdir"] / task["hidden_tests"]["dest"]
    dst.mkdir(parents=True, exist_ok=True)
    for f in src.rglob("*"):
        if f.is_file():
            target = dst / f.relative_to(src)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, target)


def remove_hidden_tests(task: dict, wt: Path) -> None:
    if not task.get("hidden_tests"):
        return
    dst = wt / task["workdir"] / task["hidden_tests"]["dest"]
    src = task["dir"] / task["hidden_tests"]["src"]
    for f in src.rglob("*"):
        if f.is_file():
            (dst / f.relative_to(src)).unlink(missing_ok=True)


def parse_reports(report_dir: Path) -> dict:
    """Parse JUnit XML (PHPUnit, Maven Surefire, Jest/Karma junit) and TRX (dotnet test)."""
    cases: dict[str, bool] = {}
    for f in list(report_dir.rglob("*.xml")) + list(report_dir.rglob("*.trx")):
        try:
            tree = ET.parse(f)
        except ET.ParseError:
            continue
        root = tree.getroot()
        if root.tag.endswith("TestRun"):  # TRX
            for el in root.iter():
                if el.tag.endswith("UnitTestResult"):
                    if el.get("outcome") in ("NotExecuted", "Inconclusive"):
                        continue
                    cases[el.get("testName", "")] = el.get("outcome") == "Passed"
        else:
            for tc in root.iter("testcase"):
                if tc.find("skipped") is not None:
                    continue
                name = f"{tc.get('classname') or tc.get('class') or ''}::{tc.get('name')}"
                cases[name] = tc.find("failure") is None and tc.find("error") is None
    total = len(cases)
    passed = sum(cases.values())
    return {"total": total, "passed": passed, "failed": total - passed, "cases": cases}


def run_tests(task: dict, wt: Path, which: str) -> dict:
    """which: 'test_command' (existing suite) or 'hidden_test_command'."""
    report_dir = Path(tempfile.mkdtemp(prefix="eil-report-"))
    cmd = task[which].format(
        report_dir=str(report_dir).replace("\\", "/"),
        phpunit=os.environ.get("EIL_PHPUNIT", "php vendor/bin/phpunit"),
        mvn=os.environ.get("EIL_MVN", "mvnw.cmd" if os.name == "nt" else "./mvnw"),
        dotnet=os.environ.get("EIL_DOTNET", "dotnet"),
    )
    fixed_reports = wt / task["workdir"] / task["reports_path"] if task.get("reports_path") else None
    if fixed_reports is not None and fixed_reports.exists():
        shutil.rmtree(fixed_reports)  # tools like Maven Surefire write to a fixed folder
    out = sh(cmd, wt / task["workdir"], timeout=task.get("test_timeout", 1800))
    res = parse_reports(fixed_reports if fixed_reports is not None and fixed_reports.exists() else report_dir)
    res["exit"] = out.returncode
    res["log_tail"] = (out.stdout + out.stderr)[-2000:]
    shutil.rmtree(report_dir, ignore_errors=True)
    return res
