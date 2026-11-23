"""Static checks for the eil-workflows plugin. Exit 1 on any problem."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "plugin"
errors: list[str] = []


def load(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        errors.append(f"{path.relative_to(ROOT)}: invalid JSON ({exc})")
        return {}


def frontmatter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        errors.append(f"{path.relative_to(ROOT)}: missing frontmatter")
        return {}
    return dict(line.split(":", 1) for line in m.group(1).splitlines() if ":" in line)


for f in [ROOT / ".claude-plugin/marketplace.json", PLUGIN / ".claude-plugin/plugin.json",
          PLUGIN / "hooks/hooks.json", PLUGIN / ".mcp.json", ROOT / ".claude/settings.json"]:
    load(f)

market = load(ROOT / ".claude-plugin/marketplace.json")
for p in market.get("plugins", []):
    if not (ROOT / p["source"] / ".claude-plugin/plugin.json").exists():
        errors.append(f"marketplace plugin '{p['name']}' source not found")

cfg = load(PLUGIN / "hooks/guardrail_config.json")
for kind in ("deny", "ask"):
    for rule in cfg.get("bash", {}).get(kind, []):
        try:
            re.compile(rule["pattern"])
        except re.error as exc:
            errors.append(f"rule {rule['id']}: bad regex ({exc})")

hooks = load(PLUGIN / "hooks/hooks.json")
for event in hooks.get("hooks", {}).values():
    for group in event:
        for h in group["hooks"]:
            m = re.search(r"hooks/([\w_]+\.py)", h["command"])
            if m and not (PLUGIN / "hooks" / m.group(1)).exists():
                errors.append(f"hook script missing: {m.group(1)}")

for skill in sorted((PLUGIN / "skills").iterdir()):
    fm = frontmatter(skill / "SKILL.md")
    if fm.get("name", "").strip() != skill.name:
        errors.append(f"skill {skill.name}: frontmatter name mismatch")
    if not fm.get("description", "").strip():
        errors.append(f"skill {skill.name}: missing description")

for agent in sorted((PLUGIN / "agents").glob("*.md")):
    fm = frontmatter(agent)
    if fm.get("name", "").strip() != agent.stem:
        errors.append(f"agent {agent.stem}: frontmatter name mismatch")

if errors:
    print("\n".join(errors))
    sys.exit(1)
print(f"plugin OK: {len(list((PLUGIN / 'skills').iterdir()))} skills, "
      f"{len(list((PLUGIN / 'agents').glob('*.md')))} agents, "
      f"{sum(len(cfg['bash'][k]) for k in ('deny', 'ask'))} bash rules")
