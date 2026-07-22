#!/usr/bin/env python3
"""Extract structure, figures, labels, and equations from a LaTeX source file.

This script is intentionally lightweight and deterministic. It does not try to
fully parse LaTeX. Instead, it extracts the parts most useful for scientific
slide generation:
- section hierarchy
- figure environments and included graphics
- labels and refs
- display equations
- bibliography references

Usage:
    python scripts/extract_tex.py source/paper.tex build

Outputs:
    build/story_map.json
    build/asset_manifest.json
    build/outline.md
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

SECTION_RE = re.compile(r"\\(section|subsection|subsubsection)\*?\{([^}]*)\}")
INCLUDEGRAPHICS_RE = re.compile(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]*)\}")
LABEL_RE = re.compile(r"\\label\{([^}]*)\}")
REF_RE = re.compile(r"\\(?:ref|eqref|autoref|cref|Cref)\{([^}]*)\}")
CITE_RE = re.compile(r"\\(?:cite|citet|citep|parencite|textcite)(?:\[[^\]]*\])?\{([^}]*)\}")
DISPLAY_EQ_RE = re.compile(
    r"\\\[(.*?)\\\]|\\begin\{equation\*?\}(.*?)\\end\{equation\*?\}|\$\$(.*?)\$\$",
    re.DOTALL,
)
FIGURE_ENV_RE = re.compile(r"\\begin\{figure\*?\}(.*?)\\end\{figure\*?\}", re.DOTALL)
CAPTION_RE = re.compile(r"\\caption(?:\[[^\]]*\])?\{([^}]*)\}")
BIB_RE = re.compile(r"\\bibliography\{([^}]*)\}|\\addbibresource\{([^}]*)\}")
COMMENT_RE = re.compile(r"(?<!\\)%.*")
COMMAND_RE = re.compile(r"\\[a-zA-Z@]+")


def strip_comments(text: str) -> str:
    lines = []
    for line in text.splitlines():
        lines.append(COMMENT_RE.sub("", line))
    return "\n".join(lines)


def clean_inline_tex(text: str) -> str:
    text = COMMAND_RE.sub("", text)
    text = text.replace("{", " ").replace("}", " ")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def summarize_paragraphs(text: str, max_items: int = 8) -> list[str]:
    chunks = [c.strip() for c in re.split(r"\n\s*\n", text) if c.strip()]
    cleaned: list[str] = []
    for chunk in chunks:
        item = clean_inline_tex(chunk)
        if len(item) >= 40:
            cleaned.append(item[:240].strip())
        if len(cleaned) >= max_items:
            break
    return cleaned


def parse_sections(text: str) -> list[dict[str, str]]:
    return [
        {"level": match.group(1), "title": clean_inline_tex(match.group(2))}
        for match in SECTION_RE.finditer(text)
    ]


def parse_figures(text: str) -> list[dict[str, Any]]:
    figures: list[dict[str, Any]] = []
    for idx, env in enumerate(FIGURE_ENV_RE.finditer(text), start=1):
        block = env.group(1)
        paths = INCLUDEGRAPHICS_RE.findall(block)
        caption_match = CAPTION_RE.search(block)
        labels = LABEL_RE.findall(block)
        figures.append(
            {
                "id": f"figure_{idx}",
                "paths": paths,
                "caption": clean_inline_tex(caption_match.group(1)) if caption_match else "",
                "labels": labels,
            }
        )
    return figures


def parse_equations(text: str) -> list[str]:
    equations: list[str] = []
    for match in DISPLAY_EQ_RE.finditer(text):
        groups = [g for g in match.groups() if g]
        if not groups:
            continue
        eq = re.sub(r"\s+", " ", groups[0]).strip()
        if eq:
            equations.append(eq[:400])
    return equations


def parse_bibliography(text: str) -> list[str]:
    refs: list[str] = []
    for match in BIB_RE.finditer(text):
        for group in match.groups():
            if group:
                refs.extend([part.strip() for part in group.split(",") if part.strip()])
    return refs


def build_story_map(tex_path: Path, text: str) -> dict[str, Any]:
    sections = parse_sections(text)
    figures = parse_figures(text)
    equations = parse_equations(text)
    refs = sorted(set(REF_RE.findall(text)))
    cites: list[str] = []
    for cite_group in CITE_RE.findall(text):
        cites.extend([item.strip() for item in cite_group.split(",") if item.strip()])

    summary = summarize_paragraphs(text)

    return {
        "source_file": str(tex_path),
        "sections": sections,
        "figures": figures,
        "display_equations": equations,
        "labels_referenced": sorted(set(refs)),
        "citations": sorted(set(cites)),
        "bibliography_files": parse_bibliography(text),
        "summary_chunks": summary,
        "notes": [
            "This is a structural extraction, not a semantic scientific summary.",
            "Use the extracted sections, figures, and equations as inputs to rhetoric restructuring.",
        ],
    }


def build_asset_manifest(tex_path: Path, figures: list[dict[str, Any]]) -> dict[str, Any]:
    source_dir = tex_path.parent
    assets: list[dict[str, Any]] = []
    for figure in figures:
        for path_str in figure["paths"]:
            candidate = Path(path_str)
            if not candidate.suffix:
                found = None
                for ext in [".pdf", ".png", ".jpg", ".jpeg", ".svg", ".eps"]:
                    test_path = source_dir / f"{path_str}{ext}"
                    if test_path.exists():
                        found = test_path
                        break
                resolved = found
            else:
                resolved = (source_dir / candidate) if not candidate.is_absolute() else candidate
            assets.append(
                {
                    "figure_id": figure["id"],
                    "declared_path": path_str,
                    "resolved_path": str(resolved) if resolved and resolved.exists() else None,
                    "exists": bool(resolved and resolved.exists()),
                    "caption": figure["caption"],
                    "labels": figure["labels"],
                }
            )
    return {"source_file": str(tex_path), "assets": assets}


def build_outline(story_map: dict[str, Any]) -> str:
    lines = [
        "# Candidate outline",
        "",
        "Use this as a starting point for rhetoric restructuring.",
        "",
        "## Candidate framing",
        "- State the question and why it matters now",
        "- Name the central claim in one sentence",
        "",
        "## Candidate deck spine",
        "1. Motivation / question",
        "2. Why the problem is hard",
        "3. Design or mechanism",
        "4. Main result",
        "5. Interpretation",
        "6. Robustness or limits",
        "7. Conclusion",
        "",
        "## Source sections",
    ]
    for section in story_map.get("sections", []):
        lines.append(f"- {section['level']}: {section['title']}")
    if story_map.get("figures"):
        lines.extend(["", "## Figures discovered"])
        for fig in story_map["figures"]:
            title = fig["caption"] or "(no caption found)"
            paths = ", ".join(fig["paths"]) if fig["paths"] else "(no path found)"
            lines.append(f"- {fig['id']}: {title} — {paths}")
    return "\n".join(lines) + "\n"


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> int:
    if len(sys.argv) != 3:
        print("Usage: python scripts/extract_tex.py <input.tex> <output_dir>", file=sys.stderr)
        return 1

    tex_path = Path(sys.argv[1]).expanduser().resolve()
    out_dir = Path(sys.argv[2]).expanduser().resolve()

    if not tex_path.exists():
        print(f"Input file not found: {tex_path}", file=sys.stderr)
        return 1

    out_dir.mkdir(parents=True, exist_ok=True)

    raw_text = tex_path.read_text(encoding="utf-8", errors="ignore")
    text = strip_comments(raw_text)

    story_map = build_story_map(tex_path, text)
    asset_manifest = build_asset_manifest(tex_path, story_map["figures"])
    outline = build_outline(story_map)

    write_json(out_dir / "story_map.json", story_map)
    write_json(out_dir / "asset_manifest.json", asset_manifest)
    (out_dir / "outline.md").write_text(outline, encoding="utf-8")

    print(f"Wrote {out_dir / 'story_map.json'}")
    print(f"Wrote {out_dir / 'asset_manifest.json'}")
    print(f"Wrote {out_dir / 'outline.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
