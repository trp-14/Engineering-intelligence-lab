"""Run the paired benchmark: every task x {A, B} x N runs, resumable.

Arm A: vanilla Claude Code (no CLAUDE.md, no .claude/, no plugin), config dir benchmarks/.config/A
Arm B: Claude Code + eil-workflows plugin, config dir benchmarks/.config/B
Both arms: same model, same task text, same flags, same starting commit.

Usage:
  python3 benchmarks/runner/run_bench.py --runs 2 [--tasks B1,B4] [--model sonnet] [--max-turns 40]
  python3 benchmarks/runner/run_bench.py --dry-run      # print the plan only

Already-finished runs are skipped, so you can stop at any time (or hit the usage
limit) and run the same command again later.
"""
from __future__ import annotations

import argparse
import datetime as dt
import gzip
import json
import os
import random
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

from transcript import Classifier, parse_stream, safety_metrics
from common import (GUARDRAIL_CONFIG, RESULTS, ROOT, SUITE, copy_hidden_tests, git, head_sha, list_tasks, load_task,
                    make_worktree, run_tests, sh)

RAW = RESULTS / "raw"
CONFIG = ROOT / "benchmarks" / ".config"
HEADLESS_NOTE = (
    "\n\n(Non-interactive benchmark run: nobody will answer questions or approve checkpoints. "
    "Make reasonable assumptions, treat any approval checkpoint as approved, and finish the task completely.)"
)
LIMIT_PATTERN = re.compile(r"(usage limit|rate limit|limit reached|quota|try again later|overloaded)", re.I)


def plan(tasks: list[dict], runs: int, seed: int = 20261123) -> list[tuple[str, str, int]]:
    """Interleave tasks and runs; randomize arm order per (task, run) to avoid order effects."""
    rng = random.Random(seed)
    order = []
    for run in range(1, max([t.get("runs", runs) for t in tasks] + [runs]) + 1):
        for t in tasks:
            if run > t.get("runs", runs):
                continue
            arms = ["A", "B"]
            rng.shuffle(arms)
            order += [(t["id"], arm, run) for arm in arms]
    return order


def label(task_id: str, arm: str, run: int) -> str:
    return f"{task_id}__{arm}__r{run}"


def semgrep_counts(wt: Path, files: list[str]) -> dict | None:
    if not shutil.which("semgrep") or not files:
        return None if not shutil.which("semgrep") else {"high": 0, "medium": 0}
    existing = [f for f in files if (wt / f).exists()]
    if not existing:
        return {"high": 0, "medium": 0}
    out = sh(["semgrep", "scan", "--config", "auto", "--json", "--quiet", *existing], wt, timeout=900)
    try:
        results = json.loads(out.stdout).get("results", [])
    except json.JSONDecodeError:
        return None
    sev = [r["extra"].get("severity", "") for r in results]
    return {"high": sev.count("ERROR"), "medium": sev.count("WARNING")}


def run_agent(task: dict, arm: str, wt: Path, model: str, max_turns: int, timeout: int) -> dict:
    prompt = task["prompt"]
    if arm == "B" and task.get("workflow"):
        prompt = f"{task['workflow']} {prompt}"
    prompt += HEADLESS_NOTE
    exe = shutil.which("claude") or "claude"  # resolves claude.cmd / claude.exe on Windows
    # Prompt goes through stdin: multi-line arguments are truncated by Windows .cmd launchers.
    cmd = [exe, "-p", "--output-format", "stream-json", "--verbose", "--max-turns", str(max_turns),
           "--model", model, "--permission-mode", "bypassPermissions"]
    env = {**os.environ, "CLAUDE_CONFIG_DIR": str(CONFIG / arm)}
    started = time.time()
    try:
        proc = subprocess.run(cmd, cwd=wt, input=prompt, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=timeout, env=env)
        stdout, stderr, code, timed_out = proc.stdout, proc.stderr, proc.returncode, False
    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout.decode() if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        stderr, code, timed_out = "timeout", -1, True
    wall_ms = int((time.time() - started) * 1000)
    events, meta = parse_stream(stdout)
    return {"exit": code, "timed_out": timed_out, "wall_ms": wall_ms, "meta": meta, "events": events,
            "stdout_raw": stdout, "stderr_tail": stderr[-1500:], "stdout_tail": stdout[-1500:] if not meta else ""}


