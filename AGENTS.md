# Installation contract

When the user asks an AI agent to install, deploy, set up, or test this repository, the task is incomplete until both skills are installed:

1. `.agents/skills/openalex-ris-zotero`
2. `.agents/skills/literature-search-openalex`

Use the system `skill-installer` workflow. Install into `$CODEX_HOME/skills` (or its documented default) and preserve the directory names above. If both are absent, install both repository paths in one call. If one already exists, do not overwrite it; install only the missing path.

After installation, run:

```text
python <skills-root>/openalex-ris-zotero/scripts/check_prerequisites.py
```

The check must confirm both `SKILL.md` files, Python 3.10+, and `uv`. If `uv` is missing, use an available `uv` setup skill or the official Astral installation documentation. Do not bundle, print, request, or copy an API key during installation. Small OpenAlex searches can run without a key; follow the OpenAlex skill's credential protocol only after a real 401/429 or a high-volume request.

Tell the user that newly installed skills become available on the next turn or after restarting/reopening Codex. Do not claim installation success from cloning the repository alone when the requested destination is the user's personal skills directory.

Before testing Zotero full-text retrieval, tell the user that subscription-only PDFs require pre-existing database access on the current computer through the campus network, an institution-approved VPN, or the institution's authorized off-campus access. OpenAlex metadata, RIS handling, and open-access retrieval do not inherently require campus access. Never request institutional credentials in chat or imply that this workflow grants database permission.
