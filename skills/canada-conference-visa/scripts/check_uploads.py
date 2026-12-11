#!/usr/bin/env python3
"""Read-only technical preflight for local Canada visitor visa upload directories.

Checks local byte limits (inclusive), allowed extensions, SHA-256 digests,
PDF readability/encryption/XFA flags, mobile scanner metadata hints, and
optional image dimensions. Does NOT modify, compress, or upload files, and
does NOT replace content, translation, photo compliance, or desktop Adobe
Reader validation.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None

try:
    from PIL import Image
except ImportError:
    Image = None

MOBILE_SCANNER_HINTS = (
    "camscanner",
    "intsig",
    "adobe scan",
    "microsoft lens",
    "office lens",
    "scannable",
    "tiny scanner",
    "genius scan",
    "vflat",
)

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".tiff", ".tif"}
IGNORED_METADATA_EXTENSIONS = {".md", ".json", ".sha256", ".txt"}


def positive_integer(value: str) -> int:
    number = int(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("must be a positive byte count")
    return number


def inspect_file(
    path: Path,
    allowed: set[str],
    max_bytes: int | None,
    display_name: str | None = None,
) -> dict:
    item: dict = {"filename": display_name or path.name, "errors": []}
    notes: list[str] = []

    if path.is_symlink():
        item["errors"].append("symbolic_link_requires_review")
        return item

    try:
        item["bytes"] = path.stat().st_size
        item["size_mb_decimal"] = round(item["bytes"] / 1_000_000, 3)
        item["size_mib_binary"] = round(item["bytes"] / 1_048_576, 3)
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            header = stream.read(16)
            digest.update(header)
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        item["sha256"] = digest.hexdigest()

        if item["bytes"] == 0:
            item["errors"].append("empty_file")
        if max_bytes is not None and item["bytes"] > max_bytes:
            item["errors"].append("exceeds_supplied_size_limit")
            if item["bytes"] <= 4_194_304 and max_bytes == 4_000_000:
                notes.append(
                    f"File shows {item['size_mib_binary']} MiB in binary units (e.g. Windows Explorer) "
                    f"but {item['size_mb_decimal']} MB decimal ({item['bytes']:,} bytes > 4,000,000); "
                    "compress below 3.8 MB to avoid portal upload rejections."
                )

        suffix = path.suffix.lower()
        if suffix not in allowed:
            item["errors"].append("extension_not_in_supplied_allowlist")

        if suffix == ".pdf":
            if not header.startswith(b"%PDF-"):
                item["errors"].append("missing_pdf_header")
                item["pdf_structure_checked"] = False
            elif PdfReader is None:
                item["pdf_structure_checked"] = False
                item["pdf_structure_note"] = "pypdf_not_installed"
            else:
                try:
                    reader = PdfReader(path, strict=False)
                    item["encrypted"] = reader.is_encrypted
                    opens_without_password = not reader.is_encrypted or bool(reader.decrypt(""))
                    item["opens_without_password"] = opens_without_password
                    if not opens_without_password:
                        item["pdf_structure_checked"] = False
                        item["errors"].append("pdf_open_password_required")
                    else:
                        root = reader.trailer["/Root"]
                        acro_ref = root.get("/AcroForm")
                        acro = acro_ref.get_object() if acro_ref else {}
                        item["xfa_present"] = bool(acro.get("/XFA"))
                        item["static_pdf_page_count"] = len(reader.pages)
                        item["acroform_field_count"] = len(reader.get_fields() or {})
                        item["pdf_structure_checked"] = True
                        if item["xfa_present"]:
                            notes.append(
                                "Static page count may not reflect displayed XFA pages; "
                                "verify and Validate in desktop Adobe Reader."
                            )
                        meta = reader.metadata or {}
                        producer_blob = " ".join(
                            str(meta.get(k, ""))
                            for k in ("/Producer", "/Creator", "/Author")
                            if meta.get(k)
                        ).lower()
                        if any(hint in producer_blob for hint in MOBILE_SCANNER_HINTS):
                            item["mobile_scanner_metadata_detected"] = True
                            notes.append(
                                "PDF metadata indicates a mobile scanner app; if your agency "
                                "strictly requires flatbed color scans, confirm or re-scan."
                            )
                        rotated_pages: list[int] = []
                        orientations: set[str] = set()
                        for page_idx, page in enumerate(reader.pages, start=1):
                            rot = int(page.get("/Rotate", 0) or 0) % 360
                            if rot != 0:
                                rotated_pages.append(page_idx)
                            box = page.mediabox
                            pw, ph = float(box.width), float(box.height)
                            if rot in (90, 270):
                                pw, ph = ph, pw
                            if pw > ph * 1.05:
                                orientations.add("landscape")
                            elif ph > pw * 1.05:
                                orientations.add("portrait")
                        if rotated_pages:
                            item["rotated_pages"] = rotated_pages
                            notes.append(
                                f"PDF has non-zero /Rotate flags on page(s) {rotated_pages}; "
                                "visually inspect orientation before uploading."
                            )
                        if len(orientations) > 1:
                            item["mixed_page_orientations"] = True
                            notes.append(
                                "PDF mixes portrait and landscape pages; confirm all scanned "
                                "pages read upright."
                            )
                except Exception as error:
                    item["pdf_structure_checked"] = False
                    err_name = type(error).__name__
                    item["pdf_error_type"] = err_name
                    if err_name == "DependencyError" or "cryptography" in str(error).lower():
                        item["pdf_structure_note"] = "cryptography_required_for_aes_pdf"
                        notes.append(
                            "AES-encrypted PDF (common on official IRCC XFA forms) requires "
                            "the 'cryptography' package; re-run with "
                            "`uv run --with pypdf --with cryptography --with pillow`."
                        )
                    else:
                        item["errors"].append("pdf_structure_read_failed")
        elif suffix in IMAGE_EXTENSIONS:
            if Image is None:
                item["image_checked"] = False
                item["image_note"] = "pillow_not_installed"
            else:
                try:
                    with Image.open(path) as img:
                        img.verify()
                    with Image.open(path) as img:
                        width, height = img.size
                        item["image_checked"] = True
                        item["image_width"] = width
                        item["image_height"] = height
                        item["image_aspect_ratio"] = round(width / height, 4) if height else None
                        if min(width, height) < 300:
                            notes.append(
                                "Image resolution is below 300px on the short edge; check readability "
                                "and Digital photo pixel minimums."
                            )
                except Exception as error:
                    item["image_checked"] = False
                    item["errors"].append("image_read_failed")
                    item["image_error_type"] = type(error).__name__
    except OSError as error:
        item["errors"].append("file_read_failed")
        item["read_error_type"] = type(error).__name__

    if notes:
        item["review_notes"] = notes
    return item


def scan_directory(
    directory: Path,
    allowed: set[str],
    max_bytes: int | None,
    recursive: bool = False,
) -> dict:
    files: list[dict] = []
    ignored: list[str] = []
    skipped_subdirs: list[str] = []

    def _walk(current: Path) -> None:
        for path in sorted(current.iterdir()):
            rel = str(path.relative_to(directory))
            if path.name in {".DS_Store", "Thumbs.db", "__MACOSX"}:
                ignored.append(rel)
            elif path.is_symlink():
                files.append(inspect_file(path, allowed, max_bytes, display_name=rel))
            elif path.is_dir():
                if recursive:
                    _walk(path)
                else:
                    skipped_subdirs.append(rel)
            elif path.suffix.lower() in IGNORED_METADATA_EXTENSIONS:
                ignored.append(rel)
            elif path.is_file():
                files.append(inspect_file(path, allowed, max_bytes, display_name=rel))

    _walk(directory)

    incomplete: list[str] = []
    if max_bytes is None:
        incomplete.append("actual_account_size_limit_not_supplied")
    if skipped_subdirs:
        incomplete.append("subdirectories_not_inspected")
    if any(item.get("pdf_structure_note") == "pypdf_not_installed" for item in files):
        incomplete.append("pdf_structure_not_checked_without_pypdf")
    if any(item.get("pdf_structure_note") == "cryptography_required_for_aes_pdf" for item in files):
        incomplete.append("aes_pdf_not_checked_without_cryptography")
    if not files:
        incomplete.append("no_upload_candidates_found")

    error_count = sum(len(item["errors"]) for item in files)
    status = "failed" if error_count else ("incomplete" if incomplete else "no_detected_technical_errors")

    return {
        "scope": "local_technical_preflight_only",
        "directory": str(directory),
        "recursive": recursive,
        "technical_check_status": status,
        "max_bytes_inclusive": max_bytes,
        "allowed_extensions": sorted(allowed),
        "file_count": len(files),
        "error_count": error_count,
        "incomplete_checks": incomplete,
        "ignored_local_metadata": ignored,
        "skipped_subdirectories": skipped_subdirs,
        "files": files,
        "requires_separate_review": [
            "actual_account_checklist_and_upload_state",
            "document_content_translation_photo_recency_and_signatures",
            "desktop_Adobe_validation_of_applicable_XFA_forms",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument(
        "--max-bytes",
        type=positive_integer,
        help="inclusive byte cap from the actual account (e.g., 4000000 for 4 MB conservative cap)",
    )
    parser.add_argument(
        "--allowed-ext",
        default=".pdf,.jpg,.jpeg,.png,.doc,.tiff",
        help="comma-separated allowed extensions; pass .docx when auditing agency kickoff packages",
    )
    parser.add_argument(
        "--recursive",
        action="store_true",
        help="inspect nested subdirectories recursively",
    )
    parser.add_argument(
        "--json-out",
        type=Path,
        help="optional path to save JSON report (must be outside the inspected directory)",
    )
    args = parser.parse_args()

    directory = args.directory.expanduser().resolve()
    if not directory.is_dir():
        parser.error("directory does not exist or is not a directory")

    allowed = {ext.strip().lower() for ext in args.allowed_ext.split(",") if ext.strip()}
    if not allowed or any(not ext.startswith(".") for ext in allowed):
        parser.error("--allowed-ext must contain extensions such as .pdf,.jpg")

    report = scan_directory(directory, allowed, args.max_bytes, recursive=args.recursive)
    text = json.dumps(report, ensure_ascii=False, indent=2) + "\n"

    if args.json_out:
        destination = args.json_out.expanduser().resolve()
        if destination.suffix.lower() != ".json":
            parser.error("--json-out must end in .json")
        if destination.is_relative_to(directory):
            parser.error("save the report outside the inspected upload directory")
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(text, encoding="utf-8")

    sys.stdout.write(text)
    if report["error_count"]:
        return 1
    if report["incomplete_checks"]:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
