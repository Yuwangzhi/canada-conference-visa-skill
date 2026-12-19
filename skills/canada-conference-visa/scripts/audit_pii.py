#!/usr/bin/env python3
"""Read-only heuristic identifier and privacy leak auditor for public guides and repos.

Scans text files, PDF text/metadata (when pypdf is installed), and ZIP archives
for common personal identifiers:
  - Chinese resident ID numbers (checksum-verified)
  - Chinese passport & HK/Macao permit patterns
  - Mainland China mobile numbers (compact, spaced, or hyphenated) & landlines
  - 16-19 digit bank/account numbers
  - IRCC Application Numbers (VAN), UCI, Receipt, IRCC No., Biometric ID & VFS references
  - Non-allowlisted email addresses
  - Caller-supplied custom blocklist terms

Important limitations (explicitly reported in JSON output):
  - Cannot automatically detect arbitrary human names unless supplied via
    --extra-term / --extra-terms-file.
  - Cannot inspect rasterized images or unsupported binary files without OCR;
    any skipped/uninspected files are listed under `uninspected_files`.

Exit codes:
  0 = all files inspected, 0 findings (`clean`)
  1 = one or more potential leaks detected (`pii_detected`)
  2 = 0 findings, but one or more files could not be inspected (`incomplete`)
"""

from __future__ import annotations

import argparse
import io
import json
import re
import sys
import zipfile
from pathlib import Path

try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None

SKIP_DIRS = {".git", "__pycache__", ".venv", "node_modules"}
SKIP_FILENAMES = {".DS_Store", "Thumbs.db"}
TEXT_EXTENSIONS = {
    ".md", ".txt", ".py", ".yaml", ".yml", ".json", ".toml", ".cfg", ".ini",
    ".sh", ".csv", ".html", ".css", ".js", ".tex", "",
}

ALLOWLIST_EMAIL_DOMAINS = {
    "example.com",
    "example.org",
    "university.edu",
    "aaai.org",
    "canada.ca",
    "getregistered.net",
    "underline.io",
    "users.noreply.github.com",
}

SYNTHETIC_PHONES = {"13800138000", "13900000000", "13000000000"}

RE_CN_ID = re.compile(
    r"(?<!\d)([1-9]\d{5}(?:19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx])(?!\d)"
)
RE_CN_PASSPORT = re.compile(r"(?<![A-Za-z0-9])((?:E[A-Z]|G|D|S|P)\d{7,8})(?![A-Za-z0-9])")
RE_HK_MACAO_PERMIT = re.compile(r"(?<![A-Za-z0-9])(C[A-Z]\d{7})(?![A-Za-z0-9])")
RE_CN_MOBILE = re.compile(r"(?<!\d)(1[3-9]\d[\s-]?\d{4}[\s-]?\d{4})(?!\d)")
RE_CN_LANDLINE = re.compile(r"(?<!\d)(0\d{2,3}[-\s]\d{7,8})(?!\d)")
RE_LONG_ACCOUNT = re.compile(r"(?<!\d)(\d{16,19})(?!\d)")
RE_IRCC_VAN = re.compile(r"(?<![A-Za-z0-9])([VSWECBF]\d{9})(?![A-Za-z0-9])")
RE_IRCC_UCI_LABELED = re.compile(
    r"(?i)\bUCI\b[^0-9\n]{0,12}(\d{2}[-\s]?\d{4}[-\s]?\d{4}|\d{4}[-\s]?\d{4})(?!\d)"
)
RE_IRCC_UCI_10DIGIT = re.compile(r"(?<!\d)(\d{2}-\d{4}-\d{4})(?!\d)")
RE_VFS_APPT_REF = re.compile(r"(?<![A-Za-z0-9])(CN[A-Z]{2}\d{10,16}(?:/\d+)?)(?![A-Za-z0-9])")
RE_IRCC_RECEIPT_LABELED = re.compile(
    r"(?i)(?:receipt|收据)[^\n]{0,20}?(?<![A-Za-z0-9])([A-Z]\d{9})(?![A-Za-z0-9])"
)
RE_IRCC_BIOMETRIC_NO_LABELED = re.compile(
    r"(?i)(?:IRCC\s*No\.?|IRCC\s*号码)[^0-9\n]{0,12}(\d{13})(?!\d)"
)
RE_IRCC_BIOMETRIC_ID_LABELED = re.compile(
    r"(?i)(?:Biometric\s*ID|ID\s*biom[eé]trique)[^0-9\n]{0,16}(\d{20})(?!\d)"
)
RE_EMAIL = re.compile(
    r"(?<![A-Za-z0-9._%+-])([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})(?![A-Za-z0-9.-])"
)


def valid_cn_id_checksum(id_str: str) -> bool:
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    check_map = "10X98765432"
    total = sum(int(id_str[i]) * weights[i] for i in range(17))
    return check_map[total % 11] == id_str[17].upper()


