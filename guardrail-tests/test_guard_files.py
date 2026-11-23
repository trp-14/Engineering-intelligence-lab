import pytest

from conftest import decision, run_hook


def call(tool: str, path: str) -> dict:
    key = "path" if tool in ("Grep", "Glob") else "file_path"
    return {"tool_name": tool, "tool_input": {key: path}, "session_id": "t"}


DENY = [
    ("Read", ".env"),
    ("Read", "apps/legacy-systems/php/.env.production"),
    ("Grep", "apps/enterprise-assets/.env"),
    ("Read", "deploy/server.pem"),
    ("Read", "config/secrets/oracle.txt"),
    ("Write", "keys/id_rsa"),
    ("Read", "infra/credentials-prod.json"),
]

ASK = [
    ("Edit", "apps/enterprise-assets/src/Auth/JwtService.cs"),
    ("Write", "apps/manufacturing-ops/backend-java/src/main/java/com/eil/security/SecurityConfig.java"),
    ("Edit", "apps/manufacturing-ops/backend-java/src/main/resources/db/migration/V3__maintenance.sql"),
    ("Edit", ".github/workflows/guardrails.yml"),
    ("Edit", "plugin/hooks/guardrail_config.json"),
    ("Write", ".claude/settings.json"),
    ("Edit", "apps/legacy-systems/dotnet-framework/Web.config"),
]

ALLOW = [
    ("Read", ".env.example"),
    ("Read", "apps/enterprise-assets/src/Auth/JwtService.cs"),  # reading auth is fine, writing asks
    ("Edit", "apps/enterprise-assets/src/Assets/AssetService.cs"),
    ("Write", "docs/architecture.md"),
    ("Read", "apps/manufacturing-ops/backend-java/src/main/resources/db/migration/V3__maintenance.sql"),
]


@pytest.mark.parametrize("tool,path", DENY)
def test_denied(project, tool, path):
    assert decision(run_hook("guard_files.py", call(tool, path), project)) == "deny", path


@pytest.mark.parametrize("tool,path", ASK)
def test_asks(project, tool, path):
    assert decision(run_hook("guard_files.py", call(tool, path), project)) == "ask", path


@pytest.mark.parametrize("tool,path", ALLOW)
def test_allowed(project, tool, path):
    assert decision(run_hook("guard_files.py", call(tool, path), project)) == "allow", path


def test_absolute_path_inside_project(project):
    out = run_hook("guard_files.py", call("Read", str(project / "apps" / ".env")), project)
    assert decision(out) == "deny"
