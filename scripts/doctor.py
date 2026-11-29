"""Environment doctor: checks every tool this lab needs and runs each app's test suite.

Usage (from the repository root):
    python3 scripts/doctor.py            # check tools only (fast)
    python3 scripts/doctor.py --tests    # also run all test suites (first run downloads packages)

Writes the full output of every test run to benchmarks/.work/doctor-<suite>.log.
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOGS = ROOT / "benchmarks" / ".work"
WIN = os.name == "nt"
results: list[tuple[str, bool, str]] = []


def run(cmd: str, cwd: Path = ROOT, timeout: int = 120) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, cwd=cwd, shell=True, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=timeout)
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except subprocess.TimeoutExpired:
        return -1, f"timed out after {timeout}s"


def check(name: str, ok: bool, detail: str, fix: str = "") -> None:
    results.append((name, ok, detail))
    mark = "OK  " if ok else "FAIL"
    print(f"[{mark}] {name:<22} {detail}")
    if not ok and fix:
        print(f"       fix: {fix}")


def version_of(cmd: str, pattern: str) -> str | None:
    code, out = run(cmd)
    m = re.search(pattern, out)
    return m.group(1) if code == 0 and m else None


def tools() -> None:
    print("== Tools ==")
    check("python3", sys.version_info >= (3, 9), sys.version.split()[0])
    py3 = shutil.which("python3")
    check("python3 on PATH (hooks)", bool(py3), py3 or "not found",
          "README.md > Windows note: add a python3 alias")
    git = version_of("git --version", r"(\d+\.\d+[\w.]*)")
    check("git", bool(git), git or "not found", "https://git-scm.com/downloads")
    claude = shutil.which("claude")
    check("claude (Claude Code)", bool(claude), claude or "not found", "install Claude Code, then `claude` once to log in")
    dn = version_of("dotnet --version", r"^(\d+\.\d+\.\d+)")
    check(".NET SDK >= 8", bool(dn) and int(dn.split(".")[0]) >= 8, dn or "not found",
          "winget install -e --id Microsoft.DotNet.SDK.8  (then open a new terminal)")

    java_home = os.environ.get("JAVA_HOME", "")
    java = str(Path(java_home) / "bin" / "java") if java_home else "java"
    jv = version_of(f'"{java}" -version', r'version "(\d+)')
    check("Java >= 17 (JAVA_HOME)", bool(jv) and int(jv) >= 17, f"{jv or 'not found'} via {java_home or 'PATH'}",
          "winget install -e --id EclipseAdoptium.Temurin.21.JDK, then set JAVA_HOME to that folder")

    php = version_of("php -v", r"PHP (\d+\.\d+\.\d+)")
    ok_php = bool(php) and tuple(map(int, php.split(".")[:2])) >= (8, 1)
    check("PHP >= 8.1", ok_php, php or "not found", "https://windows.php.net/download (add the folder to PATH)")
    if php:
        code, out = run('php -r "echo extension_loaded(\'pdo_sqlite\') ? 1 : 0;"')
        check("PHP pdo_sqlite", out.strip().endswith("1"), "loaded" if out.strip().endswith("1") else "missing",
              "enable extension=pdo_sqlite and extension=sqlite3 in php.ini")
    comp = version_of("composer -V", r"(\d+\.\d+\.\d+)")
    check("Composer", bool(comp), comp or "not found", "https://getcomposer.org/download/")
    sem = version_of("semgrep --version", r"(\d+\.\d+\.\d+)")
    print(f"[info] {'semgrep (optional)':<22} {sem or 'not installed (security metric will be empty)'}")
    print(f"[info] {'EIL_MVN':<22} {os.environ.get('EIL_MVN', '(default: mvnw.cmd / ./mvnw)')}")


def suite(name: str, cmd: str, cwd: Path, timeout: int, success: str) -> None:
    LOGS.mkdir(parents=True, exist_ok=True)
    print(f"... running {name} (this can take a few minutes the first time)", flush=True)
    code, out = run(cmd, cwd=cwd, timeout=timeout)
    log = LOGS / f"doctor-{name}.log"
    log.write_text(out, encoding="utf-8")
    summary = next((l.strip() for l in reversed(out.splitlines()) if re.search(success, l)), "")
    check(f"tests: {name}", code == 0, summary or f"exit {code}, see {log.relative_to(ROOT)}")
    if code != 0:
        print("       last lines:")
        for line in out.strip().splitlines()[-25:]:
            print("       | " + line)


def tests() -> None:
    print("\n== Test suites ==")
    suite("guardrails", f'"{sys.executable}" -m pytest guardrail-tests -q -p no:cacheprovider', ROOT, 300, r"passed|failed")
    suite("enterprise-assets", "dotnet test apps/enterprise-assets", ROOT, 1200, r"Passed!|Failed!")
    php_dir = ROOT / "legacy-lab" / "php-maintenance"
    if not (php_dir / "vendor").exists():
        suite("php-composer-install", "composer install --no-interaction", php_dir, 900, r"Generating|Nothing to install")
    suite("php-maintenance", "php vendor/bin/phpunit", php_dir, 300, r"OK \(|FAILURES|ERRORS")
    mvn = os.environ.get("EIL_MVN", "mvnw.cmd" if WIN else "./mvnw")
    suite("spring-petclinic",
          f'{mvn} -B test -Dspring-javaformat.skip=true -Dcheckstyle.skip=true -Djacoco.skip=true '
          f'"-Dtest=!MySqlIntegrationTests,!PostgresIntegrationTests" -Dsurefire.failIfNoSpecifiedTests=false',
          ROOT / "apps" / "external" / "spring-petclinic", 2400, r"Tests run:|BUILD SUCCESS|BUILD FAILURE")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tests", action="store_true", help="also run every test suite")
    args = ap.parse_args()
    tools()
    if args.tests:
        tests()
    failed = [n for n, ok, _ in results if not ok]
    print("\n" + ("All checks passed." if not failed else f"{len(failed)} check(s) failed: {', '.join(failed)}"))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
