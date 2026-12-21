# Changelog

All notable changes to this skill. Versions follow [Semantic Versioning](https://semver.org/):

- **Major** (2.0.0): the skill does something different for the same ask, or drops a capability. Users should re-check their workflows.
- **Minor** (1.1.0): new capability, new reference material, or a description change that changes when the skill loads.
- **Patch** (1.0.1): wording, typo and example fixes with no change in behavior.

When you change the skill, bump `metadata.version` in `SKILL.md` and add an entry here in the same commit.

## [1.1.0] - 2026-12-21

### Changed
- Description rewritten to say when to use the skill and when not to (Pulse UI questions, metric interpretation without an API call, DPI or event pattern analysis, other vendors' APIs), so it loads less often by mistake.
- SKILL.md cut from 897 to 91 lines. It keeps the rules needed on every request; detail moved to `references/`: `account-setup.md`, `metrics-api.md`, `response-parsing.md`, `sessions-api.md`.
- Account setup no longer asks to edit the skill file to store account notes; it offers a notes block the user keeps in their own project.
- Output format made consistent: both the readable and single-line versions include `{{url}}`.

### Added
- `metadata.version` and `metadata.changelog` in the frontmatter, and this changelog.
- `evals/` test cases for the main paths: a device breakdown, a viewer-plus-tag sessions ask, and a Pulse UI question it should decline.

### Removed
- Real-looking figures in the sample response, replaced with made-up values.

## [1.0.0] - before 2026-12-21

- Original version: Metrics V3 and Sessions V3 query building, limits, metric sets, templates, response validation and parsing, in a single SKILL.md. Not versioned at the time; recorded here as the baseline.
