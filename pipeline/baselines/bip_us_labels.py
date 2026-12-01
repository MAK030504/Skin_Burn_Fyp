"""Read the BIP_US depth labels from the README.pdf that ships with the database.

The PDF lists every photo number (1-94) with its burn depth. Photos 1-20 are the
training set (.bmp) and 21-94 the testing set (.jpg). Yadav et al. (2019) collapse
depth into a graft decision: superficial dermal does not need a graft, deep dermal
and full thickness do.
"""

from __future__ import annotations

import re
from pathlib import Path

DEPTHS = {
    "superficial dermal": "superficial_dermal",
    "deep dermal": "deep_dermal",
    "full-thickness": "full_thickness",
}

GRAFT_BY_DEPTH = {
    "superficial_dermal": "non_graft",
    "deep_dermal": "graft",
    "full_thickness": "graft",
}

SPLIT_FOLDERS = {"train": "Training set", "test": "Testing set"}
SPLIT_IDS = {"train": range(1, 21), "test": range(21, 95)}

_LINE = re.compile(r"^(\d{1,3})\s+(superficial dermal|deep dermal|full-thickness)$", re.IGNORECASE)


def parse_readme_labels(readme_pdf: Path) -> dict[int, str]:
    """Return {photo_id: depth} parsed from the BIP_US README.pdf."""
    try:
        import pymupdf
    except ImportError:  # PyMuPDF older than 1.24 only exposes the fitz name
        import fitz as pymupdf

    if not readme_pdf.is_file():
        raise SystemExit(f"BIP_US README.pdf not found: {readme_pdf}")
    with pymupdf.open(readme_pdf) as document:
        text = "\n".join(page.get_text() for page in document)

    labels: dict[int, str] = {}
    for raw in text.splitlines():
        match = _LINE.match(raw.strip())
        if not match:
            continue
        photo_id = int(match.group(1))
        depth = DEPTHS[match.group(2).lower()]
        if photo_id in labels and labels[photo_id] != depth:
            raise SystemExit(f"README.pdf lists photo {photo_id} twice with different depths.")
        labels[photo_id] = depth

    expected = set(range(1, 95))
    if set(labels) != expected:
        missing = sorted(expected - set(labels))
        extra = sorted(set(labels) - expected)
        raise SystemExit(f"README.pdf labels are incomplete. Missing ids: {missing}. Unexpected ids: {extra}.")
    return labels


def build_manifest(root: Path) -> list[dict]:
    """Pair each image file with its README label and official split."""
    labels = parse_readme_labels(root / "README.pdf")
    rows: list[dict] = []
    for split, folder_name in SPLIT_FOLDERS.items():
        folder = root / folder_name
        if not folder.is_dir():
            raise SystemExit(f"BIP_US folder not found: {folder}")
        files = {}
        for path in folder.iterdir():
            if path.is_file() and path.stem.isdigit() and path.suffix.lower() in {".bmp", ".jpg", ".jpeg", ".png"}:
                files[int(path.stem)] = path
        wanted = set(SPLIT_IDS[split])
        if set(files) != wanted:
            raise SystemExit(
                f"{folder_name} should hold photos {min(wanted)}-{max(wanted)}. "
                f"Missing: {sorted(wanted - set(files))}. Unexpected: {sorted(set(files) - wanted)}."
            )
        for photo_id in sorted(files):
            depth = labels[photo_id]
            rows.append(
                {
                    "image_path": str(files[photo_id]),
                    "photo_id": photo_id,
                    "depth": depth,
                    "graft": GRAFT_BY_DEPTH[depth],
                    "split": split,
                }
            )
    return rows


def count_by(rows: list[dict], split: str, key: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for row in rows:
        if row["split"] == split:
            counts[row[key]] = counts.get(row[key], 0) + 1
    return dict(sorted(counts.items()))
