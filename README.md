# Skills

<!-- TODO (Collin): one or two lines about who you are and why these skills exist. -->

A small, public collection of [Agent Skills](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) for Claude. Each skill is a folder with a `SKILL.md` file (and sometimes scripts or reference files) that teaches Claude how to do one job well.

Everything here has been through a review before it was published. See [PROMOTING.md](PROMOTING.md) for how a skill gets in.

## What's here

| Skill | What it does | Status |
|---|---|---|
| [conviva-api-query-builder](skills/conviva-api-query-builder) | Builds ready-to-run Conviva Insights API v3 requests (Metrics and Sessions) and checks the response matches the request | stable, v1.1.0 |

<!-- Add one row per skill when you promote it. Status: stable, beta or experimental. -->

## Install a skill

### Claude Code

Easiest: add this repo as a plugin marketplace, then install.

```
/plugin marketplace add collinw-conviva/skills
/plugin install skills@collinw-conviva-skills
```

Or copy one skill by hand (available in every project):

```bash
git clone https://github.com/collinw-conviva/skills.git
cp -R skills/skills/SKILL-NAME ~/.claude/skills/
```

For one project only, copy the folder into that project's `.claude/skills/` folder instead. Restart Claude Code after copying, then ask "what skills do you have?" to confirm it loaded.

### Claude apps (claude.ai, desktop, mobile)

1. Download the skill's folder and zip it, so the ZIP holds `SKILL-NAME/SKILL.md`.
2. Upload it as Anthropic describes in [Using skills in Claude](https://support.claude.com/en/articles/12512180-using-skills-in-claude).
3. Turn the skill on. Claude uses it when your request matches its description.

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
  marketplace.json    lets Claude Code install these skills as a plugin
scripts/
  scrub-check.sh      pre-publish scan for things that shouldn't be public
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
