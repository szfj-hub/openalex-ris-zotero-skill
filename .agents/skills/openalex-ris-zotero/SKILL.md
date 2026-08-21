---
name: openalex-ris-zotero
description: Search scholarly works with the installed literature-search-openalex skill, obtain RIS through Citation Finder, validate the RIS, import approved records into a visible local Zotero desktop library, and try Zotero Find Full Text. Use when the user explicitly wants an OpenAlex-to-Citation-Finder-to-Zotero workflow or wants to test browser and Windows GUI automation for literature intake. Do not use to redistribute article PDFs, bypass paywalls, or modify a Zotero library without approval.
---

# OpenAlex RIS Zotero

Run this as a staged, verifiable workflow. Read [references/workflow.md](references/workflow.md) before acting. Read [references/troubleshooting.md](references/troubleshooting.md) when a site or Zotero control is missing.

## Preconditions

- Require the `literature-search-openalex` skill. Follow its CLI, credential, license, and source-reporting instructions exactly.
- Require Browser or Chrome control for Citation Finder and Computer Use for Zotero.
- Require Zotero Desktop to be installed, unlocked, visible, and on the active desktop.
- Ask for a search query. Default to 5 candidates and never exceed 10 without a reason.
- Treat the destination collection as optional. Never create, rename, move, merge, or delete library data without explicit user approval.

## Safety boundaries

- Search and RIS download are read-only/inbound steps. Importing RIS and attaching a retrieved file modify the user's Zotero library.
- Immediately before Zotero import, show the verified record count, titles, destination collection, and duplicate policy. Obtain explicit approval unless the user's current request already names those exact actions and targets.
- Never dismiss authentication, CAPTCHA, consent, publisher, or paywall dialogs on the user's behalf. Hand control to the user.
- Never use Sci-Hub, guessed private endpoints, or other paywall-bypass mechanisms.
- Do not claim full-text success until a new PDF or full-text attachment is visibly present below the Zotero parent item.
- Do not publish or commit RIS files, PDFs, Zotero database files, cookies, tokens, or local paths.

## Required stages

1. Search with `literature-search-openalex` and return a compact candidate table containing title, DOI, year, OpenAlex URL, and open-access status.
2. If selection is ambiguous, pause for the user to choose. Preserve exact titles and DOI values.
3. Open `https://citation-finder.vercel.app/`. Accept its current redirect only if the host is visibly `citation-finder.hubmed.org`.
4. Confirm that a real editable control and a real action control exist before typing. Submit one selected citation or title per line and follow only visible, semantically identified controls.
5. Match Citation Finder results back to title and DOI. Export RIS only for verified matches.
6. Validate the downloaded file with `scripts/validate_ris.py`. Stop on structural errors or attachment/link warnings until the user reviews them.
7. Show the import preview and obtain the required Zotero mutation approval.
8. Import the RIS with Zotero's `File -> Import... -> A file` path. Do not delete suspected duplicates; report them.
9. For each imported parent item without an existing PDF, invoke the visible context-menu command `Find Full Text`, `Find Available PDF`, or localized equivalent such as `查找全文` once.
10. Verify each item and report one of: `downloaded`, `already present`, `not found`, or `user action needed`.

## Citation Finder failure rule

The site is historically PubMed-oriented and may not resolve engineering titles. It may also render a box without hydrating a real form control. After one bounded wait and one reload, if no actionable input/button exists, stop browser automation. Give the user the exact newline-separated titles to paste manually, ask them to export RIS, and resume only after the `.ris` file is available. Do not invent buttons, loop indefinitely, or silently replace Citation Finder with another service.

## Final report

Include:

- Search query and all OpenAlex/paper URLs used.
- Selected title and DOI.
- Citation Finder outcome and RIS validation result.
- Zotero destination and imported record count.
- Per-item full-text status and any required user action.
- A reminder that metadata or successful retrieval does not grant redistribution rights to a paper.
