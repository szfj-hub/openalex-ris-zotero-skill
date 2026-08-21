#!/usr/bin/env python3
"""Check that the two-skill bundle and its local runtime are available."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--skills-root",
        type=Path,
        help="Directory containing installed skill folders; defaults to this bundle's parent skills directory",
    )
    args = parser.parse_args()

    default_root = Path(__file__).resolve().parents[2]
    skills_root = (args.skills_root or default_root).expanduser().resolve()
    orchestrator = skills_root / "openalex-ris-zotero" / "SKILL.md"
    openalex = skills_root / "literature-search-openalex" / "SKILL.md"
    ris_builder = (
        skills_root
        / "openalex-ris-zotero"
        / "scripts"
        / "build_ris_from_openalex.py"
    )
    uv_path = shutil.which("uv")

    checks = {
        "skills_root": str(skills_root),
        "openalex_ris_zotero": orchestrator.is_file(),
        "literature_search_openalex": openalex.is_file(),
        "crossref_ris_builder": ris_builder.is_file(),
        "python_3_10_or_newer": sys.version_info >= (3, 10),
        "uv_available": uv_path is not None,
        "uv_path": uv_path,
    }
    checks["ready"] = all(
        checks[key]
        for key in (
            "openalex_ris_zotero",
            "literature_search_openalex",
            "crossref_ris_builder",
            "python_3_10_or_newer",
            "uv_available",
        )
    )
    print(json.dumps(checks, ensure_ascii=False, indent=2))
    return 0 if checks["ready"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
