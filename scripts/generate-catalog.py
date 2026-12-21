#!/usr/bin/env python3
"""Check every skill and regenerate the catalog from the skills/ folder.

Reads skills/*/SKILL.md (name, description, metadata.version) and writes:
  - .claude-plugin/marketplace.json: one plugin per skill (other fields kept)
  - README.md: the skills table and the Claude Desktop download list,
    only between the BEGIN/END marker comments

Usage:
  python3 scripts/generate-catalog.py           # validate, then write
  python3 scripts/generate-catalog.py --check   # validate, and fail if the files are stale

Needs PyYAML (pip install pyyaml).
"""
import json
import os
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
MARKETPLACE = ROOT / ".claude-plugin" / "marketplace.json"
README = ROOT / "README.md"
REPO = os.environ.get("GITHUB_REPOSITORY", "collinw-conviva/skills")
ALLOWED_KEYS = {"name", "description", "license", "allowed-tools", "metadata", "compatibility"}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SKIP_DIRS = {"evals", "__pycache__", "node_modules"}


def fail(msg):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(1)


def read_frontmatter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not m:
        fail(f"{path}: no frontmatter between --- lines")
    try:
        data = yaml.safe_load(m.group(1))
    except yaml.YAMLError as e:
        fail(f"{path}: frontmatter is not valid YAML (quote the description if it has a colon): {e}")
    if not isinstance(data, dict):
        fail(f"{path}: frontmatter must be key: value pairs")
    return data


def load_skills():
    skills = []
    for d in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
        skill_md = d / "SKILL.md"
        if not skill_md.exists():
            fail(f"{d.name}: no SKILL.md")
        extra = [
            p for p in d.rglob("SKILL.md")
            if p != skill_md and not (set(p.relative_to(d).parts[:-1]) & SKIP_DIRS)
        ]
        if extra:
            fail(f"{d.name}: more than one SKILL.md ({', '.join(str(p.relative_to(d)) for p in extra)})")
        fm = read_frontmatter(skill_md)
        bad = set(fm) - ALLOWED_KEYS
        if bad:
            fail(f"{d.name}: frontmatter key(s) {sorted(bad)} not allowed; put extras under metadata")
        name, desc = fm.get("name"), fm.get("description")
        if name != d.name:
            fail(f"{d.name}: name '{name}' must match the folder name")
        if not NAME_RE.match(name) or len(name) > 64:
            fail(f"{d.name}: name must be lowercase letters, numbers and hyphens, 64 characters at most")
        if not isinstance(desc, str) or not desc.strip() or len(desc) > 1024 or "<" in desc or ">" in desc:
            fail(f"{d.name}: description must be 1 to 1024 characters with no angle brackets")
        meta = fm.get("metadata") or {}
        version = str(meta.get("version", "")).strip() if isinstance(meta, dict) else ""
        if not re.match(r"^\d+\.\d+\.\d+$", version):
            fail(f"{d.name}: set metadata.version to a version like 1.0.0")
        summary = str(meta.get("summary", "")).strip() or first_sentence(desc)
        skills.append({"name": name, "description": " ".join(desc.split()), "summary": summary, "version": version})
    if not skills:
        fail("no skills found in skills/")
    return skills


def first_sentence(text):
    text = " ".join(text.split())
    m = re.match(r"(.+?\.)(\s|$)", text)
    return m.group(1) if m else text


def build_marketplace(skills):
    data = json.loads(MARKETPLACE.read_text(encoding="utf-8"))
    data["plugins"] = [
        {
            "name": s["name"],
            "description": s["summary"],
            "version": s["version"],
            "source": "./",
            "strict": False,
            "skills": [f"./skills/{s['name']}"],
        }
        for s in skills
    ]
    return json.dumps(data, indent=2) + "\n"


def zip_url(name):
    return f"https://github.com/{REPO}/releases/download/latest/{name}.zip"


def build_readme(skills):
    text = README.read_text(encoding="utf-8")
    mp_name = json.loads(MARKETPLACE.read_text(encoding="utf-8"))["name"]
    cell = lambda s: s.replace("|", "\\|")
    rows = ["| Skill | What it does | Claude Desktop | Claude Code |", "|---|---|---|---|"]
    for s in skills:
        rows.append(
            f"| [{s['name']}](skills/{s['name']}) (v{s['version']}) | {cell(s['summary'])} "
            f"| [Download ZIP]({zip_url(s['name'])}) | `/plugin install {s['name']}@{mp_name}` |"
        )
    links = [f"- [{s['name']}.zip]({zip_url(s['name'])}) (v{s['version']})" for s in skills]
    text = replace_block(text, "SKILLS TABLE", "\n".join(rows))
    text = replace_block(text, "DESKTOP LINKS", "\n".join(links))
    return text


def replace_block(text, label, body):
    begin, end = f"<!-- BEGIN {label} (generated) -->", f"<!-- END {label} -->"
    pattern = re.compile(re.escape(begin) + r".*?" + re.escape(end), re.S)
    if not pattern.search(text):
        fail(f"README.md: missing the '{begin}' ... '{end}' markers")
    return pattern.sub(lambda _: f"{begin}\n{body}\n{end}", text)


def main():
    check = "--check" in sys.argv[1:]
    skills = load_skills()
    outputs = {MARKETPLACE: build_marketplace(skills), README: build_readme(skills)}
    stale = [p for p, new in outputs.items() if p.read_text(encoding="utf-8") != new]
    print(f"{len(skills)} skill(s) valid: " + ", ".join(f"{s['name']} {s['version']}" for s in skills))
    if check:
        if stale:
            fail("out of date: " + ", ".join(str(p.relative_to(ROOT)) for p in stale)
                 + ". Run python3 scripts/generate-catalog.py")
        print("catalog is up to date")
        return
    for p in stale:
        p.write_text(outputs[p], encoding="utf-8")
        print(f"updated {p.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