def mask_value(val: str) -> str:
    compact = val.strip()
    if len(compact) <= 4:
        return "*" * len(compact)
    return f"{compact[:2]}***{compact[-2:]}"


def scan_text(
    text: str,
    rel_path: str,
    extra_terms: list[str],
) -> list[dict]:
    findings: list[dict] = []
    lowered_terms = [(t, t.lower()) for t in extra_terms if t.strip()]

    for lineno, line in enumerate(text.splitlines(), start=1):
        for match in RE_CN_ID.finditer(line):
            val = match.group(1)
            if valid_cn_id_checksum(val):
                findings.append({
                    "file": rel_path,
                    "line": lineno,
                    "category": "chinese_resident_id",
                    "masked": mask_value(val),
                })
        for match in RE_CN_PASSPORT.finditer(line):
            val = match.group(1)
            findings.append({
                "file": rel_path,
                "line": lineno,
                "category": "passport_number_pattern",
                "masked": mask_value(val),
            })
        for match in RE_HK_MACAO_PERMIT.finditer(line):
            val = match.group(1)
            findings.append({
                "file": rel_path,
                "line": lineno,
                "category": "hk_macao_permit_pattern",
                "masked": mask_value(val),
            })
        for match in RE_CN_MOBILE.finditer(line):
            val = match.group(1)
            digits = re.sub(r"[\s-]", "", val)
            if digits not in SYNTHETIC_PHONES:
                findings.append({
                    "file": rel_path,
                    "line": lineno,
                    "category": "cn_mobile_number",
                    "masked": mask_value(digits),
                })
        for match in RE_CN_LANDLINE.finditer(line):
            val = match.group(1)
            findings.append({
                "file": rel_path,
                "line": lineno,
                "category": "cn_landline_number",
                "masked": mask_value(val),
            })
        for match in RE_LONG_ACCOUNT.finditer(line):
            val = match.group(1)
            if len(set(val)) > 2 and not RE_CN_ID.fullmatch(val):
                findings.append({
                    "file": rel_path,
                    "line": lineno,
                    "category": "long_account_or_card_number",
                    "masked": mask_value(val),
                })
        for match in RE_IRCC_VAN.finditer(line):
            val = match.group(1)
            findings.append({
                "file": rel_path,
                "line": lineno,
                "category": "ircc_application_number_van",
                "masked": mask_value(val),
            })
        uci_seen: set[str] = set()
        for match in RE_IRCC_UCI_LABELED.finditer(line):
            val = match.group(1)
            norm = re.sub(r"[\s-]", "", val)
            uci_seen.add(norm)
            findings.append({
                "file": rel_path,
                "line": lineno,
                "category": "ircc_uci_number",
                "masked": mask_value(norm),
            })
        for match in RE_IRCC_UCI_10DIGIT.finditer(line):
            val = match.group(1)
            norm = re.sub(r"[\s-]", "", val)
            if norm not in uci_seen:
                findings.append({
                    "file": rel_path,
                    "line": lineno,
                    "category": "ircc_uci_number",
                    "masked": mask_value(norm),
                })
        for match in RE_VFS_APPT_REF.finditer(line):
            val = match.group(1)
            findings.append({
                "file": rel_path,
                "line": lineno,
                "category": "vfs_appointment_reference",
                "masked": mask_value(val),
            })
        for match in RE_IRCC_RECEIPT_LABELED.finditer(line):
            val = match.group(1)
            findings.append({
                "file": rel_path,
                "line": lineno,
                "category": "ircc_receipt_number",
                "masked": mask_value(val),
            })
        for match in RE_IRCC_BIOMETRIC_NO_LABELED.finditer(line):
            val = match.group(1)
            findings.append({
                "file": rel_path,
                "line": lineno,
                "category": "ircc_biometric_number",
                "masked": mask_value(val),
            })
        for match in RE_IRCC_BIOMETRIC_ID_LABELED.finditer(line):
            val = match.group(1)
            findings.append({
                "file": rel_path,
                "line": lineno,
                "category": "ircc_biometric_id",
                "masked": mask_value(val),
            })
        for match in RE_EMAIL.finditer(line):
            val = match.group(1)
            domain = val.split("@", 1)[1].lower()
            if domain not in ALLOWLIST_EMAIL_DOMAINS:
                findings.append({
                    "file": rel_path,
                    "line": lineno,
                    "category": "email_address",
                    "masked": mask_value(val),
                })
        low_line = line.lower()
        for orig, low_term in lowered_terms:
            if low_term in low_line:
                findings.append({
                    "file": rel_path,
                    "line": lineno,
                    "category": "custom_blocklist_term",
                    "masked": mask_value(orig),
                })
    return findings


