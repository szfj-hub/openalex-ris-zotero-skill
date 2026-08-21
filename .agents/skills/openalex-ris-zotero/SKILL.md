---
name: openalex-ris-zotero
description: Given a research topic, search scholarly works with the installed literature-search-openalex skill, obtain and validate RIS through Citation Finder, import verified records into a visible local Zotero desktop library, and try Zotero Find Full Text without routine confirmation pauses. Use when the user explicitly requests this end-to-end literature intake workflow. Do not use to redistribute article PDFs, bypass paywalls, or modify unrelated Zotero data.
---

# OpenAlex RIS Zotero

Run this as a staged, verifiable workflow. Read [references/workflow.md](references/workflow.md) before acting. Read [references/troubleshooting.md](references/troubleshooting.md) when a site or Zotero control is missing.

## Deployment rule

When installing or deploying this workflow from `szfj-hub/openalex-ris-zotero-skill`, install both repository paths, not only this folder:

- `.agents/skills/openalex-ris-zotero`
- `.agents/skills/literature-search-openalex`

Use the system `skill-installer` workflow and do not overwrite an existing skill directory. After installation, run `scripts/check_prerequisites.py`; the bundle is ready only when both skills, Python 3.10+, and `uv` are available. Newly installed skills become available on the next turn or after restarting/reopening Codex.

## Preconditions

- Require the bundled `literature-search-openalex` skill. Follow its CLI, credential, license, and source-reporting instructions exactly.
- Require Browser or Chrome control for Citation Finder and Computer Use for Zotero.
- Require Zotero Desktop to be installed, unlocked, visible, and on the active desktop.
- For subscription-only full text, require the current computer to already have legitimate database access through the campus network, an institution-approved VPN, or authorized off-campus access. OpenAlex metadata, RIS handling, and open-access retrieval do not inherently require campus access.
- Require only a research topic. Optional filters and a destination collection may be supplied, but do not ask for them when omitted.
- Default to the first 5 high-relevance records that have enough metadata for the downstream steps. Never exceed 10 without an explicit count from the user.
- Treat invocation with a topic as authorization to create one topic-named collection, import verified records, and try full-text retrieval for those records. Do not ask for routine selection or import confirmation.

## Safety boundaries

- Search and RIS download are read-only/inbound steps. Importing RIS and attaching retrieved files are the only library mutations authorized by invoking this workflow.
- Before Zotero import, log the verified record count, titles, destination collection, and duplicate policy, then continue automatically.
- Do not rename, move, merge, or delete pre-existing library data. Preserve and report suspected duplicates.
- Never dismiss authentication, CAPTCHA, consent, publisher, or paywall dialogs on the user's behalf. Hand control to the user.
- Never request institutional credentials in chat, bypass access controls, or imply that invoking this skill grants database permission. A campus connection does not guarantee that the institution subscribes to every publication.
- Never use Sci-Hub, guessed private endpoints, or other paywall-bypass mechanisms.
- Do not claim full-text success until a new PDF or full-text attachment is visibly present below the Zotero parent item.
- Do not publish or commit RIS files, PDFs, Zotero database files, cookies, tokens, or local paths.

## Required stages

1. Search with `literature-search-openalex` and build a compact candidate table containing title, DOI, year, OpenAlex URL, and open-access status.
2. Automatically select up to 5 high-relevance records with usable metadata, or the user's requested count. Preserve exact titles and DOI values; skip weak or ambiguous matches and report them at the end.
3. Open `https://citation-finder.vercel.app/`. Accept its current redirect only if the host is visibly `citation-finder.hubmed.org`.
4. Confirm that a real editable control and a real action control exist before typing. Submit one selected citation or title per line and follow only visible, semantically identified controls.
5. Match Citation Finder results back to title and DOI. Export RIS only for verified matches.
6. Validate the downloaded file with `scripts/validate_ris.py`. Structural errors or attachment/link warnings are technical blockers: do not import the affected RIS and do not wait for a routine confirmation.
7. If the user did not name a destination, create `OpenAlex - <topic> - YYYY-MM-DD` and continue automatically.
8. Log the import preview, then import the verified RIS with Zotero's `File -> Import... -> A file` path. Do not delete suspected duplicates; report them.
9. For each imported parent item without an existing PDF, invoke the visible context-menu command `Find Full Text`, `Find Available PDF`, or localized equivalent such as `查找全文` once.
10. Verify each item and report one of: `downloaded`, `already present`, `not found`, or `user action needed`.

## Citation Finder failure rule

The site is historically PubMed-oriented and may not resolve general computer-science titles. It may also render a box without hydrating a real form control. After one bounded wait and one reload, if no actionable input/button exists, stop browser automation and report a technical blocker with the exact newline-separated titles. Do not ask for routine confirmation, invent buttons, loop indefinitely, or silently replace Citation Finder with another service. Resume only if a valid `.ris` file later becomes available.

## Final report

Include:

- Search query and all OpenAlex/paper URLs used.
- Automatically selected titles and DOI values.
- Citation Finder outcome and RIS validation result.
- Zotero destination and imported record count.
- Per-item full-text status and any required user action.
- A reminder that metadata or successful retrieval does not grant redistribution rights to a paper.
