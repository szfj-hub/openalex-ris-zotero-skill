# Execution workflow

Use these stages in order. A later stage must not erase uncertainty from an earlier one.

## 1. Collect inputs

Record:

- Search query.
- Maximum candidate count: default 5, hard default cap 10.
- Optional year, author, topic, or open-access filter.
- Selected Zotero collection, if any.
- Whether the user authorizes import and full-text retrieval now or wants a preview first.

If the user has not named a destination, import to a new collection only after asking. A safe suggested name is `OpenAlex YYYY-MM-DD`, but never create it silently.

## 2. Search OpenAlex

Invoke the installed `literature-search-openalex` skill. Use its bundled CLI rather than recreating its API calls. Keep the selected fields small:

- `id`
- `display_name`
- `doi`
- `publication_year`
- `primary_location`
- `open_access`

Present a numbered table. Preserve the canonical OpenAlex URL and DOI URL. If no DOI exists, mark it clearly because Citation Finder and Zotero retrieval will be less reliable.

Do not choose a paper merely because it ranked first if multiple candidates are plausible. Ask the user to choose by number.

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

If the interface never becomes actionable after one bounded wait and one reload, use the manual handoff text below and stop browser automation:

```text
Citation Finder 当前没有加载出可操作的输入框。请在浏览器中打开
https://citation-finder.vercel.app/
把下面题目逐行粘贴进去，核对匹配结果后导出 RIS。下载完成后告诉我 RIS 文件路径：

<one exact title per line>
```

Do not substitute a different citation service without explicit user approval. Citation Finder is historically backed by PubMed searches, so non-biomedical titles may legitimately return no match.

## 4. Validate RIS

Run:

```powershell
python .agents/skills/openalex-ris-zotero/scripts/validate_ris.py "C:\path\to\download.ris" --json
```

Accept only when:

- At least one complete `TY` ... `ER` record exists.
- Record count matches the user's selection or any discrepancy is explained.
- Each title and DOI matches the selected OpenAlex record.
- The validator reports no unreviewed `L1`-`L4` link/attachment fields.

Exit code `0` means structurally valid with no warnings. Exit code `1` means invalid. Exit code `2` means valid but warning-bearing; show warnings and pause for review.

## 5. Import into Zotero

Immediately before import, summarize:

- Exact RIS path.
- Record count and titles.
- Destination library/collection.
- Duplicate policy: retain and report; never auto-delete or merge.
- Planned full-text action.

Obtain approval if the current request did not already authorize those exact targets.

With Computer Use:

1. Bring exactly one Zotero Desktop window to the foreground.
2. Confirm the intended library and collection in the left pane.
3. Use `File -> Import...`, select `A file`, choose the verified `.ris`, and complete the import dialog.
4. Verify imported items by title and DOI. If Zotero offers a new collection, use it only if approved.
5. Do not resolve duplicate warnings by deletion or merge without a separate instruction.

## 6. Find full text

For each verified parent item:

1. Expand the item. If a PDF/full-text child already exists, record `already present` and skip.
2. Confirm the parent item has a DOI or URL.
3. Right-click the parent item and invoke the visible localized command: `Find Full Text`, older `Find Available PDF`, or `查找全文`.
4. Invoke it once, then wait for Zotero's visible status to settle.
5. Expand the parent item again. A visible new PDF/full-text child is required for `downloaded`.

If a publisher login, CAPTCHA, consent, VPN, or institutional-access step appears, return control to the user and record `user action needed`. If Zotero reports no file, record `not found`.

## 7. Report

Return a compact table:

| Title | DOI | RIS | Zotero import | Full text |
|---|---|---|---|---|
| Exact title | DOI or none | matched/failed | imported/not imported | downloaded/already present/not found/user action needed |

List all paper and OpenAlex URLs used. State the Citation Finder redirect or failure if it affected the run.
