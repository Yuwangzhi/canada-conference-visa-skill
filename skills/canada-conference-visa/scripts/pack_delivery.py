#!/usr/bin/env python3
"""Package categorized visa materials into a clean numbered ('1、xxx') delivery ZIP.

Designed for delivering organized packages to a visa agency or local archive.
Automatically blocks common private/secret filenames (e.g., GCKey 2FA recovery
codes, grant card notes, raw phone backups), validates every staged file via
check_uploads.py, writes an index TXT file, and builds a clean UTF-8 ZIP
without macOS/Windows junk files.

Note: ZIP archives are for agency/local delivery only and must NOT be uploaded
directly into IRCC per-slot upload fields.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import check_uploads  # noqa: E402

BLOCKED_FILENAME_TOKENS = (
    "gckey",
    "recovery",
    "恢复码",
    "2fa",
    "密码",
    "password",
    "经费卡",
    "卡面",
    "手机拍",
    "旧单",
    ".ds_store",
    "__macosx",
)


def is_blocked_source(path_str: str) -> str | None:
    lowered = path_str.lower()
    for token in BLOCKED_FILENAME_TOKENS:
        if token in lowered:
            return token
    return None


def build_delivery_zip(
    manifest_path: Path,
    base_dir: Path,
    out_zip: Path,
    max_bytes: int | None,
    allowed_ext: set[str],
    allow_unsafe_names: bool = False,
) -> dict:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    bundle_name = manifest.get("bundle_name") or out_zip.stem
    readme_filename = manifest.get("readme_filename", "0、材料清单与把关说明.txt")
    readme_lines = list(manifest.get("readme_lines", []))
    groups = manifest.get("groups", [])
    if not groups:
        raise ValueError("manifest must contain at least one group")

    resolved_base = base_dir.expanduser().resolve()
    if not resolved_base.is_dir():
        raise ValueError(f"base_dir does not exist: {resolved_base}")

    entries_summary: list[dict] = []
    index_lines: list[str] = [
        f"{bundle_name}",
        "=" * 64,
    ]
    if readme_lines:
        index_lines.extend(readme_lines)
        index_lines.append("")

    index_lines.append("【本包目录结构】")

    with tempfile.TemporaryDirectory(prefix="visa_pack_") as tmp:
        stage_root = Path(tmp) / bundle_name
        stage_root.mkdir(parents=True, exist_ok=True)

        for g_idx, group in enumerate(groups, start=1):
            g_title = f"{g_idx}、{group['title']}"
            g_dir = stage_root / g_title
            g_dir.mkdir(parents=True, exist_ok=True)
            index_lines.append(f"\n{g_title}")

            for f_idx, f_spec in enumerate(group.get("files", []), start=1):
                src_rel = f_spec["src"]
                blocked = None if allow_unsafe_names else is_blocked_source(src_rel)
                if blocked:
                    raise ValueError(
                        f"Refusing to pack potentially private/draft source '{src_rel}' "
                        f"(matched blocked token '{blocked}')."
                    )
                src_path = (resolved_base / src_rel).resolve()
                if not src_path.is_file():
                    raise FileNotFoundError(f"Missing source file: {src_path}")

                dst_name = f"{f_idx}、{f_spec.get('name') or src_path.name}"
                dst_path = g_dir / dst_name
                shutil.copy2(src_path, dst_path)

                check_res = check_uploads.inspect_file(
                    dst_path,
                    allowed=allowed_ext,
                    max_bytes=max_bytes,
                    display_name=f"{g_title}/{dst_name}",
                )
                if check_res["errors"]:
                    raise ValueError(
                        f"Preflight failed for {g_title}/{dst_name}: {check_res['errors']}"
                    )
                entries_summary.append(check_res)
                index_lines.append(
                    f"  {dst_name}  ({check_res['bytes']:,} bytes, sha256:{check_res['sha256'][:10]})"
                )

        readme_path = stage_root / readme_filename
        readme_path.write_text("\n".join(index_lines) + "\n", encoding="utf-8")

        out_resolved = out_zip.expanduser().resolve()
        out_resolved.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(out_resolved, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            for item_path in sorted(stage_root.rglob("*")):
                if item_path.is_file() and item_path.name not in {".DS_Store", "Thumbs.db"}:
                    arcname = str(item_path.relative_to(Path(tmp)))
                    zf.write(item_path, arcname)

    zip_bytes = out_resolved.stat().st_size
    zip_sha = hashlib.sha256(out_resolved.read_bytes()).hexdigest()
    return {
        "status": "packed_successfully",
        "zip_path": str(out_resolved),
        "zip_bytes": zip_bytes,
        "zip_sha256": zip_sha,
        "document_count": len(entries_summary),
        "readme_included": readme_filename,
        "files": entries_summary,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="path to JSON delivery manifest")
    parser.add_argument("--base-dir", type=Path, required=True, help="root directory of local case files")
    parser.add_argument("--out", type=Path, required=True, help="destination .zip path")
    parser.add_argument(
        "--max-bytes",
        type=check_uploads.positive_integer,
        default=4_000_000,
        help="inclusive per-file byte limit (default: 4000000)",
    )
    parser.add_argument(
        "--allowed-ext",
        default=".pdf,.jpg,.jpeg,.png,.doc,.docx,.tiff",
        help="comma-separated allowed extensions for agency delivery packages",
    )
    parser.add_argument(
        "--allow-unsafe-names",
        action="store_true",
        help="disable blocked filename safety filter (use with caution)",
    )
    args = parser.parse_args()

    allowed = {ext.strip().lower() for ext in args.allowed_ext.split(",") if ext.strip()}
    try:
        result = build_delivery_zip(
            manifest_path=args.manifest.expanduser().resolve(),
            base_dir=args.base_dir,
            out_zip=args.out,
            max_bytes=args.max_bytes,
            allowed_ext=allowed,
            allow_unsafe_names=args.allow_unsafe_names,
        )
    except Exception as exc:
        sys.stderr.write(f"ERROR: {exc}\n")
        return 1

    sys.stdout.write(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
