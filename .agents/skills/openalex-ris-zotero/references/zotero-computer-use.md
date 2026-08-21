# Zotero Computer Use procedure

Read the installed Computer Use skill, its core guidance, and its confirmation rules before acting. Use only its documented Windows-control APIs; this reference defines Zotero-specific decisions, not replacement API syntax.

## Window and state invariants

1. List apps/windows at the start and again after any user app switch, import transition, modal appearance, stale-handle error, or unexpected state.
2. Select exactly one returned Zotero window by app identity and exact visible title. Common titles include the localized library window and `Import`/`导入`. Never construct, guess, or reuse a window handle that no longer appears in the latest listing.
3. Follow an observe -> one action -> immediate refresh loop. Accessibility element indexes, screenshot IDs, coordinates, focus observations, and screenshot layers belong only to the state that returned them.
4. Prefer accessibility actions when the current tree exposes the intended control. When it does not, use only coordinates from the newest screenshot. If several screenshots/layers are returned, inspect the topmost relevant modal layer (highest current `zIndex`) rather than coordinates from the obscured main window.
5. Before typing, refresh and verify focus on the intended edit control. Type literal text separately; use key actions for Enter, Tab, and shortcuts. If the typed text is not visible after refresh, stop and reacquire focus instead of submitting an empty or wrong value.
6. If a click appears to do nothing, first refresh and list windows. A file picker or owned modal may already be open above the prior window. Do not double-click or repeat an uncertain action.

## Import verified RIS

Default to the localized `My Library`/`我的文库` root when the user did not request a collection. Do not create a topic collection by default.

1. Activate the unique Zotero library window and select the requested destination or the library root.
2. Use `File -> Import...` and refresh. Re-list windows if an `Import`/`导入` window or owned modal is expected.
3. Choose the file-import option for BibTeX/RIS/Zotero RDF, then continue once.
4. Refresh before interacting with the system file picker. Verify focus in the filename edit control, type the exact already-validated `.ris` path, press Enter, and refresh.
5. Unless the user explicitly requested a collection, leave `Place imported collections and items into new collection` (or localized equivalent) unchecked. If a requested collection must be created, verify the exact name is visibly present before submitting; otherwise cancel and report the blocker before importing to a different destination.
6. Continue and wait for an explicit `Imported N items`/localized completion signal. Dialog closure alone is not proof.
7. Finish, reacquire the main library window, and verify the expected record count plus titles/DOIs in the destination. Preserve suspected duplicates and report them.

## Batch Find Full Text

Batch mode is preferred only when the middle pane is demonstrably scoped to exactly the just-imported parent records, such as a verified import collection or a verified filtered result.

1. Confirm the visible result count and titles match the import preview. Never press `Ctrl+A` in an unfiltered library containing unrelated records.
2. Focus one parent item, press `Ctrl+A`, refresh, and verify Zotero reports exactly the expected selected count.
3. Right-click one selected parent item and invoke the visible `Find Full Text`, older `Find Available PDF`, or localized `查找全文` command once.
4. Refresh and verify the retrieval queue. Zotero may skip parent items that already contain PDFs.
5. Wait for the queue to settle, then verify each parent item or the result window. Use `downloaded`, `already present`, `not found`, or `user action needed`.

If the imported scope cannot be isolated and verified, fall back to one-item-at-a-time processing for the expected titles. Never broaden the selection merely to make batch mode possible.
