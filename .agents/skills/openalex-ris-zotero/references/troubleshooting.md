# Troubleshooting

## Citation Finder shows a blank-looking box but typing does nothing

Inspect the DOM or accessibility tree. If the box is only a styled `div` and there are zero editable controls, the application has not hydrated. Wait once, reload once, then use the manual handoff in `workflow.md`. Coordinate clicking cannot type into a nonexistent control.

Do not probe private JavaScript endpoints, guess undocumented APIs, or keep retrying indefinitely.

## Citation Finder returns no match

Check the exact title and DOI against OpenAlex. Try the complete citation only if the public UI supports it. The service is historically PubMed-oriented, so a general AI or computer-science paper may be outside its coverage. Report the limitation; do not fabricate an RIS record or silently switch services.

## The RIS file is missing or empty

Check the browser's current download list and the exact download directory without scanning unrelated folders. Require a non-empty `.ris` file. Run `validate_ris.py`; do not import HTML renamed as RIS.

## RIS validation reports L1-L4 fields

These fields can carry links or attachment paths. Show the values to the user. Do not automatically import them, open them, or strip them in place. If the user approves sanitization, create a separate cleaned copy and preserve the original.

## Zotero capture is blank on Windows

Ask the user to restore Zotero, keep it on the active desktop, and leave it unobscured. A minimized app can produce a blank capture even though Zotero is running. Do not click guessed coordinates on a blank frame.

## Find Full Text is absent

Confirm that the selected row is a regular parent item, has a DOI or URL, and has no existing child PDF. Items with a PDF may show `Open PDF` instead. Feed items or unsupported item types can omit the command.

## Zotero cannot retrieve the PDF

First distinguish access from availability. Open-access copies may work on any network. Subscription-only PDFs require the current computer to have database permission through the campus network, an institution-approved VPN, or authorized off-campus access, and the institution must actually subscribe to that title. A browser-only web proxy may not help the Zotero desktop retrieval command.

If access is missing or an institutional login is required, report `user action needed` and return control to the user. If access is active but Zotero still finds no file, report `not found`. Never bypass a paywall or ask the user for credentials in chat.

## OpenAlex returns 401 or 429

Stop and follow the `literature-search-openalex` skill's credential path. Do not print, read, commit, or overwrite existing secret files. Reduce result size and retry only as permitted by that skill.
