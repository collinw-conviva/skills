# Skills

<!-- TODO (Collin): one or two lines about who you are and why these skills exist. -->

A small, public collection of [Agent Skills](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) for Claude. Each skill is a folder with a `SKILL.md` file (and sometimes scripts or reference files) that teaches Claude how to do one job well.

Everything here has been through a review before it was published. See [PROMOTING.md](PROMOTING.md) for how a skill gets in.

## What's here

Every skill installs on its own. Pick the one you want; you don't need the rest of the repo.

| Skill | What it does | Claude Desktop | Claude Code |
|---|---|---|---|
| [conviva-api-query-builder](skills/conviva-api-query-builder) (v1.1.0) | Builds ready-to-run Conviva Insights API v3 requests (Metrics and Sessions) and checks the response matches the request | [Download ZIP](https://github.com/collinw-conviva/skills/releases/download/latest/conviva-api-query-builder.zip) | `/plugin install conviva-api-query-builder@collinw-conviva-skills` |

<!-- Add one row per skill when you promote it. The ZIP link is
     https://github.com/collinw-conviva/skills/releases/download/latest/SKILL-NAME.zip
     and is rebuilt automatically on every push to main. -->

## Install a skill

### Claude Code (plugin marketplace)

This repo is a Claude Code plugin marketplace, and every skill is its own plugin, so you install only what you want.

Add the marketplace once:

```
/plugin marketplace add collinw-conviva/skills
```

Then install a skill:

```
/plugin install conviva-api-query-builder@collinw-conviva-skills
```

Or run `/plugin`, choose **Browse and install plugins**, pick **collinw-conviva-skills**, and choose the skills you want. To get new versions later, run `/plugin marketplace update collinw-conviva-skills`.

### Claude Desktop (and claude.ai)

Download just the skill you want. Each link is one skill, rebuilt automatically whenever it changes:

- [conviva-api-query-builder.zip](https://github.com/collinw-conviva/skills/releases/download/latest/conviva-api-query-builder.zip)

<!-- Add one line per skill: https://github.com/collinw-conviva/skills/releases/download/latest/SKILL-NAME.zip -->

1. Download the ZIP. Don't unzip it.
2. Upload it as Anthropic describes in [Using skills in Claude](https://support.claude.com/en/articles/12512180-using-skills-in-claude).
3. Turn the skill on. Claude uses it when your request matches its description.

To update, download the ZIP again and upload it over the old one. Each skill's `CHANGELOG.md` says what changed.

### By hand

Download a skill's ZIP and unzip it into `~/.claude/skills/` (every project) or a project's `.claude/skills/` folder, then restart Claude Code.

### Claude API

Upload the skill folder through the Skills API. See the [Skills API quickstart](https://docs.claude.com/en/api/skills-guide#creating-a-skill).

## How the repo is organized

```
skills/
  SKILL-NAME/
    SKILL.md          required: frontmatter (name, description) + instructions
    LICENSE.txt       optional: if this skill's license differs from the repo's
    references/       optional: longer docs Claude reads only when needed
    scripts/          optional: code the skill runs
    assets/           optional: templates, images, fonts the output uses
template/
  SKILL.md            starting point for a new skill
.claude-plugin/
  marketplace.json    one Claude Code plugin per skill
scripts/
  scrub-check.sh      pre-publish scan for things that shouldn't be public
  build-skill-zips.sh builds one upload-ready ZIP per skill (evals left out)
.github/workflows/
  release-skills.yml  rebuilds the ZIPs on every push to main
PROMOTING.md          checklist for moving a skill in
```

This follows the layout of [Anthropic's skills repo](https://github.com/anthropics/skills) and the [Agent Skills spec](https://agentskills.io/specification).

Rules for every skill folder:

- Exactly one `SKILL.md`, at the top of the folder. Claude apps and the API reject a skill with more than one.
- Frontmatter uses only these keys: `name`, `description`, `license`, `allowed-tools`, `metadata`, `compatibility`. Put anything else, like a version, under `metadata`.
- `name` matches the folder name: lowercase letters, numbers and hyphens, 64 characters at most.
- `description` (1,024 characters at most) says what the skill does **and when to use it**. Claude decides whether to load a skill from that line alone. Wrap it in double quotes if it contains a colon, or the YAML won't parse.
- No credentials, customer data, internal links or people's names. A skill that needs account-specific values asks the user for them at run time.

## Using these skills

These skills are shared as-is, with no warranty. Read a skill's `SKILL.md` and any scripts before you install it, as you would any code from the internet.

## License

<!-- TODO (Collin): pick a license and add a LICENSE file at the repo root.
     Common choices for skills:
     - MIT: anyone can use, change and reuse, keep the notice. Simplest.
     - Apache-2.0: like MIT, plus an explicit patent grant.
     - CC BY 4.0: common for docs and prompts; requires credit.
     Anthropic's public skills repo uses Apache-2.0, with a LICENSE.txt in each skill
     and a `license:` line in its frontmatter. -->

License: _to be chosen_.
