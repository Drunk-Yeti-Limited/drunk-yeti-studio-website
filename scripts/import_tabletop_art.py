#!/usr/bin/env python3
"""Create optimized public web copies of the Riftbreak proof-kit artwork."""
from __future__ import annotations

import argparse
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
STARTERS = ("circuit-rivals", "rift-scouts", "switchback-syndicate", "trail-crew")


def save_webp(archive: ZipFile, source: str, destination: Path, bound: int, quality: int) -> int:
    image_bytes = archive.read(source)
    with Image.open(BytesIO(image_bytes)) as opened:
        image = opened.convert("RGB")
        image.thumbnail((bound, bound), Image.Resampling.LANCZOS)
        output = BytesIO()
        image.save(output, "WEBP", quality=quality, method=6)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(output.getvalue())
    return len(output.getvalue())


def import_art(kit: Path) -> tuple[int, int]:
    total = count = 0
    with ZipFile(kit) as archive:
        for number in range(1, 61):
            name = f"YC-{number:03}.png"
            total += save_webp(archive, f"staged-fronts/{name}", ROOT / "assets/tabletop/cards" / name.replace(".png", ".webp"), 1200, 88)
            count += 1
        total += save_webp(archive, "shared-back.png", ROOT / "assets/tabletop/card-back.webp", 1200, 88)
        count += 1
        for number in range(1, 13):
            sku = f"RB-S1-W{number:02}"
            total += save_webp(archive, f"wrappers/{sku}.png", ROOT / "assets/tabletop/boosters" / f"{sku}.webp", 1800, 88)
            count += 1
        for slug in STARTERS:
            for side in ("front", "back"):
                source = f"starter-panel-art/{slug}-{side}.png"
                total += save_webp(archive, source, ROOT / "assets/tabletop/starters" / f"{slug}-{side}.webp", 1600, 88)
                count += 1
    return count, total


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("proof_kit", type=Path, help="Path to Riftbreak-v1.0.0-QPMN-Proof-Kit.zip")
    args = parser.parse_args()
    count, size = import_art(args.proof_kit)
    print(f"Prepared {count} optimized tabletop images ({size:,} bytes).")


if __name__ == "__main__":
    main()
