# Promoting a skill to this repo

This repo is public. Anyone with the link can read every line, every file and every past commit. Promoting a skill means **copying** a cleaned version in. Never fork, mirror or push from the private skills repo, and never copy a skill folder in without going through this list.

Work on a branch, run the checks, then merge.

**Short version:** drop the clean skill folder into `skills/`, run `./scripts/scrub-check.sh skills/SKILL-NAME` and `python3 scripts/generate-catalog.py`, then merge. The marketplace entry, README row and download ZIP follow on their own. Once something is pushed to a public repo, assume it has been copied, even if you delete it later.

## 1. Decide it belongs here

- [ ] The skill solves a problem someone outside your company could have.
- [ ] It's yours to share: you wrote it, or its source license allows sharing and you credit the source.
- [ ] If you built it as part of your job, you have your employer's OK to publish it (see "Work skills" below).

## 2. Make a clean copy

- [ ] Copy the skill folder from the private repo into `skills/SKILL-NAME/` on a new branch. Copy files, not git history.
- [ ] Delete anything the public version doesn't need: eval runs, test data, logs, caches (`__pycache__`, `.DS_Store`), drafts.
- [ ] Replace account-specific setup with a step that asks the user for their own values (see `template/SKILL.md`).
- [ ] Set `metadata.version` in the frontmatter (start at 1.0.0) and quote the description if it has a colon.
- [ ] Make sure the folder holds exactly one `SKILL.md`.

## 3. Scrub for anything that isn't public

Read every file, including scripts, examples and reference docs. Check each item:

- [ ] **Customer names and data.** No customer or prospect names, logos, account names or ids (for example `c3.<customer>` style account names), and no real numbers from customer data. Sample responses use made-up values that are clearly fake (round numbers, `example-account`).
- [ ] **Internal product details.** No unannounced product names, features, roadmap, pricing, internal metrics definitions or benchmarks that aren't already in public docs. If it's only in internal docs, leave it out or describe it generically.
- [ ] **Internal links.** No links to internal wikis, Confluence, Jira, Slack, Google Drive, Notion, dashboards, internal hosts or IP addresses. Links to public docs are fine; open each one in a private browser window to confirm it loads without a login.
- [ ] **Identifiers.** No account ids, org ids, client ids, tenant ids, trace ids, session ids, viewer ids, project ids or real IP addresses.
- [ ] **People.** No names, emails, Slack handles or quotes of colleagues, customers or partners, unless the person is a public figure quoted from a public source and the skill needs it.
- [ ] **Credentials.** No API keys, tokens, client secrets, passwords, cookies or `.env` files. Run the scrub script even if you're sure.
- [ ] **Your own machine.** No home-folder paths (`/Users/you/...`), hostnames or local tool configs.
- [ ] **Frontmatter and description.** The `description` doesn't name a customer or internal project.

Then run the automated check:

```bash
./scripts/scrub-check.sh skills/SKILL-NAME
```

It catches common patterns only. A clean result doesn't replace reading the files.

## 4. Check it

- [ ] Run the catalog check. It validates every skill's frontmatter (allowed keys, `name` matches the folder, description length, `metadata.version` set, one `SKILL.md`) and updates the README and marketplace entries:

```bash
pip install pyyaml   # once
python3 scripts/generate-catalog.py
```

- [ ] Run `./scripts/build-skill-zips.sh /tmp/zips` and list the ZIP (`unzip -l /tmp/zips/SKILL-NAME.zip`): it should hold only the skill folder, with no evals, hidden files or caches.
- [ ] Install it fresh from the ZIP in a Claude app, and try it on a made-up example with no access to your internal tools. It should either work or clearly ask for what it needs.
- [ ] Add a short "Requirements" section to SKILL.md if it needs a product account, API access or a specific tool.
- [ ] Add `CHANGELOG.md` in the skill folder, starting at its current version.

## 5. Merge and publish

- [ ] Review the full diff on the branch one last time (`git diff main`), looking only for things that shouldn't be public.
- [ ] Merge. You don't need to touch the README table, the download list or `marketplace.json`: on every push to main, the "Publish skills" workflow regenerates them from the skills folder, then builds the skill's ZIP.
- [ ] Check the Actions tab: the run should pass, and the skill's ZIP link (`https://github.com/collinw-conviva/skills/releases/download/latest/SKILL-NAME.zip`) should download without signing in.
- [ ] If the skill has its own license, add `LICENSE.txt` in its folder and a `license:` line in its frontmatter.

## Updating a skill

Change the skill, bump `metadata.version` in its SKILL.md (patch for wording, minor for new capability or a description change, major for different behavior), add a `CHANGELOG.md` entry, run the scrub and catalog check, and merge. The workflow updates the version in the README and marketplace and rebuilds the ZIP at the same link.

## If something slips through

Deleting the file in a new commit doesn't remove it from history. Rotate any leaked credential first, then rewrite history (for example with `git filter-repo`) and force-push, and ask GitHub support to clear cached views if needed. Tell whoever owns the leaked information.

## Work skills

A skill you built for your job may belong to your employer even if you wrote every line, and it may describe products in ways that need approval. Before promoting one:

- [ ] Check your employer's policy on publishing work code and docs (often in the employee handbook or open-source policy).
- [ ] Get written OK from whoever owns that decision (manager, legal, or the open-source or marketing team) and note who approved it and when in your own records.
- [ ] Make sure every product claim in the skill matches what's in the company's public docs.
