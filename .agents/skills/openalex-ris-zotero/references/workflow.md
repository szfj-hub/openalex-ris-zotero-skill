# Execution workflow

Use these stages in order and stop at the user's requested endpoint. A later stage must not erase uncertainty from an earlier one.

## 1. Collect inputs

Require only a search topic. Defaults:

- Maximum selected records: 5; never exceed 10 without an explicit count.
- Destination when Zotero import is requested but unspecified: localized My Library/我的文库 root.
- Complete-skill invocation: search, RIS, import, and full-text retrieval.
- Explicit RIS-only request: search, RIS generation, validation, and file delivery only.

Do not create a collection unless the user requests one. Complete-workflow invocation authorizes only the verified import batch and one scoped full-text action; it does not authorize changing unrelated library data.

## 2. Search OpenAlex

Invoke the installed literature-search-openalex skill and use its bundled CLI. Save JSON rather than reconstructing API calls. Request only:

- id
- display_name
- doi
- publication_year
- primary_location
- open_access

Use an overview page of 5-10 results. Automatically retain up to the requested count of strongly relevant titled records. Preserve exact OpenAlex URLs and DOI URLs; skip weak matches rather than asking the user to choose.

Example shape:

    uv run scripts/openalex_cli.py filter works --search "<topic>" --select "id,display_name,doi,publication_year,primary_location,open_access" --per-page 10 > openalex-results.json

## 3. Build RIS from Crossref

Run the main skill's dependency-free builder:

    python scripts/build_ris_from_openalex.py openalex-results.json citations.ris --limit 5

Behavior:

- A DOI-bearing OpenAlex record is fetched through the public Crossref DOI singleton endpoint.
- A DOI-missing record may be resolved through a bounded Crossref bibliographic-title search. Accept only one normalized title match, preferring the same publication year.
- The OpenAlex and Crossref DOI/title must agree before a RIS record is written.
- The batch is atomic: an ambiguous or mismatched selected record prevents creation/replacement of the output file.
- The script prints a JSON report containing record count, exact titles, DOI values, OpenAlex URLs, Crossref URLs, resolution method, skips, and errors.

Crossref requires no API key for this small public-metadata path. Respect its rate limits; do not increase the hard 10-record workflow cap.

## 4. Optional Citation Finder recovery

Use Citation Finder only for records the Crossref builder cannot resolve, or when the user explicitly requests it. Open https://citation-finder.vercel.app/ with Browser/Chrome control; the public redirect to citation-finder.hubmed.org is acceptable.

The site's accessibility semantics can be incomplete. Use this bounded visible-UI attempt:

1. Wait once and inspect both screenshot and interactive state.
2. If a visible citation-entry region exists, click it using the newest screenshot, paste exact titles one per line, and immediately verify that the pasted text is visibly present or otherwise reflected in fresh page state.
3. Continue only when a visible action control exists and the result can be matched back to the OpenAlex title/DOI.
4. Download RIS only for verified matches.

If text does not appear, no action control exists, or results are ambiguous after one reload, stop this optional branch. Do not guess private endpoints, loop coordinates, or fabricate RIS. Keep already verified Crossref records and report unresolved titles separately.

## 5. Validate RIS

Run:

    python scripts/validate_ris.py "C:\path\to\citations.ris" --json

Require:

- At least one complete TY ... ER record.
- Record count equals the builder/export report.
- Every title and DOI maps to a selected OpenAlex record.
- No unreviewed L1-L4 link/attachment fields.

Exit 0 is accepted. Exit 1 is invalid. Exit 2 contains warnings and blocks import until the warning is resolved. If the user requested RIS only, return the valid file now and do not open Zotero.

## 6. Import into Zotero

Read [zotero-computer-use.md](zotero-computer-use.md). Log the validated path, count, titles, destination, duplicate policy, and planned full-text action before UI mutation.

Use Zotero's official File -> Import... -> file path. Re-list and reselect windows across transitions; never reuse stale window handles, element indexes, screenshot IDs, or coordinates. An explicit imported count or verified expected titles/DOIs in the library is required before reporting success.

## 7. Find full text

Open-access retrieval may work on any network. Subscription-only retrieval requires pre-existing institutional permission and a working campus/VPN/off-campus-access context.

Prefer one batch Find Full Text action only when the current result pane is verified to contain exactly the imported parent records. Confirm the selected count after Ctrl+A. If the scope cannot be isolated, process the expected parents one at a time.

Verify every result as:

- downloaded: a new PDF/full-text child is visible.
- already present: a PDF/full-text child existed before retrieval.
- not found: Zotero explicitly reports no file and no child appeared.
- user action needed: login, CAPTCHA, consent, VPN, institutional access, or another user-only step appears.

## 8. Report

Always include query, selected titles/DOIs, OpenAlex and paper URLs, RIS resolution method, validation status, and output path. Include Zotero destination, explicit imported count, duplicate observations, and per-item full-text status only for stages that ran.