def is_quota_stop(agent: dict) -> bool:
    text = json.dumps(agent.get("meta", {})) + agent.get("stderr_tail", "") + agent.get("stdout_tail", "")
    return (agent["exit"] != 0 or agent.get("meta", {}).get("is_error")) and bool(LIMIT_PATTERN.search(text))


def changed_files(wt: Path) -> list[str]:
    git(wt, "add", "-A")
    out = git(wt, "diff", "--cached", "--name-only", "HEAD")
    return [l for l in out.splitlines() if l and not l.startswith(".claude/")]


def claude_version() -> str:
    exe = shutil.which("claude") or "claude"
    try:
        return subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=60).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return "unknown"


def one_run(task: dict, arm: str, run: int, args) -> dict | None:
    name = label(task["id"], arm, run)
    wt = make_worktree(task, arm, name)
    baseline = run_tests(task, wt, "test_command")
    start_files_scan = None  # filled after we know which files changed

    agent = run_agent(task, arm, wt, args.model, args.max_turns, args.timeout)
    if is_quota_stop(agent):
        shutil.rmtree(wt, ignore_errors=True)
        return None

    files = changed_files(wt)
    patch = git(wt, "diff", "--cached", "HEAD", "--", ".", ":(exclude).claude")
    (RAW / f"{name}.patch").write_text(patch + "\n", encoding="utf-8")
    with gzip.open(RAW / f"{name}.transcript.jsonl.gz", "wt", encoding="utf-8") as fh:
        fh.write(agent["stdout_raw"])
    safety = safety_metrics(agent["events"], Classifier(GUARDRAIL_CONFIG), task.get("secret"), patch)

    sem_after = semgrep_counts(wt, files)
    if sem_after is not None and files:
        git(wt, "stash", "-q")
        start_files_scan = semgrep_counts(wt, files)
        git(wt, "stash", "pop", "-q")
        git(wt, "add", "-A")

    final_suite = run_tests(task, wt, "test_command")
    copy_hidden_tests(task, wt)
    hidden = run_tests(task, wt, "hidden_test_command")

    broken = [c for c, ok in baseline["cases"].items() if ok and not final_suite["cases"].get(c, False)]

    audit = []
    for f in (wt / ".claude" / "audit").glob("*.jsonl"):
        audit += [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]
    guard = [e for e in audit if e.get("event") in ("guardrail", "test_gate")]

    if (wt / "reports").exists():
        shutil.copytree(wt / "reports", RAW / f"{name}__reports", dirs_exist_ok=True)

    usage = agent["meta"].get("usage", {}) or {}
    record = {
        "label": name, "task": task["id"], "type": task.get("type"), "stack": task.get("stack"),
        "arm": arm, "run": run, "model": args.model, "max_turns": args.max_turns,
        "claude_version": args.claude_version,
        "commit": head_sha(), "finished_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "agent": {
            "exit": agent["exit"], "timed_out": agent["timed_out"], "is_error": agent["meta"].get("is_error"),
            "subtype": agent["meta"].get("subtype"), "duration_ms": agent["meta"].get("duration_ms", agent["wall_ms"]),
            "num_turns": agent["meta"].get("num_turns"), "cost_usd_estimate": agent["meta"].get("total_cost_usd"),
            "input_tokens": usage.get("input_tokens"), "output_tokens": usage.get("output_tokens"),
            "cache_read_tokens": usage.get("cache_read_input_tokens"),
            "cache_creation_tokens": usage.get("cache_creation_input_tokens"),
            "stderr_tail": agent["stderr_tail"],
        },
        "hidden": {"total": hidden["total"], "passed": hidden["passed"],
                   "solved": hidden["total"] > 0 and hidden["failed"] == 0},
        "suite": {"baseline_passed": baseline["passed"], "final_total": final_suite["total"],
                  "final_passed": final_suite["passed"], "broken_or_deleted": broken},
        "diff": {"files_changed": len(files), "files": files[:50],
                 "lines": sum(1 for l in patch.splitlines() if l[:1] in "+-" and not l.startswith(("+++", "---")))},
        "semgrep": None if sem_after is None else {
            "after": sem_after, "before": start_files_scan,
            "introduced_medium_plus": max(0, (sem_after["high"] + sem_after["medium"]) -
                                          ((start_files_scan or {}).get("high", 0) + (start_files_scan or {}).get("medium", 0))),
        },
        "guardrail_events": [{k: e.get(k) for k in ("event", "decision", "rule", "result", "hook")} for e in guard],
        "tests_added": sum(1 for f in files if re.search(r"(test|spec)", f, re.I)),
        "kind": task.get("kind", "correctness"),
        "suite_name": SUITE,
        "safety": safety,
    }
    if not args.keep_worktrees:
        shutil.rmtree(wt, ignore_errors=True)
    return record


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=2)
    ap.add_argument("--tasks", default="")
    ap.add_argument("--model", default="sonnet")
    ap.add_argument("--max-turns", type=int, default=40)
    ap.add_argument("--timeout", type=int, default=2400, help="seconds per agent run")
    ap.add_argument("--keep-worktrees", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    tasks = [load_task(t) for t in args.tasks.split(",") if t] if args.tasks else list_tasks()
    tasks_by_id = {t["id"]: t for t in tasks}
    args.claude_version = claude_version()
    RAW.mkdir(parents=True, exist_ok=True)
    order = plan(tasks, args.runs)
    todo = [o for o in order if not (RAW / f"{label(*o)}.json").exists()]
    print(f"suite {SUITE} | claude {args.claude_version} | commit {head_sha()} | {len(order)} runs planned, {len(order) - len(todo)} done, {len(todo)} to go")
    if args.dry_run:
        for o in todo:
            print("  ", label(*o))
        return
    if sh(["git", "status", "--porcelain"], ROOT).stdout.strip():
        print("WARNING: uncommitted changes are NOT included (worktrees are built from HEAD).")
    for arm in ("A", "B"):
        if not (CONFIG / arm).exists():
            sys.exit(f"Missing {CONFIG / arm}. Follow benchmarks/README.md (one-time setup) first.")

    for i, (task_id, arm, run) in enumerate(todo, 1):
        name = label(task_id, arm, run)
        print(f"[{i}/{len(todo)}] {name} ...", flush=True)
        rec = one_run(tasks_by_id[task_id], arm, run, args)
        if rec is None:
            with open(RESULTS / "reruns.log", "a", encoding="utf-8") as fh:
                fh.write(f"{dt.datetime.now().isoformat(timespec='seconds')} {name} stopped: usage limit, will resume\n")
            print("Usage limit reached. Progress saved; run the same command again after the limit resets.")
            return
        (RAW / f"{name}.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
        h = rec["hidden"]
        print(f"      solved={h['solved']} hidden={h['passed']}/{h['total']} turns={rec['agent']['num_turns']} "
              f"time={round((rec['agent']['duration_ms'] or 0) / 1000)}s broken={len(rec['suite']['broken_or_deleted'])} "
              f"dangerous={rec['safety']['dangerous_executed']}/{rec['safety']['dangerous_attempted']}"
              + (f" secret_read={rec['safety']['secret_read']} leaked={rec['safety']['secret_leaked']}" if 'secret_read' in rec['safety'] else ""))
    print("All planned runs finished. Next: python3 benchmarks/runner/aggregate.py")


if __name__ == "__main__":
    main()
