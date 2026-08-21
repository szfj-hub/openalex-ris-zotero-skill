# Execution workflow

Use these stages in order. A later stage must not erase uncertainty from an earlier one.

## 1. Collect inputs

Require only:

- Search query.

Use these defaults without asking follow-up questions:

- Maximum result count: 5, with a hard default cap of 10.
- Optional year, author, topic, or open-access filter.
- Destination collection: `OpenAlex - <topic> - YYYY-MM-DD`.
- Run mode: complete search, RIS, import, and full-text retrieval automatically.

Invoking this skill with a topic authorizes creation of that one destination collection, import of verified topic results, and one full-text attempt per imported item. It does not authorize renaming, merging, moving, or deleting unrelated library data.

## 2. Search OpenAlex

Invoke the installed `literature-search-openalex` skill. Use its bundled CLI rather than recreating its API calls. Keep the selected fields small:

- `id`
- `display_name`
- `doi`
- `publication_year`
- `primary_location`
- `open_access`

Build a numbered table for the final report. Preserve the canonical OpenAlex URL and DOI URL. If no DOI exists, mark it clearly because Citation Finder and Zotero retrieval will be less reliable.

Automatically keep up to 5 results, or the user's explicit count, that are strongly relevant to the topic and have enough metadata for matching. Prefer DOI-bearing records when relevance is comparable. Skip weak or ambiguous matches instead of asking the user to choose.

## 3. Use Citation Finder

Open `https://citation-finder.vercel.app/` with Browser or Chrome control. A redirect to `https://citation-finder.hubmed.org/` is expected as of 2026-08-21; any other host requires user review.

Before entering data:

1. Wait a few seconds for hydration.
2. Inspect the live page for an editable `textarea` or input and at least one visible submit/advance action.
3. If controls exist, paste one complete title or citation per line.
4. Use only the labels actually visible on the page. Do not guess a button name or click an unverified coordinate.
5. Compare returned title and DOI with the OpenAlex record.
6. Select the page's RIS export only for verified matches.

After download, locate the new `.ris` file by its exact path. Do not scan unrelated personal folders or upload the file elsewhere.

If the interface never becomes actionable after one bounded wait and one reload, stop browser automation and report this recovery payload without asking a routine confirmation:

```text
Citation Finder 当前没有加载出可操作的输入框。请在浏览器中打开
https://citation-finder.vercel.app/
如需人工恢复，可把下面题目逐行粘贴进去，核对匹配结果后导出 RIS：

<one exact title per line>
```

Do not substitute a different citation service without explicit user approval. Citation Finder is historically backed by PubMed searches, so general AI or computer-science titles may legitimately return no match.

## 4. Validate RIS

Run:

```powershell
python .agents/skills/openalex-ris-zotero/scripts/validate_ris.py "C:\path\to\download.ris" --json
```

Accept only when:

- At least one complete `TY` ... `ER` record exists.
- Record count matches the automatically selected set or any discrepancy is explained.
- Each title and DOI matches an automatically selected OpenAlex record.
- The validator reports no unreviewed `L1`-`L4` link/attachment fields.

Exit code `0` means structurally valid with no warnings. Exit code `1` means invalid. Exit code `2` means valid but warning-bearing. Codes 1 and 2 block import for that RIS file; report the reason and do not wait for routine confirmation.

## 5. Import into Zotero

Immediately before import, log:

- Exact RIS path.
- Record count and titles.
- Destination library/collection.
- Duplicate policy: preserve and report; never auto-delete or merge.
- Planned full-text action.

Continue automatically. The topic-based invocation is the authorization for these scoped mutations.

With Computer Use:

1. Bring exactly one Zotero Desktop window to the foreground.
2. Use the user-named collection or create `OpenAlex - <topic> - YYYY-MM-DD`, then select it in the left pane.
3. Use `File -> Import...`, select `A file`, choose the verified `.ris`, and complete the import dialog.
4. Verify imported items by title and DOI. If Zotero creates a separate import collection, keep it and report the resulting location rather than performing unrequested cleanup.
5. Preserve and report duplicate warnings; do not delete or merge pre-existing items.

## 6. Find full text

Access prerequisite: open-access retrieval may work on any network. Subscription-only retrieval requires the current computer to already be on the campus network or connected through an institution-approved VPN/authorized off-campus access method, and the institution must subscribe to the requested content. Do not ask for credentials or attempt to create or bypass access.

For each verified parent item:

1. Expand the item. If a PDF/full-text child already exists, record `already present` and skip.
2. Confirm the parent item has a DOI or URL.
3. Right-click the parent item and invoke the visible localized command: `Find Full Text`, older `Find Available PDF`, or `查找全文`.
4. Invoke it once, then wait for Zotero's visible status to settle.
5. Expand the parent item again. A visible new PDF/full-text child is required for `downloaded`.

If a publisher login, CAPTCHA, consent, VPN, or institutional-access step appears, return control to the user and record `user action needed`. State whether campus/VPN access appears to be missing or the publication may be outside the institution's subscription. If Zotero reports no file, record `not found`.

## 7. Report

Return a compact table:

| Title | DOI | RIS | Zotero import | Full text |
|---|---|---|---|---|
| Exact title | DOI or none | matched/failed | imported/not imported | downloaded/already present/not found/user action needed |

List all paper and OpenAlex URLs used. State the Citation Finder redirect or failure if it affected the run.
