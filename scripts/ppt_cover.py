"""Render the title slide (page 1) of a talk PDF to a cover image for /ppts/ (.webp or .jpg).

Usage:
    uvx --from pymupdf --with pillow python scripts/ppt_cover.py <slides.pdf> <cover.webp> [--width 1600]
"""

from __future__ import annotations

import argparse
import io
from pathlib import Path

import pymupdf as fitz
from PIL import Image


def render_cover(pdf: Path, out: Path, width: int = 1600, page: int = 0) -> tuple[int, int]:
    """Rasterize one PDF page at a fixed pixel width and save it as WebP."""
    with fitz.open(pdf) as doc:
        p = doc[page]
        scale = width / p.rect.width  # PDF points -> pixels
        pix = p.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)
    img = Image.open(io.BytesIO(pix.tobytes("png")))
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.suffix.lower() in (".jpg", ".jpeg"):  # JPEG for link-preview (Open Graph) images
        img.save(out, "JPEG", quality=88, optimize=True, progressive=True)
    else:
        img.save(out, "WEBP", quality=85, method=6)
    return img.size


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("pdf", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--width", type=int, default=1600)
    ap.add_argument("--page", type=int, default=0, help="0-based page index")
    a = ap.parse_args()
    w, h = render_cover(a.pdf, a.out, a.width, a.page)
    print(f"{a.out}: {w}x{h}, {a.out.stat().st_size / 1024:.0f} KiB")


if __name__ == "__main__":
    main()
