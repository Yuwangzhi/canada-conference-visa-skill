# Canada Conference & Visitor Visa Skill (`canada-conference-visa`)

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="License: MIT"></a>
  <a href="https://github.com/Yuwangzhi/canada-conference-visa-skill/releases"><img src="https://img.shields.io/badge/Release-v1.2.0-brightgreen.svg" alt="Release v1.2.0"></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB.svg" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/Agents-Antigravity%20%7C%20Codex%20%7C%20Claude%20Code-7C3AED.svg" alt="Compatible Agents">
  <img src="https://img.shields.io/badge/Mode-DIY%20%26%20Agency-0F766E.svg" alt="DIY and Agency">
</p>

<p align="center">
  <a href="README.md">中文文档 (README.md)</a> · <b>English README</b> · <a href="https://github.com/Yuwangzhi/canada-conference-visa-skill/releases">Releases</a>
</p>

An AI Agent Skill (`SKILL.md` format for Antigravity, Codex, and Claude Code) for graduate students and researchers traveling from mainland China to international academic conferences in Canada (AAAI, NeurIPS, ICML, ACL, etc.) and applying for a Canadian Visitor Visa (TRV). Supports both DIY self-filing and agency-assisted verification workflows.

This repository provides structured process references, 11 bilingual document/communication templates, and 3 Python CLI utilities for file preflight checking, numbered ZIP packaging, and PII scanning.

---

## Workflow Overview

```mermaid
flowchart LR
    A["1. Registration & LOI<br/>Invoice + QR Email + LOI Check"] --> B["2. Hotel & Planned Flights<br/>Refundable Solo Hotel + No US Transit"]
    B --> C["3. Document Preparation<br/>Funding Split + 16 Checkpoints"]
    C --> D["4. Preflight & Packaging<br/>check_uploads + pack_delivery"]
    D --> E{"5. Filing Mode"}
    E -->|DIY| F["GCKey + IMM 5257<br/>1a=Other, 1b=Event Code<br/>Adobe Validate"]
    E -->|Agency| G["5 Pre-Filing Requirements<br/>6-Point Pre-Submit Audit"]
    F --> H["6. Submission & VAN/UCI<br/>3 Official PDFs + VAN Form + UCI Log"]
    G --> H
    H --> I["7. VFS Biometrics<br/>Single-Sided Print Pack + Consent Forms"]
    I --> J["8. PPR & University Closeout<br/>Passport Stamping + Approval & Reimbursement"]
```

| Phase | Main Tasks | Key Files | Checkpoints |
| :---: | :--- | :--- | :--- |
| **1** | Conference registration & LOI | Paid Invoice PDF, full confirmation email PDF (with loaded QR code), Visa Invitation Letter | Distinguish registration email from LOI; check name against passport MRZ, hotel address/postal code, dates, Special Event Code, and CBSA file number |
| **2** | Hotel & planned flights | Refundable single-guest hotel confirmation, unbooked planned flight details screenshot | Avoid US transit without a US visa; align departure date, Canadian entry date, and hotel check-in; mark `Paid`, `Reserved (Free Cancellation)`, and `Planned` accurately |
| **3** | Personal & funding documents | Flatbed color PDFs, bank e-statements, fixed deposit cert, advisor funding letter, bilingual income/transcript records | Separate academic travel support from supplementary funds; do not double-count redeemed funds moved into deposits; align payroll records with licenses and forms; keep photos within 6 months |
| **4** | Local preflight & packaging | JSON preflight report, `1、xxx` numbered delivery ZIP | Keep files `<= 4,000,000` bytes, check PDF password/rotation/scanner metadata, and exclude recovery codes and grant card notes |
| **5** | Form filling & final audit | Dynamic XFA forms (`IMM 5257` / `5645` / `0104`), merged PDFs, signed English Letter of Explanation | Follow the designated portal (e.g., GCKey + `IMM 5257` + event code); pass all 6 pre-submission checks before payment |
| **6** | Submission proofs & VAN | `IMM 5739` confirmation, `Official Receipt`, `BIL (IMM 5756)`, VAN form & confirmation screenshots | Submit VAN to conference organizers and archive both screenshots; store permanent `UCI` in local profile; confirm physical passport location |
| **7** | VFS biometrics | VFS appointment letter & consent PDF, single-sided print pack, biometric barcode receipt photo | Book an early weekday slot (processing begins after biometrics); match VFS `IRCC No.` with BIL p.2; print single-sided and hand-fill 4 required spots |
| **8** | Stamping & university closeout | Visa-stamped passport, flight tickets & boarding passes, travel insurance, university approval, 7-day return log | Buy non-refundable tickets only after stamping; get university approval before school holidays; file foreign-carrier notice after approval if required; complete return registration within 7 days |

---

## Common Issues & Checkpoints (16 Items)

