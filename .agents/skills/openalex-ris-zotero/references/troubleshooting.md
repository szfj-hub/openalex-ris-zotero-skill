# Troubleshooting

## Crossref builder fails

Read the builder's JSON error. It deliberately leaves the destination untouched when the selected batch contains an HTTP failure, DOI mismatch, title mismatch, or ambiguous title-only result.

- HTTP 404: verify the OpenAlex DOI. The DOI may use another registration agency; use the optional Citation Finder branch or skip and report it.
- HTTP 429/5xx: keep the batch small and use the builder's bounded retries. Do not add or expose an API key.
- Title mismatch: do not weaken matching merely to force output. Replace the candidate with another high-relevance result or report it unresolved.
- Ambiguous title search: require DOI or more bibliographic evidence; do not select the first result blindly.

## Citation Finder shows a visual box but typing does nothing

Accessibility semantics may be incomplete, so a visible entry region may be tried once with the newest screenshot. Click, paste exact titles, and immediately verify that the text appears. If it does not, reload once and repeat at most once. Then stop this optional branch.

Crossref-verified records remain usable; Citation Finder failure is no longer a blocker for them. Do not probe private JavaScript endpoints, guess buttons, or keep typing into an unchanged page.

## Citation Finder returns no match

Compare the exact title and DOI with OpenAlex. The service is historically PubMed-oriented, so general AI/computer-science titles may be outside its coverage. Report the unresolved title and keep only records verified through another permitted route.

## RIS is missing, empty, or warning-bearing

Require a non-empty .ris file and run validate_ris.py. Do not import HTML renamed as RIS. L1-L4 fields can contain links or attachment paths; do not automatically open, import, or strip them. Sanitization requires a separate cleaned copy and explicit user approval.

## Zotero target or element becomes stale

Stop input immediately. Re-list apps/windows, select exactly one returned Zotero window by app identity and exact title, then reacquire state. Do not reuse prior handles, element indexes, screenshot IDs, coordinates, or focus observations.

If a click appears ineffective, first check for a newly opened Import window, file picker, owned modal, or higher screenshot layer. Do not repeat the click while the outcome is unknown.

## Zotero text goes to the wrong surface

Reobserve and verify the focused edit control before typing. If a requested collection name is not visibly present after typing, cancel rather than creating a wrong or empty collection. Import to My Library only when that destination is within the user's request.

## Import dialog closes without a result

Dialog closure is not success. Require an explicit imported-count message or verify the expected count plus titles/DOIs in the destination. If neither signal exists, report import status as unknown and stop before full-text retrieval.

## Batch selection could include unrelated library items

Do not use Ctrl+A. Batch mode is allowed only when the current pane is verified to contain exactly the just-imported parents and Zotero reports the expected selected count. Otherwise isolate the imported set safely or use per-item processing.

## Find Full Text is absent or retrieves nothing

Confirm that the selected rows are regular parent items with DOI/URL values. Existing child PDFs may replace the command with Open PDF and should be recorded as already present.

Open-access copies may work on any network. Subscription-only PDFs require the current computer to have legitimate database access through campus networking, an institution-approved VPN, or authorized off-campus access, and the institution must subscribe to the title. Report user action needed for access/login steps; otherwise report not found. Never bypass a paywall or request credentials in chat.

## OpenAlex returns 401 or 429

Stop and follow the literature-search-openalex credential protocol. Do not print, read, commit, or overwrite secret files. Reduce result size and retry only as that skill permits.
