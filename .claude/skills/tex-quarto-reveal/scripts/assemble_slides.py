#!/usr/bin/env python3
"""
assemble_slides.py — assemble slides.qmd from slides/*.md

Usage:
    python assemble_slides.py <deck_dir>

    deck_dir must contain:
        _header.yml        — YAML front matter block (without the --- delimiters)
        slides/            — directory of *.md slide files

    Produces:
        <deck_dir>/slides.qmd

Each slides/*.md file:
    - May have a YAML front matter block (--- ... ---) which is stripped
    - May contain ![cite](<raw citation text>) markers which are extracted,
      formatted, and collected into a .cite-footer div appended to that slide
    - Blank files (after stripping front matter) are skipped

Citation syntax:
    Plain text: (Author et al., year)
    Marker:     ![cite](Full citation string here)

    The marker is removed from body text. All markers on a slide are
    formatted and placed in a .cite-footer div at the slide bottom.
"""

import re
import sys
import os
from pathlib import Path


# ---------------------------------------------------------------------------
# Citation formatting
# ---------------------------------------------------------------------------

def _first_author_last_name(author_block: str) -> str:
    """Extract last name of first author from a structured author block."""
    # "Last, F., Last, F., & Last, F." → "Last"
    # strip leading/trailing whitespace
    block = author_block.strip()
    # take everything before the first comma
    first_chunk = block.split(",")[0].strip()
    # handle "First Last" order (no comma) — take last token
    tokens = first_chunk.split()
    return tokens[-1] if tokens else block


def _has_multiple_authors(author_block: str) -> bool:
    """Return True if the author block contains more than one author."""
    return "&" in author_block or author_block.count(",") >= 2


def _truncate(text: str, max_chars: int = 60) -> str:
    if len(text) <= max_chars:
        return text
    return text[:max_chars].rstrip() + "…"


def format_citation(raw: str) -> str:
    """
    Format a raw citation string into: "Last (et al.) Title (year)"

    Handles two forms:
      Structured: "Last, F., Last, F., & Last, F. (year). Title. Rest"
      Loose:      "Wilson good enough practices PLOS 2017 https://..."
    """
    raw = raw.strip()

    # --- Try structured form ---
    # Pattern: author block, then (year), then ". Title sentence."
    structured = re.match(
        r'^(.+?)\s*\((\d{4})\)\.\s*(.+?)(?:\.|$)',
        raw,
        re.DOTALL,
    )
    if structured:
        author_block = structured.group(1)
        year = structured.group(2)
        title = structured.group(3).strip()
        last = _first_author_last_name(author_block)
        et_al = " et al." if _has_multiple_authors(author_block) else ""
        return f"{last}{et_al} {_truncate(title)} ({year})"

    # --- Loose form ---
    # Strip URLs
    loose = re.sub(r'https?://\S+', '', raw).strip()
    # Extract year
    year_match = re.search(r'\b(1[89]\d{2}|20\d{2})\b', loose)
    year = year_match.group(1) if year_match else "n.d."
    if year_match:
        loose = loose[:year_match.start()] + loose[year_match.end():]
    # Clean up punctuation runs
    loose = re.sub(r'\s+', ' ', loose).strip().strip('.,;:')
    # First token → last name; rest → title (title-cased)
    tokens = loose.split()
    if not tokens:
        return _truncate(raw, 80)
    last = tokens[0]
    # Remove obvious journal/venue words that aren't titles
    _STOP = {'in', 'proceedings', 'journal', 'conference', 'workshop',
             'annual', 'meeting', 'acl', 'acm', 'ieee', 'arxiv', 'plos',
             'nature', 'science', 'cell'}
    title_tokens = [t for t in tokens[1:] if t.lower() not in _STOP]
    title = ' '.join(title_tokens).strip('.,;:')
    title = title[:1].upper() + title[1:] if title else ''
    return f"{last} {_truncate(title)} ({year})"


# ---------------------------------------------------------------------------
# Front matter stripping
# ---------------------------------------------------------------------------

