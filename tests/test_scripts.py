import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from PIL import Image
from pypdf import PdfWriter

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "skills" / "canada-conference-visa" / "scripts"
CHECK_SCRIPT = SCRIPTS_DIR / "check_uploads.py"
PACK_SCRIPT = SCRIPTS_DIR / "pack_delivery.py"
AUDIT_SCRIPT = SCRIPTS_DIR / "audit_pii.py"


def make_pdf(
    path: Path,
    pages: int = 1,
    metadata: dict | None = None,
    password: str | None = None,
    owner_only: bool = False,
) -> None:
    writer = PdfWriter()
    for _ in range(pages):
        writer.add_blank_page(width=595, height=842)
    if metadata:
        writer.add_metadata(metadata)
    if owner_only:
        writer.encrypt(user_password="", owner_password="owner_only_secret")
    elif password:
        writer.encrypt(user_password=password, owner_password=password)
    with path.open("wb") as fh:
        writer.write(fh)


def make_image(path: Path, size: tuple[int, int] = (600, 800)) -> None:
    img = Image.new("RGB", size, color=(255, 255, 255))
    img.save(path)


class TestCheckUploads(unittest.TestCase):
    def test_valid_pdf_and_image_recursive(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sub = root / "nested"
            sub.mkdir()
            make_pdf(root / "enrollment.pdf", pages=1, owner_only=True)
            make_pdf(
                sub / "cam_id.pdf",
                pages=1,
                metadata={"/Producer": "intsig.com pdf producer", "/Author": "camscanner"},
            )
            make_image(sub / "photo.jpg", size=(600, 800))
            (root / ".DS_Store").write_bytes(b"junk")
            (root / "notes.md").write_text("local memo", encoding="utf-8")

            proc = subprocess.run(
                [sys.executable, str(CHECK_SCRIPT), str(root), "--max-bytes", "4000000", "--recursive"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
            data = json.loads(proc.stdout)
            self.assertEqual(data["technical_check_status"], "no_detected_technical_errors")
            self.assertEqual(data["file_count"], 3)
            by_name = {f["filename"]: f for f in data["files"]}
            self.assertTrue(by_name["enrollment.pdf"]["encrypted"])
            self.assertTrue(by_name["enrollment.pdf"]["opens_without_password"])
            self.assertTrue(by_name["nested/cam_id.pdf"].get("mobile_scanner_metadata_detected"))
            self.assertEqual(by_name["nested/photo.jpg"]["image_width"], 600)
            self.assertEqual(by_name["nested/photo.jpg"]["image_height"], 800)
            self.assertIn("size_mb_decimal", by_name["enrollment.pdf"])
            self.assertIn("size_mib_binary", by_name["enrollment.pdf"])

    def test_password_protected_and_oversized_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_pdf(root / "locked.pdf", password="secret")
            (root / "huge.jpg").write_bytes(b"\xff\xd8\xff" + b"0" * 2048)
            proc = subprocess.run(
                [sys.executable, str(CHECK_SCRIPT), str(root), "--max-bytes", "500"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(proc.returncode, 1)
            data = json.loads(proc.stdout)
            by_name = {f["filename"]: f for f in data["files"]}
            self.assertIn("pdf_open_password_required", by_name["locked.pdf"]["errors"])
            self.assertIn("exceeds_supplied_size_limit", by_name["huge.jpg"]["errors"])

    def test_incomplete_without_max_bytes_or_with_uninspected_subdir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "sub").mkdir()
            make_pdf(root / "ok.pdf")
            proc = subprocess.run(
                [sys.executable, str(CHECK_SCRIPT), str(root)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(proc.returncode, 2)
            data = json.loads(proc.stdout)
            self.assertIn("actual_account_size_limit_not_supplied", data["incomplete_checks"])
            self.assertIn("subdirectories_not_inspected", data["incomplete_checks"])

    def test_detects_rotated_and_mixed_orientation_pdf_notes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            writer = PdfWriter()
            p1 = writer.add_blank_page(width=595, height=842)
            p2 = writer.add_blank_page(width=595, height=842)
            p2.rotate(90)
            out_pdf = root / "sideways_scan.pdf"
            with out_pdf.open("wb") as fh:
                writer.write(fh)

            proc = subprocess.run(
                [sys.executable, str(CHECK_SCRIPT), str(root), "--max-bytes", "4000000"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
            data = json.loads(proc.stdout)
            entry = data["files"][0]
            self.assertEqual(entry.get("rotated_pages"), [2])
            self.assertTrue(entry.get("mixed_page_orientations"))
            self.assertTrue(any("/Rotate" in n for n in entry.get("review_notes", [])))


class TestPackDelivery(unittest.TestCase):
    def test_numbered_zip_and_private_blocker(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "case"
            (base / "docs").mkdir(parents=True)
            make_pdf(base / "docs" / "a.pdf")
            make_image(base / "docs" / "b.jpg", size=(500, 500))
            make_pdf(base / "docs" / "GCKey_2FA_Recovery_Codes.pdf")

            manifest = {
                "bundle_name": "Sample_Pack",
                "groups": [
                    {
                        "title": "必读指引",
                        "files": [{"src": "docs/a.pdf", "name": "官方说明.pdf"}],
                    },
                    {
                        "title": "本人材料",
                        "files": [{"src": "docs/b.jpg", "name": "行程参考.jpg"}],
                    },
                ],
            }
            mpath = Path(tmp) / "manifest.json"
            mpath.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
            out_zip = Path(tmp) / "out.zip"

            proc = subprocess.run(
                [sys.executable, str(PACK_SCRIPT), str(mpath), "--base-dir", str(base), "--out", str(out_zip)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
            with zipfile.ZipFile(out_zip, "r") as zf:
                names = zf.namelist()
            self.assertIn("Sample_Pack/0、材料清单与把关说明.txt", names)
            self.assertIn("Sample_Pack/1、必读指引/1、官方说明.pdf", names)
            self.assertIn("Sample_Pack/2、本人材料/1、行程参考.jpg", names)

            bad_manifest = {
                "bundle_name": "Bad_Pack",
                "groups": [{"title": "泄密测试", "files": [{"src": "docs/GCKey_2FA_Recovery_Codes.pdf"}]}],
            }
            bad_mpath = Path(tmp) / "bad_manifest.json"
            bad_mpath.write_text(json.dumps(bad_manifest, ensure_ascii=False), encoding="utf-8")
            proc_bad = subprocess.run(
                [sys.executable, str(PACK_SCRIPT), str(bad_mpath), "--base-dir", str(base), "--out", str(Path(tmp) / "bad.zip")],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(proc_bad.returncode, 1)
            self.assertIn("Refusing to pack", proc_bad.stderr)


class TestAuditPII(unittest.TestCase):
    def test_detects_spaced_phone_van_uci_pdf_and_zip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # Construct synthetic identifiers dynamically so test source itself stays clean
            fake_spaced_mobile = "139 " + "8765 " + "4321"
            fake_hyphen_mobile = "138-" + "2233-" + "4455"
            fake_van = "V" + "301234567"
            fake_uci_labeled = "UCI: " + "1234-" + "5678"
            fake_uci_10 = "12-" + "3456-" + "7890"
            fake_passport = "EA" + "9876543"
            fake_email = "applicant" + "@" + "private-mail.cn"
            fake_vfs = "CNXX" + "1029384756123" + "/1"
            fake_receipt = "H" + "102938475"
            fake_ircc_bio = "20000" + "12345678"
            fake_bio_id = "000111" + "20250102" + "081234"

            (root / "leak.md").write_text(
                "\n".join([
                    f"Phone1: {fake_spaced_mobile}",
                    f"Phone2: {fake_hyphen_mobile}",
                    f"VAN: {fake_van}",
                    f"{fake_uci_labeled}",
                    f"Client: {fake_uci_10}",
                    f"Passport: {fake_passport}",
                    f"Email: {fake_email}",
                    f"VFS Ref: {fake_vfs}",
                    f"Official Receipt: {fake_receipt}",
                    f"IRCC No.: {fake_ircc_bio}",
                    f"Biometric ID / ID biométrique: {fake_bio_id}",
                    "SecretName: AlphaSecret",
                ]),
                encoding="utf-8",
            )
            # PDF with PII in metadata
            make_pdf(root / "meta.pdf", metadata={"/Author": f"Owner {fake_email}"})
            # ZIP containing a text file with VAN
            with zipfile.ZipFile(root / "bundle.zip", "w") as zf:
                zf.writestr("inner/note.txt", f"Application {fake_van}\n")

            proc = subprocess.run(
                [sys.executable, str(AUDIT_SCRIPT), str(root), "--extra-term", "AlphaSecret"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(proc.returncode, 1)
            report = json.loads(proc.stdout)
            cats = {f["category"] for f in report["findings"]}
            files = {f["file"] for f in report["findings"]}
            self.assertIn("cn_mobile_number", cats)
            self.assertIn("ircc_application_number_van", cats)
            self.assertIn("ircc_uci_number", cats)
            self.assertIn("passport_number_pattern", cats)
            self.assertIn("email_address", cats)
            self.assertIn("vfs_appointment_reference", cats)
            self.assertIn("ircc_receipt_number", cats)
            self.assertIn("ircc_biometric_number", cats)
            self.assertIn("ircc_biometric_id", cats)
            self.assertIn("custom_blocklist_term", cats)
            self.assertTrue(any(f.startswith("meta.pdf#metadata") for f in files))
            self.assertTrue(any(f == "bundle.zip!/inner/note.txt" for f in files))

    def test_reports_uninspected_binary_as_incomplete(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_image(root / "scan.jpg", size=(400, 400))
            proc = subprocess.run(
                [sys.executable, str(AUDIT_SCRIPT), str(root)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(proc.returncode, 2)
            report = json.loads(proc.stdout)
            self.assertEqual(report["status"], "incomplete")
            self.assertEqual(report["uninspected_count"], 1)

    def test_public_repo_is_clean(self) -> None:
        repo_proc = subprocess.run(
            [sys.executable, str(AUDIT_SCRIPT), str(REPO_ROOT)],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(repo_proc.returncode, 0, f"Repository PII audit failed:\n{repo_proc.stdout}")


if __name__ == "__main__":
    unittest.main()