def scan_pdf_bytes(
    data: bytes,
    rel_path: str,
    extra_terms: list[str],
    findings: list[dict],
    uninspected: list[dict],
) -> bool:
    if PdfReader is None:
        uninspected.append({"file": rel_path, "reason": "pypdf_not_installed"})
        return False
    try:
        reader = PdfReader(io.BytesIO(data), strict=False)
        if reader.is_encrypted and not reader.decrypt(""):
            uninspected.append({"file": rel_path, "reason": "pdf_password_protected"})
            return False
        meta = reader.metadata or {}
        meta_lines = [f"{k}: {v}" for k, v in meta.items() if v]
        if meta_lines:
            findings.extend(scan_text("\n".join(meta_lines), f"{rel_path}#metadata", extra_terms))
        for page_idx, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            if text.strip():
                findings.extend(scan_text(text, f"{rel_path}#page{page_idx}", extra_terms))
        return True
    except Exception as exc:
        uninspected.append({"file": rel_path, "reason": f"pdf_read_failed:{type(exc).__name__}"})
        return False


def scan_zip_bytes(
    data: bytes,
    rel_path: str,
    extra_terms: list[str],
    findings: list[dict],
    uninspected: list[dict],
) -> int:
    scanned = 0
    try:
        with zipfile.ZipFile(io.BytesIO(data), "r") as zf:
            for info in sorted(zf.infolist(), key=lambda x: x.filename):
                if info.is_dir():
                    continue
                member_name = info.filename
                base_name = Path(member_name).name
                if base_name in SKIP_FILENAMES or "__MACOSX" in Path(member_name).parts:
                    continue
                member_rel = f"{rel_path}!/{member_name}"
                suffix = Path(member_name).suffix.lower()
                raw = zf.read(info)
                if suffix == ".pdf":
                    if scan_pdf_bytes(raw, member_rel, extra_terms, findings, uninspected):
                        scanned += 1
                elif suffix in TEXT_EXTENSIONS:
                    try:
                        text = raw.decode("utf-8")
                    except UnicodeDecodeError:
                        uninspected.append({"file": member_rel, "reason": "non_utf8_binary"})
                        continue
                    findings.extend(scan_text(text, member_rel, extra_terms))
                    scanned += 1
                else:
                    uninspected.append({"file": member_rel, "reason": f"unsupported_binary_ext:{suffix or 'none'}"})
    except Exception as exc:
        uninspected.append({"file": rel_path, "reason": f"zip_read_failed:{type(exc).__name__}"})
    return scanned


def audit_directory(root: Path, extra_terms: list[str]) -> dict:
    findings: list[dict] = []
    uninspected: list[dict] = []
    files_scanned = 0

    for path in sorted(root.rglob("*")):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if not path.is_file() or path.name in SKIP_FILENAMES:
            continue
        rel = str(path.relative_to(root))
        suffix = path.suffix.lower()

        if suffix == ".pdf":
            if scan_pdf_bytes(path.read_bytes(), rel, extra_terms, findings, uninspected):
                files_scanned += 1
        elif suffix == ".zip":
            files_scanned += scan_zip_bytes(path.read_bytes(), rel, extra_terms, findings, uninspected)
        elif suffix in TEXT_EXTENSIONS:
            try:
                content = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                uninspected.append({"file": rel, "reason": "non_utf8_binary"})
                continue
            files_scanned += 1
            findings.extend(scan_text(content, rel, extra_terms))
        else:
            uninspected.append({"file": rel, "reason": f"unsupported_binary_ext:{suffix or 'none'}"})

    if findings:
        status = "pii_detected"
    elif uninspected:
        status = "incomplete"
    else:
        status = "clean"

    return {
        "scope": "heuristic_pattern_and_blocklist_scan",
        "directory": str(root),
        "files_scanned": files_scanned,
        "finding_count": len(findings),
        "uninspected_count": len(uninspected),
        "status": status,
        "findings": findings,
        "uninspected_files": uninspected,
        "limitations": [
            "cannot_detect_arbitrary_person_names_without_blocklist",
            "cannot_inspect_rasterized_images_or_non_text_binaries_without_ocr",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="directory to audit")
    parser.add_argument(
        "--extra-term",
        action="append",
        default=[],
        help="additional case-insensitive term to forbid (may be repeated)",
    )
    parser.add_argument(
        "--extra-terms-file",
        type=Path,
        help="optional UTF-8 file containing one forbidden term per line (lines starting with # ignored)",
    )
    args = parser.parse_args()

    root = args.directory.expanduser().resolve()
    if not root.is_dir():
        parser.error("directory does not exist or is not a directory")

    terms = list(args.extra_term)
    if args.extra_terms_file:
        for raw in args.extra_terms_file.expanduser().read_text(encoding="utf-8").splitlines():
            s = raw.strip()
            if s and not s.startswith("#"):
                terms.append(s)

    report = audit_directory(root, terms)
    sys.stdout.write(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    if report["finding_count"] > 0:
        return 1
    if report["uninspected_count"] > 0:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
