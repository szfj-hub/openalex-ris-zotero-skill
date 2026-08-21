# Installation contract

When the user asks an AI agent to install, deploy, set up, or test this repository, the task is incomplete until both skills are installed:

1. `.agents/skills/openalex-ris-zotero`
2. `.agents/skills/literature-search-openalex`

Use the system `skill-installer` workflow. Install into `$CODEX_HOME/skills` (or its documented default) and preserve the directory names above. If both are absent, install both repository paths in one call. If one already exists, do not overwrite it; install only the missing path.

After installation, run:

```text
python <skills-root>/openalex-ris-zotero/scripts/check_prerequisites.py
```

The check must confirm both `SKILL.md` files, the bundled Crossref RIS builder, Python 3.10+, and `uv`. If `uv` is missing, use an available `uv` setup skill or the official Astral installation documentation. Do not bundle, print, request, or copy an API key during installation. Small OpenAlex searches and the bounded public Crossref metadata route can run without a key; follow the OpenAlex skill's credential protocol only after a real 401/429 or a high-volume request.

Tell the user that newly installed skills become available on the next turn or after restarting/reopening Codex. Do not claim installation success from cloning the repository alone when the requested destination is the user's personal skills directory.

Before testing Zotero full-text retrieval, tell the user that subscription-only PDFs require pre-existing database access on the current computer through the campus network, an institution-approved VPN, or the institution's authorized off-campus access. OpenAlex metadata, RIS handling, and open-access retrieval do not inherently require campus access. Never request institutional credentials in chat or imply that this workflow grants database permission.

Use `build_ris_from_openalex.py` as the default RIS route. Citation Finder is optional recovery only and must not block Crossref-verified records. Before Zotero UI work, read the skill's `references/zotero-computer-use.md`; refresh app/window/state after every transition and batch Find Full Text only inside an exactly verified imported scope.
