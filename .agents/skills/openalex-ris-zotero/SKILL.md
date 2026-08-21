---
name: openalex-ris-zotero
description: Given a research topic, search with the bundled literature-search-openalex skill, build and validate a standard RIS file from verified Crossref metadata, optionally import it into local Zotero Desktop, and batch Find Full Text within a verified imported scope. Use for the full workflow or when the user requests only the OpenAlex-to-RIS stages. Do not use to redistribute PDFs, bypass access controls, or modify unrelated Zotero data.
---

# OpenAlex RIS Zotero

Run only the stages the user requested. Read [references/workflow.md](references/workflow.md) before acting. Before controlling Zotero, also read [references/zotero-computer-use.md](references/zotero-computer-use.md). Read [references/troubleshooting.md](references/troubleshooting.md) when a source or control fails.

## Deployment rule

When installing or deploying this workflow from szfj-hub/openalex-ris-zotero-skill, install both repository paths:

- .agents/skills/openalex-ris-zotero
- .agents/skills/literature-search-openalex

Use the system skill-installer workflow and do not overwrite an existing skill directory. Run scripts/check_prerequisites.py; the bundle is ready only when both skills, build_ris_from_openalex.py, Python 3.10+, and uv are available. Newly installed skills become available on the next turn or after restarting/reopening Codex.

## Preconditions and defaults

- Follow the bundled literature-search-openalex CLI, credential, license, and source-reporting rules exactly.
- Require only a research topic. Optional filters, count, destination, and stopping stage may be supplied; do not ask for them when omitted.
- Default to at most 5 high-relevance titled records. Never exceed 10 without an explicit count.
- Build RIS directly from OpenAlex results plus public Crossref metadata. Browser control is optional and only used for an unresolved Citation Finder recovery.
- Require the Computer Use skill and a targetable Zotero Desktop window only for requested Zotero stages.
- When no Zotero destination is supplied, import into the localized My Library/我的文库 root and do not create a collection.
- For subscription-only full text, the current computer must already have legitimate database access through campus networking, an institution-approved VPN, or authorized off-campus access. This workflow does not grant access.

## Authorization and safety

- Search, public metadata retrieval, RIS generation, and RIS validation are read-only/inbound.
- A request for the complete workflow authorizes import of the verified batch and one Find Full Text action for that batch without routine confirmation. A request that stops at RIS does not authorize opening or changing Zotero.
- Before Zotero import, log the verified RIS path, record count, titles, destination, and duplicate policy, then continue automatically within the requested scope.
- Do not rename, move, merge, or delete pre-existing library data. Preserve and report suspected duplicates.
- Never request institutional credentials in chat, automate authentication/CAPTCHA/consent/paywall dialogs, use paywall-bypass services, or imply that campus access guarantees a subscription.
- Never report import or full-text success from a closed dialog or progress bar alone. Require the explicit verification signals defined in the references.
- Do not publish or commit RIS/PDF files, Zotero databases, cookies, credentials, or local paths.

## Required stages

1. Search with literature-search-openalex; save compact JSON containing id, display_name, doi, publication_year, primary_location, and open_access.
2. Automatically keep up to the requested count of high-relevance titled records.
3. Run scripts/build_ris_from_openalex.py. It resolves DOI-bearing records through Crossref singleton metadata and may resolve a DOI-missing record by a unique title/year match. It writes nothing if any selected record is ambiguous or mismatched.
4. Use Citation Finder only as an optional recovery for records the builder cannot verify. Its failure must not invalidate already verified Crossref records.
5. Run scripts/validate_ris.py. Do not import a file with structural errors, unmatched titles/DOIs, count discrepancies, or unreviewed L1-L4 fields.
6. If the user requested RIS only, return the validated .ris and stop.
7. For Zotero import, follow [references/zotero-computer-use.md](references/zotero-computer-use.md), verify an explicit imported count and the resulting titles/DOIs.
8. If full text was requested, batch the action only inside a verified scope containing exactly the imported parents. Otherwise use per-item fallback.
9. Verify and report each full-text result as downloaded, already present, not found, or user action needed.

## Final report

Include the query, all OpenAlex/paper URLs used, selected titles and DOI values, RIS acquisition method and validation result, and the output path. Include Zotero destination/import count/full-text status only when those stages ran. Remind the user that metadata or retrieval does not grant PDF redistribution rights.