### A. Portal, Codes & Forms
1. **Conference-Designated Portal & Four Codes**: Read the conference's IRCC Registered Event Info-Letter first. Registered events often specify IRCC Secure Account (GCKey) + `IMM 5257` (`1a=Other`, `1b=Special Event Code`) instead of the IRCC Portal. Keep `Special Event Code`, `Personal Reference Code`, `VAN`, and permanent `UCI` separate.
2. **Dynamic XFA Validation**: Open `IMM 5257` in desktop Adobe Acrobat Reader, run `Validate` to generate barcodes, and save without flattening into a static scanned PDF.
3. **Current vs Previous Passport Scanning**: Pull the 10-year entry/exit record first. Scan only non-blank pages of the current passport (bio page, observations page referencing prior passport, and visa/stamp pages).

### B. Student Documents & Funding
4. **Hukou Transfer Slips vs Electronic Hukou Certificates**: Transfer slips expire after settlement and do not replace collective hukou pages. Check whether municipal electronic red-stamped hukou PDFs are accepted before borrowing paper cards.
5. **Outdated Paper Household Registers**: Paper registers often lag behind current facts (address, move-out, name, occupation, education, or marital-status changes). Enter current legal status on all official forms and add a brief factual note in the Letter of Explanation if needed.
6. **Bilingual Employment/Income Certificate Proofreading**: Read both Chinese and English pages to verify names, currency, start dates, and purpose wording (especially ensuring non-accompanying sponsors are not described as applicants).
7. **4-Way Consistency for Additional Institutional Payroll**: If bank statements show institutional payroll beyond university stipends (e.g., internship or part-time pay), align bank counterparty, organization license/proof, 1-page bilingual income certificate, and form activity history.
8. **Multi-Source Funding & Ownership Proofs**: Keep advisor letters concise and focused on academic travel without internal grant card numbers. Prefer formal ownership registrations (real-estate or vehicle ownership certificates) over driving licenses. Trace redeemed funds moved to fixed deposits as a single converted sum.
9. **Official Bilingual Transcripts & Grading Scale**: Official stamped Chinese/English transcripts (often printing the supervisor's name) corroborate both supervisor ties and enrollment status.
10. **Flatbed Scans & Photo Recency**: Prefer flatbed color PDFs preserving red seals. Use a recent photo taken within 6 months without AI retouching or reusing older ID photos.
11. **Single-Round Confirmation**: After sending the initial pre-audit package, consolidate open questions (photo recency, asset sufficiency, birthplace format) into 3–4 yes/no items for one confirmation round.
12. **Local Non-Git Personal Archive**: Keep reusable documents (profile Markdown/JSON, flatbed scans, 50×70mm photos, transparent signatures, and permanent `UCI`) in a local non-Git directory for future trips.

### C. Pre-Submission Audit, Biometrics & University Procedures
13. **Agency Red Lines & Phased Delivery**: Place official conference/IRCC guides in group `1`, send an initial numbered pre-audit ZIP, verify all forms before payment, and collect all submission receipts on filing day.
14. **6 Pre-Submission Checks**:
    - Upload original dynamic XFA forms rather than static preview copies;
    - Verify decimal byte counts (`<= 4,000,000 B`, target `<= 3.8 MB`), noting that `3.90 MiB` in binary equals `4.09 MB` decimal and single-page edits can increase file size;
    - Check `IMM 5257` `Field of study` (actual major, not degree level), 10-year continuous history, and re-run `Validate` after edits;
    - Compare every translated number, date, count, and verification code digit-for-digit against the Chinese original to catch template leftovers;
    - Fix any 90° sideways scanned pages and remove untranslated Chinese flight-app screenshots;
    - Place a signed 1-page English Letter of Explanation at page 1 of `Client Information`.
15. **Post-Submission Proofs & VFS Biometrics Pack**:
    - Verify `IMM 5739`, `Official Receipt`, and `BIL (IMM 5756)`; file the VAN form with double-screenshot proof; log permanent `UCI`; confirm physical passport availability and keep fixed deposits unfrozen during the freeze period;
    - Print single-sided (~11 pages): **BIL** (3 pp, blank) + **VFS Appointment Letter & Dual Consent Forms** (7 pp, hand-fill 4 spots dated to the appointment day, leave agent/reference-number/under-18 sections blank) + **1-page passport bio-data copy**;
    - Bring original passport, original national ID, and printed pages; arrive 5–10 min early (within 15 min); skip optional VIP services; leave with passport, ID, and white biometric receipt slip (photograph immediately).
16. **Chinese University Outbound Approval & Reimbursement**: Enter Beijing-time China border exit/entry stamp dates (return flights from North America usually land `+1` day in China); attach a Chinese LOI translation; file foreign-carrier notice after formal approval if flying foreign first/last legs; verify hotel rate against institutional USD caps; secure approval before school holidays; buy travel accident insurance; complete post-return system registration within 7 days.

---

## CLI Utilities

Requires Python 3.10+ (run with `uv run` to avoid global package changes):

| Script | Purpose | Exit Codes |
| :--- | :--- | :--- |
| `scripts/check_uploads.py` | Read-only preflight: decimal MB & binary MiB reporting, extension allowlist, SHA-256, PDF headers/encryption/XFA (actionable `cryptography` notice for AES XFA), `/Rotate` & mixed-orientation flags, mobile scanner metadata, image resolution | `0` clean · `1` error · `2` incomplete |
| `scripts/pack_delivery.py` | Builds `1、xxx` numbered ZIPs from JSON manifests, runs preflight checks, excludes `.DS_Store`, and blocks private filenames (`GCKey`, `recovery`, grant card notes, raw phone backups) | `0` ok · `1` error/blocked |
| `scripts/audit_pii.py` | Scans text, PDF text/metadata, and ZIP archives for checksum-verified Chinese IDs, passports/permits, phone numbers, bank accounts, IRCC `VAN`/`UCI`/`Receipt`/`IRCC No.`, VFS appointment refs (`CNXX...`), non-allowlisted emails, and custom blocklists | `0` clean · `1` findings · `2` uninspected binaries |

```bash
# 1. Read-only preflight check
uv run --with pypdf --with cryptography --with pillow python3 \
  skills/canada-conference-visa/scripts/check_uploads.py \
  /path/to/your-visa-folder --max-bytes 4000000 --recursive \
  --json-out /path/to/local-check.json

# 2. Build numbered delivery ZIP
uv run --with pypdf --with cryptography --with pillow python3 \
  skills/canada-conference-visa/scripts/pack_delivery.py \
  /path/to/your-manifest.json --base-dir /path/to/your-case-folder \
  --out /path/to/delivery.zip --max-bytes 4000000

# 3. Audit a public directory before pushing
uv run --with pypdf python3 \
  skills/canada-conference-visa/scripts/audit_pii.py \
  /path/to/public-repo --extra-terms-file /path/to/my-private-blocklist.txt

# 4. Run unit tests
uv run --with pypdf --with cryptography --with pillow python3 -m unittest discover -s tests -v
```

---

## Install & Update

### macOS / Linux

```bash
git clone https://github.com/Yuwangzhi/canada-conference-visa-skill.git \
  ~/.codex/skill-repos/canada-conference-visa-skill

mkdir -p ~/.agents/skills ~/.codex/skills ~/.claude/skills
ln -sfn ~/.codex/skill-repos/canada-conference-visa-skill/skills/canada-conference-visa \
  ~/.agents/skills/canada-conference-visa
ln -sfn ~/.agents/skills/canada-conference-visa ~/.codex/skills/canada-conference-visa
ln -sfn ~/.agents/skills/canada-conference-visa ~/.claude/skills/canada-conference-visa
```

### Windows (PowerShell, no admin privileges required)

```powershell
git clone https://github.com/Yuwangzhi/canada-conference-visa-skill.git `
  "$env:USERPROFILE\.codex\skill-repos\canada-conference-visa-skill"

$src = "$env:USERPROFILE\.codex\skill-repos\canada-conference-visa-skill\skills\canada-conference-visa"
foreach ($root in @("$env:USERPROFILE\.agents\skills", "$env:USERPROFILE\.codex\skills", "$env:USERPROFILE\.claude\skills")) {
    New-Item -ItemType Directory -Force -Path $root | Out-Null
    $dst = Join-Path $root "canada-conference-visa"
    if (Test-Path $dst) { cmd /c rmdir "$dst" }
    New-Item -ItemType Junction -Path $dst -Target $src | Out-Null
}
```

Offline packages are available in [Releases](https://github.com/Yuwangzhi/canada-conference-visa-skill/releases). Run `git pull` inside the cloned repository to update.

---

## Changelog

- **`v1.2.0` (2026-12-11)**:
  - Added 6-point pre-submission final audit, post-submission 3-PDF & permanent UCI logging, VFS single-sided print pack & 4-spot consent guide, and Chinese university dual-timezone approval & 7-day return log.
  - Added Templates 10–11 (final-package feedback & VFS appointment booking).
  - Updated `check_uploads.py` (decimal MB / binary MiB reporting, AES XFA dependency notice) and `audit_pii.py` (VFS appointment refs, IRCC receipts, 13-digit IRCC numbers) with unit tests.
  - Rewrote bilingual READMEs with phase table, 16 checkpoints, CLI options, and usage examples.

---

> Official reference baseline: `2026-12-11` (`[S01]`–`[S17]` in `references/guide-core.zh-CN.md`). Store personal application files in a local non-Git directory.
