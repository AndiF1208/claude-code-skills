# Claude Code Skills

[![CI](https://github.com/AndiF1208/claude-code-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/AndiF1208/claude-code-skills/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

This repository is a collection of five skills for Claude Code that provide reusable workflows for developers who ship apps and websites, so you don't have to explain the same steps in every session. It includes an App Store Connect skill for Claude Code for submitting app versions together with their In-App Purchases, plus skills for website security audits, Cloudflare configuration, context handoff between conversations, and visual design.

~~~bash
git clone https://github.com/AndiF1208/claude-code-skills.git && mkdir -p "$HOME/.claude/skills" && for s in claude-code-skills/skills/*; do t="$HOME/.claude/skills/${s##*/}"; if [ -e "$t" ]; then echo "Skipped, already exists: $t"; else cp -R "$s" "$t"; fi; done
~~~

This installs all five skills for every project. It skips and names any skill folder that already exists; to install for one project or only one skill, or to update, see [Install](#install).

## Skills

Each skill is a folder containing a `SKILL.md` file with instructions and a description that tells Claude when to use it.

| Skill | What it does | When Claude uses it |
| --- | --- | --- |
| [asc-submit](skills/asc-submit/SKILL.md) | Submits or resubmits iOS and macOS app versions with In-App Purchases and subscriptions through the App Store Connect API. The first In-App Purchase or subscription of each type is submitted with an app version in the App Store Connect web interface. Covers metadata, review screenshots, and post-submission verification. | When submitting an app, attaching IAPs, uploading IAP review screenshots, or fixing an App Review rejection. |
| [web-security-audit](skills/web-security-audit/SKILL.md) | Runs read-only checks for origin exposure, WAF bypass, CDN proxy status, TLS certificate expiry, HSTS/CSP, exposed files such as `.git` and `.env`, SPF/DMARC/CAA, dangling CNAMEs, and version leaks. Reports drift against a baseline. | After DNS, CDN, or server changes; before go-live; or when reviewing the security posture of your own website. |
| [cloudflare](skills/cloudflare/SKILL.md) | Inspects Cloudflare security settings, DNS records and proxy status, and audit logs. Makes API changes to DNS, settings, redirects, and Origin CA. | When investigating or changing Cloudflare configuration, DNS, SSL/TLS mode, proxy status, or recent configuration changes. |
| [context-handoff](skills/context-handoff/SKILL.md) | Measures context usage and prepares a small task checkpoint so work can continue in one fresh conversation in the same project and checkout. | When a long session nears its context limit, a finished task hands over to a distinct next task, or you say “handoff now.” |
| [design-quality](skills/design-quality/SKILL.md) | Guides visual design, shared visual systems, accessibility, and verification across websites, apps, brands, artwork, games, emails, documents, exports, presentations, motion, and data visualizations. | When visual hierarchy, identity, interaction, or finish matters. Pure backend and nonvisual edits are outside its scope. |

The `asc-submit` workflow covers Guideline 2.1(b) missing IAPs, `MISSING_METADATA`, `IMAGE_INCORRECT_DIMENSIONS` on review screenshots, stuck rejected submissions, and missing subscription group versions.

## Install

These commands are for macOS and Linux. Copy complete skill folders so their instructions and supporting files stay together. An existing skill folder of the same name is left untouched and named in the output. To replace its files, see [Update installed skills](#4-update-installed-skills).

### 1. Clone the repository

~~~bash
git clone https://github.com/AndiF1208/claude-code-skills.git
cd claude-code-skills
~~~

### 2. Choose an installation scope

Run one of the following options from the cloned repository directory.

#### A. All skills for every project

Install the skills in your personal Claude Code skills directory:

~~~bash
mkdir -p "$HOME/.claude/skills"
for s in skills/*; do
  t="$HOME/.claude/skills/${s##*/}"
  if [ -e "$t" ]; then echo "Skipped, already exists: $t"; else cp -R "$s" "$t"; fi
done
~~~

#### B. All skills for one project

Install the skills in `<project>/.claude/skills/`. Replace `/path/to/project` with your project's actual path:

~~~bash
mkdir -p "/path/to/project/.claude/skills"
for s in skills/*; do
  t="/path/to/project/.claude/skills/${s##*/}"
  if [ -e "$t" ]; then echo "Skipped, already exists: $t"; else cp -R "$s" "$t"; fi
done
~~~

#### C. One skill only

For example, install only `context-handoff` for every project:

~~~bash
mkdir -p "$HOME/.claude/skills"
for s in skills/context-handoff; do
  t="$HOME/.claude/skills/${s##*/}"
  if [ -e "$t" ]; then echo "Skipped, already exists: $t"; else cp -R "$s" "$t"; fi
done
~~~

Replace `context-handoff` with any skill name from the table. To install that skill for one project, replace `$HOME/.claude/skills` with `/path/to/project/.claude/skills` in both places.

### 3. Check that the skills are available

Claude Code usually detects new skill folders automatically. If a skill does not appear, run `/reload-skills`.

### 4. Update installed skills

This step overwrites installed skill files, including your edits, so back up edited files first. From the cloned repository directory:

~~~bash
git pull
cp -R skills/* "$HOME/.claude/skills/"
~~~

For one skill, replace `skills/*` with its folder, for example `skills/context-handoff`. For one project, use `/path/to/project/.claude/skills/` as the target.

## Usage

Describe your task in plain language. Claude Code uses each skill's description to decide when to use it. You can also invoke a skill directly with `/skill-name`.

| Skill | Example prompt |
| --- | --- |
| `asc-submit` | Submit version 1.2.0 of my iOS app for review with all its In-App Purchases and subscriptions. |
| `web-security-audit` | Run a read-only security audit of my website at https://example.com and report any drift from its baseline. |
| `cloudflare` | Check my Cloudflare zone's SSL/TLS settings and DNS proxy status, and show who changed its configuration recently. |
| `context-handoff` | Measure context usage and prepare a checkpoint so I can continue this task in a fresh conversation in the same project and checkout. |
| `design-quality` | Improve this signup page's visual hierarchy, spacing, and accessibility, then verify the rendered result. |

## Requirements

These skills are written for Claude Code. The installation commands above also require Git.

| Skill | Additional requirements |
| --- | --- |
| `asc-submit` | An App Store Connect API key, and macOS with Xcode to upload a binary. |
| `cloudflare` | `curl`, `jq`, `dig`, and a Cloudflare API token. |
| `web-security-audit` | `dig`, `curl`, `openssl`, `jq`, and Python 3. |
| `context-handoff` | Python 3.8 or later. Uses only the Python standard library. |
| `design-quality` | None. |

## Tests

Run the tests from the cloned repository's root directory:

~~~bash
python3 -m unittest discover -s tests -v
~~~

The tests cover `context_usage.py`, the context usage measurement script used by `context-handoff`.

## FAQ

### How do I install a single skill instead of the whole repository?

Clone the repository, then copy only that skill's folder, as shown in option C under [Install](#install).

### Should I install skills for all projects or for one project?

Use `~/.claude/skills/` for skills you want in all your projects, and `<project>/.claude/skills/` for skills that belong to one project or that you want to share by committing them. If both contain a skill with the same name, Claude Code uses the personal one.

### Why does Claude Code not recognize my skill?

Check that the file is at `~/.claude/skills/<skill-name>/SKILL.md` or `<project>/.claude/skills/<skill-name>/SKILL.md`, without an extra folder level. Then run `/reload-skills` and ask Claude "What skills are available?"

### How do I start a skill: automatically or with `/skill-name`?

Both work for all five skills. If Claude does not pick a skill on its own, type its name, for example `/asc-submit`, or word your request closer to the skill's description.

### Why does Claude Code keep asking for approval when a skill runs?

These skills do not pre-approve any tools, so your normal Claude Code permission settings apply to every command. In addition, `cloudflare` tells Claude to ask you before each write, and `asc-submit` before it submits or cancels a review submission. `web-security-audit` is read-only and tells Claude never to change DNS, CDN, or server configuration.

### Is it safe to install skills from GitHub, and how do I check them first?

A skill can tell Claude to run commands, so no skill is safe just because it is public, including these. Before installing, read each `SKILL.md`, the [web motion guide](skills/design-quality/references/web-motion.md), and the one script, [context_usage.py](skills/context-handoff/context_usage.py).

### What does a skill need to run?

It depends on the skill: `design-quality` needs nothing extra, while `asc-submit` and `cloudflare` need API credentials. See [Requirements](#requirements) for the tools and keys of each skill.

### Does cloudflare store my API token?

The `cloudflare` skill's optional setup command stores your Cloudflare API token in the macOS Keychain; it never writes the token to files or the repository. Requests read the token from the Keychain or from an environment variable set by your secret manager, and pass it to `curl` on stdin.

### Can I use these skills with other agents?

The `SKILL.md` instructions can be adapted for other agents, but automatic skill selection and `/skill-name` invocation depend on the agent's support. The context meter in `context-handoff` works only with Claude Code because it reads the token counts of the newest request from the local Claude Code transcript.

## Contributing

Open an issue or pull request with a focused change, its reason, and steps to verify it.

## License

Licensed under the [MIT License](LICENSE).

This is an independent project, not affiliated with or endorsed by Anthropic, Apple or Cloudflare; their names are trademarks of their owners.