def strip_frontmatter(text: str) -> str:
    """Remove a leading YAML front matter block (--- ... ---) if present."""
    if not text.startswith('---'):
        return text
    # find closing ---
    end = text.find('\n---', 3)
    if end == -1:
        return text
    return text[end + 4:].lstrip('\n')


# ---------------------------------------------------------------------------
# Citation marker extraction
# ---------------------------------------------------------------------------

_CITE_RE = re.compile(r'!\[cite\]\((.+?)\)(?=\s|$)', re.DOTALL)


def extract_citations(body: str) -> tuple[str, list[str]]:
    """
    Remove all ![cite](...) markers from body text.
    Returns (cleaned_body, list_of_raw_citation_strings).
    Uses a balanced-paren scanner to handle long citation strings robustly.
    """
    citations = []
    result = []
    i = 0
    while i < len(body):
        # look for ![cite](
        marker = body.find('![cite](', i)
        if marker == -1:
            result.append(body[i:])
            break
        result.append(body[i:marker])
        # scan for matching closing paren
        depth = 1
        j = marker + len('![cite](')
        while j < len(body) and depth > 0:
            if body[j] == '(':
                depth += 1
            elif body[j] == ')':
                depth -= 1
            j += 1
        raw = body[marker + len('![cite]('):j - 1]
        citations.append(raw.strip())
        i = j
    cleaned = ''.join(result)
    return cleaned, citations


# ---------------------------------------------------------------------------
# Footer div builder
# ---------------------------------------------------------------------------

def build_footer(citations: list[str]) -> str:
    """Build a .cite-footer div from a list of raw citation strings."""
    formatted = [format_citation(c) for c in citations]
    n = len(formatted)

    if n == 1:
        return f'\n::: {{.cite-footer}}\n{formatted[0]}\n:::\n'

    # two-column layout
    split = (n + 1) // 2
    left = formatted[:split]
    right = formatted[split:]

    left_md = '\n\n'.join(left)
    right_md = '\n\n'.join(right)

    return (
        '\n::: {.cite-footer}\n'
        ':::: {.columns}\n'
        '::: {.column width="50%"}\n'
        f'{left_md}\n'
        ':::\n'
        '::: {.column width="50%"}\n'
        f'{right_md}\n'
        ':::\n'
        '::::\n'
        ':::\n'
    )


# ---------------------------------------------------------------------------
# Main assembly
# ---------------------------------------------------------------------------

def assemble(deck_dir: Path) -> None:
    header_path = deck_dir / '_header.yml'
    slides_dir = deck_dir / 'slides'
    output_path = deck_dir / 'slides.qmd'

    if not header_path.exists():
        print(f"[ERROR] _header.yml not found in {deck_dir}", file=sys.stderr)
        sys.exit(1)

    if not slides_dir.is_dir():
        print(f"[ERROR] slides/ directory not found in {deck_dir}", file=sys.stderr)
        sys.exit(1)

    header = header_path.read_text(encoding='utf-8').strip()
    # Wrap in --- delimiters if not already present
    if not header.startswith('---'):
        header = f'---\n{header}\n---'

    md_files = sorted(slides_dir.glob('*.md'))
    if not md_files:
        print(f"[WARN] No .md files found in {slides_dir}", file=sys.stderr)

    slide_bodies = []
    for md_path in md_files:
        raw = md_path.read_text(encoding='utf-8')
        body = strip_frontmatter(raw)
        # extract citation markers
        body, citations = extract_citations(body)
        body = body.strip()
        # skip blank slides
        if not body:
            print(f"[SKIP] {md_path.name} (blank after stripping)")
            continue
        # append footer if citations present
        if citations:
            body = body + build_footer(citations)
        slide_bodies.append(body)
        print(f"[ OK] {md_path.name}" + (f" ({len(citations)} cite)" if citations else ""))

    slides_content = '\n\n---\n\n'.join(slide_bodies)
    qmd = f'{header}\n\n{slides_content}\n'
    output_path.write_text(qmd, encoding='utf-8')
    print(f"\n[OK] wrote {output_path} ({len(slide_bodies)} slides)")


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <deck_dir>", file=sys.stderr)
        sys.exit(1)
    assemble(Path(sys.argv[1]).resolve())
