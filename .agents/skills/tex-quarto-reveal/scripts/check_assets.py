#!/usr/bin/env python3
"""Check whether figure assets referenced by story_map or asset_manifest resolve.

Usage:
    python scripts/check_assets.py build/asset_manifest.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python scripts/check_assets.py <asset_manifest.json>", file=sys.stderr)
        return 1

    manifest_path = Path(sys.argv[1]).expanduser().resolve()
    if not manifest_path.exists():
        print(f"Manifest not found: {manifest_path}", file=sys.stderr)
        return 1

    payload = json.loads(manifest_path.read_text(encoding="utf-8"))
    assets = payload.get("assets", [])
    missing = []

    for asset in assets:
        resolved = asset.get("resolved_path")
        exists = asset.get("exists", False)
        if not exists or not resolved:
            missing.append(asset)
            continue
        if not Path(resolved).exists():
            missing.append(asset)

    print(f"Checked {len(assets)} assets")
    if missing:
        print("Missing assets:")
        for asset in missing:
            print(
                f"- {asset.get('figure_id')}: declared={asset.get('declared_path')} resolved={asset.get('resolved_path')}"
            )
        return 2

    print("All assets resolved successfully")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
