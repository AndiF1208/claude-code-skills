# Claude Code Skills

[![CI](https://github.com/AndiF1208/claude-code-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/AndiF1208/claude-code-skills/actions/workflows/ci.yml)

Claude Code Skills is a collection of five Claude Code Agent Skills that provide reusable workflows for App Store Connect submissions, read-only website security audits, Cloudflare configuration, context handoffs, and visual design.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

## Skills

Each skill is a folder containing a `SKILL.md` file with instructions and a description that tells Claude when to use it.

| Skill | What it does | When Claude uses it |
| --- | --- | --- |
| [asc-submit](skills/asc-submit/SKILL.md) | Submits or resubmits iOS and macOS app versions with In-App Purchases and subscriptions through the App Store Connect API. The first IAP or subscription of an app is submitted with an app version in the App Store Connect web interface. Covers metadata, review screenshots, and post-submission verification. | When submitting an app, attaching IAPs, uploading IAP review screenshots, or fixing an App Review rejection. |
| [web-security-audit](skills/web-security-audit/SKILL.md) | Runs read-only checks for origin exposure, WAF bypass, CDN proxy status, TLS certificate expiry, HSTS/CSP, exposed files such as `.git` and `.env`, SPF/DMARC/CAA, dangling CNAMEs, and version leaks. Reports drift against a baseline. | After DNS, CDN, or server changes; before go-live; or when reviewing the security posture of your own website. |
| [cloudflare](skills/cloudflare/SKILL.md) | Inspects Cloudflare security settings, DNS records and proxy status, and audit logs. Makes API changes to DNS, settings, redirects, and Origin CA. | When investigating or changing Cloudflare configuration, DNS, SSL/TLS mode, proxy status, or recent configuration changes. |
| [context-handoff](skills/context-handoff/SKILL.md) | Measures context usage and prepares a small task checkpoint so work can continue in one fresh conversation in the same project and checkout. | When a long session nears its context limit, a finished task hands over to a distinct next task, or you say “handoff now.” |
| [design-quality](skills/design-quality/SKILL.md) | Guides visual design, shared visual systems, accessibility, and verification across websites, apps, brands, artwork, games, emails, documents, exports, presentations, motion, and data visualizations. | When visual hierarchy, identity, interaction, or finish matters. Pure backend and nonvisual edits are outside its scope. |

The `asc-submit` workflow covers Guideline 2.1(b) missing IAPs, `MISSING_METADATA`, `IMAGE_INCORRECT_DIMENSIONS` on review screenshots, stuck rejected submissions, and missing subscription group versions.

## Install

These commands are for macOS and Linux. Copy complete skill folders so their instructions and supporting files stay together. `cp -R` overwrites files in an existing skill folder of the same name, so back up or rename any skill you already have with that name first.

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
cp -R skills/* "$HOME/.claude/skills/"
~~~

#### B. All skills for one project

Install the skills in `<project>/.claude/skills/`. Replace `/path/to/project` with your project's actual path:

~~~bash
mkdir -p "/path/to/project/.claude/skills"
cp -R skills/* "/path/to/project/.claude/skills/"
~~~

#### C. One skill only

For example, install only `context-handoff` for every project:

~~~bash
mkdir -p "$HOME/.claude/skills"
cp -R skills/context-handoff "$HOME/.claude/skills/"
~~~

Replace `context-handoff` with any skill name from the table. To install that skill for one project, replace `$HOME/.claude/skills` with `/path/to/project/.claude/skills` in both commands.

### 3. Check that the skills are available

Claude Code usually detects new skill folders automatically. If a skill does not appear, restart your Claude Code session.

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
| `asc-submit` | An App Store Connect API key. |
| `cloudflare` | `curl`, `jq`, and a Cloudflare API token. |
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

### What are Claude Code skills?

Claude Code skills are reusable task instructions stored in folders containing a `SKILL.md` file. Each skill's description helps Claude decide when to use those instructions.

### Where do Claude Code skills live?

Personal Claude Code skills live in `~/.claude/skills/`, and project skills live in `<project>/.claude/skills/`. Each skill occupies its own folder, such as `~/.claude/skills/context-handoff/SKILL.md`.

### What is the difference between personal and project skills?

Personal skills are available across your projects, while project skills apply to the project containing them. Project skills can be shared with collaborators by committing the project's `.claude/skills/` directory to its repository.

### Does web-security-audit change my website or configuration?

The `web-security-audit` skill is read-only: it checks your own websites and reports findings and baseline drift. It does not change DNS records, CDN/WAF settings, or server configuration.

### How is the context meter computed?

The `context-handoff` context meter sums input tokens, cache creation tokens, cache read tokens, and output tokens for the newest main-conversation request recorded in the local Claude Code transcript. It reads local transcript data and makes no model call.

### Does cloudflare store my API token?

The `cloudflare` skill's optional setup command stores your Cloudflare API token in the macOS Keychain; it never writes the token to files or the repository. Requests read the token from the Keychain or from an environment variable set by your secret manager, and pass it to `curl` on stdin.

### Can I use these skills with other agents?

The `SKILL.md` instructions can be adapted for other agents, but automatic skill selection and `/skill-name` invocation depend on the agent's support. The context meter specifically depends on Claude Code's local transcript format.

## Contributing

Open an issue or pull request with a focused change, its reason, and steps to verify it.

## License

Licensed under the [MIT License](LICENSE).
