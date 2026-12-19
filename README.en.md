<div align="center">

# Canada Conference & Visitor Visa Skill

**End-to-end Agent Skill for academic conference travel and Canadian Visitor Visa (TRV) workflows**

<p>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-2563EB?style=flat-square" alt="License: MIT"></a>
  <a href="https://github.com/Yuwangzhi/canada-conference-visa-skill/releases"><img src="https://img.shields.io/badge/Release-v1.3.0-059669?style=flat-square" alt="Release v1.3.0"></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/Format-SKILL.md-4F46E5?style=flat-square" alt="SKILL.md Format">
  <img src="https://img.shields.io/badge/Agents-Antigravity%20%7C%20Codex%20%7C%20Claude%20Code-1F2937?style=flat-square" alt="Compatible Agents">
  <img src="https://img.shields.io/badge/Mode-DIY%20%26%20Agency-0F766E?style=flat-square" alt="DIY and Agency">
</p>

<p>
  <a href="README.md">简体中文</a> · <b>English</b> · <a href="https://github.com/Yuwangzhi/canada-conference-visa-skill/releases">Releases</a>
</p>

<p>
  <a href="#workflow-overview">Workflow</a> ·
  <a href="#core-process-notes">Process Notes</a> ·
  <a href="#pre-submission-check--biometrics">Audit & Biometrics</a> ·
  <a href="#cli-utilities">CLI Tools</a> ·
  <a href="#install--update">Install</a>
</p>

</div>

---

Designed for graduate students and researchers traveling from mainland China to international academic conferences in Canada (AAAI, NeurIPS, ICML, ACL, etc.). Covers conference registration, Canadian Visitor Visa (TRV) filing, VFS biometrics, passport stamping, and Chinese university outbound approval and reimbursement. Supports both **DIY self-filing** and **agency-assisted verification** in Antigravity, Codex, and Claude Code.

| Component | Contents | Path |
| :--- | :--- | :--- |
| **References** | IRCC portal & form rules `[S01]`–`[S17]`, conference logistics, 16 process checkpoints | [SKILL.md](skills/canada-conference-visa/SKILL.md) · [references/](skills/canada-conference-visa/references/) |
| **Templates & Assets** | 11 bilingual letter/message templates, case-facts sheet, full-process checklist | [templates.zh-CN.md](skills/canada-conference-visa/references/templates.zh-CN.md) · [assets/](skills/canada-conference-visa/assets/) |
| **CLI Scripts** | Read-only upload preflight, numbered delivery ZIP packager, PII scanner | [scripts/](skills/canada-conference-visa/scripts/) · [tests/](tests/test_scripts.py) |

---

## Workflow Overview

```mermaid
flowchart TB
    subgraph S1["Phase 1: Conference Prep & Documents"]
        direction LR
        A["01 Registration & LOI<br/>Invoice · QR Email · LOI Check"] --> B["02 Hotel & Planned Flights<br/>Refundable Solo Hotel · No US Transit"]
        B --> C["03 Documents & Funding<br/>Funding Split · Flatbed Scans"]
        C --> D["04 Preflight & Packaging<br/>check_uploads · pack_delivery"]
    end

    subgraph S2["Phase 2: Filing, Biometrics & Closeout"]
        direction LR
        E{"05 Filing Mode"} -->|DIY| F["GCKey + IMM 5257<br/>1a=Other, 1b=Event Code<br/>Desktop Adobe Validate"]
        E -->|Agency| G["5 Pre-Filing Requirements<br/>6-Point Pre-Submit Check"]
        F --> H["06 Receipts & VAN<br/>3 Official PDFs · VAN Form · UCI Log"]
        G --> H
        H --> I["07 VFS Biometrics<br/>Single-Sided Pack · Keep Returns"]
        I --> J["08 PPR & University Closeout<br/>Stamping · Approval · 7-Day Return Log"]
    end

    D --> E
```

### 8-Phase Summary

| Phase | Main Tasks | Key Files | Checkpoints |
| :---: | :--- | :--- | :--- |
| **`01`** | Registration & LOI | Paid Invoice PDF, full confirmation email PDF (with QR code), Visa Invitation Letter | Separate registration email from LOI; verify passport MRZ name, hotel address/postal code, dates, and event code |
| **`02`** | Hotel & planned flights | Refundable single-guest hotel confirmation, unbooked planned flight details | Avoid US transit without a US visa; align departure, Canadian entry, and hotel check-in dates; label `Paid` / `Reserved` / `Planned` accurately |
| **`03`** | Personal & funding files | Flatbed color PDFs, bank e-statements, fixed deposit cert, advisor letter, transcripts/income proofs | Separate academic travel funding from supplementary assets; avoid double-counting transferred funds; use a photo taken within 6 months |
| **`04`** | Preflight & packaging | JSON preflight report, `1、xxx` numbered delivery ZIP | Keep files `<= 4,000,000 B`, verify no open-password lock, flag rotated pages/scanner metadata, block private filenames |
| **`05`** | Form filling & final check | Dynamic XFA forms (`IMM 5257` / `5645` / `0104`), merged PDFs, signed English Letter of Explanation | Use the conference-designated portal (e.g., GCKey + `IMM 5257` + event code); pass all 6 pre-submission checks before payment |
| **`06`** | Receipts & VAN reporting | `IMM 5739`, `Official Receipt`, `BIL (IMM 5756)`, VAN form & confirmation screenshots | Submit VAN promptly after filing (no need to wait for approval); record permanent `UCI`; verify physical passport availability |
| **`07`** | VFS biometrics | VFS appointment letter & consent PDF, single-sided print pack, biometric barcode receipt photo | Book an early weekday slot; match `IRCC No.` with BIL p.2; keep returned white biometric slip and uncollected consent pages for PPR |
| **`08`** | Processing, PPR & reimbursement | Visa-stamped passport, tickets & boarding passes, travel insurance, university approval, 7-day return log | Follow up around 3–4 weeks post-biometrics; buy non-refundable flights after stamping; obtain university approval before holidays; register return within 7 days |

---

## Core Process Notes

### Portal, Codes & Purpose Consistency
- **Conference-Designated Portal**: Read the conference's IRCC Registered Event Info-Letter first. Registered events commonly specify **IRCC Secure Account (GCKey)** + `IMM 5257` (`1a=Other`, `1b=Special Event Code`) instead of the IRCC Portal.
- **Four Distinct Codes**: Keep `Special Event Code`, `Personal Reference Code`, `VAN` (Application Number), and permanent `UCI` separate.
- **Truthful Purpose Alignment**: Applicants who request a conference LOI and must submit a VAN should declare conference attendance truthfully through the conference channel rather than combining a pure-tourism application with a conference VAN. Attendees holding a valid Canadian multi-entry visa without requesting an LOI do not need to file a VAN.
- **Dynamic XFA Validation**: Open `IMM 5257` in desktop Adobe Acrobat Reader, run `Validate` to generate barcodes, and save without flattening to a static scan.

### Student Documents & Multi-Source Funding
- **Passport & Household Records**: Pull the 10-year entry/exit record first and scan only non-blank pages of the current passport (bio page, observations page, and visa/stamp pages). Check whether municipal electronic red-stamped hukou PDFs are accepted. If a paper household register lags behind current facts (address, move-out, occupation, education, or personal status), enter current legal facts on all official forms and add a brief factual note in the Letter of Explanation.
- **Funding Allocation & Consistency**: Keep advisor funding letters concise and focused on academic travel without internal grant card numbers. Use personal savings, formal ownership registrations, and sponsor income/deposits as supplementary support without double-counting converted or transferred funds. If bank statements show external institutional payroll, align bank counterparty, organization proof/license, bilingual income certificate, and form history.
- **Scans, Photos & Reusable Local Archive**: Prefer flatbed color PDFs preserving red seals and a recent photo taken within 6 months without AI retouching. Maintain reusable documents (profile Markdown/JSON, flatbed scans, 50×70mm photos, transparent signature, permanent `UCI`, and 10-year `Biometric ID`) in a local non-Git directory.

### Post-Submission, VFS Biometrics & University Procedures
- **VAN Timing**: Submit the VAN form promptly after visa filing (before the conference deadline) without waiting for visa approval, and archive both the review screen and confirmation screen.
- **Keeping VFS Returned Items**: VFS does not retain the passport during biometrics. Keep the returned **original passport, national ID, white biometric barcode slip (`Biometric ID`, valid 10 years — do not cover the photo or MRZ), and any uncollected signed service consent pages** in your visa folder for subsequent PPR passport stamping.
- **Processing & University Approval**: IRCC processing starts after biometrics (typically several weeks; set a 3–4 week check-in reminder, followed by ~1 week for PPR stamping). For Chinese university outbound approval, enter China border exit/entry dates in Beijing time, upload both English and Chinese LOI copies, monitor approval logs and follow up if stalled > 5–7 working days before school holidays, file foreign-carrier notice after formal approval if required, buy travel accident insurance, and complete return registration within 7 days.

---

## Pre-Submission Check & Biometrics

### 6-Point Pre-Submission Audit

| # | Check Item | Common Issue | Action |
| :---: | :--- | :--- | :--- |
| `1` | **Dynamic XFA vs Preview** | Bundle includes both dynamic `imm5257e.pdf` and a static preview copy | Upload only the original dynamic XFA file with barcodes |
| `2` | **Decimal Byte Count** | Binary `3.90 MiB` equals `4.09 MB` decimal (`> 4,000,000 B`); page edits can increase size | Verify with `check_uploads.py --max-bytes 4000000`; target `<= 3.8 MB` |
| `3` | **`IMM 5257` Re-Validation** | `Field of study` lists degree level instead of major; gaps in 10-year history | Complete full major name and 10-year timeline, then re-run `Validate` in desktop Adobe Reader |
| `4` | **Digit-by-Digit Translation Check** | Template leftovers (verification codes/URLs) or misread dates/amounts | Compare every number, date, and amount against the Chinese original |
| `5` | **Orientation & Stray Screenshots** | Pages rotated 90°; untranslated Chinese flight-app screenshots inside merged PDFs | Check `/Rotate`, orient upright, and remove untranslated screenshots |
| `6` | **English Letter of Explanation** | Funding split, unbooked flights, or record notes scattered across attachments | Place a signed 1-page English `Letter of Explanation` at page 1 of `Client Information` |

<details>
<summary><b>Expand: VFS Biometrics Single-Sided Print Pack, 4-Spot Handwriting & Returned Items</b></summary>

<br>

After receiving the BIL, book an early weekday VFS slot and confirm name, appointment reference, date/time, type (`Biometrics only`), and `IRCC No.` (matching BIL page 2).

**Bring 5 items (print single-sided, B&W or color, typically 11 pages total)**
1. **Original passport** (returned onsite after verification)
2. **Original national ID**
3. **1 copy of the passport bio-data page**
4. **Full BIL printout** (typically 3 pages, leave blank)
5. **Full VFS Appointment Letter + Service Consent + PIPL Consent printout** (typically 7 pages; hand-fill 4 spots dated to the appointment day, leaving agent/reference-number/under-18 sections blank):
   - **Service Consent (p.3 bottom + p.4 top)**: Printed name, current address, mobile, email, signature, appointment date, signed at (`City, China`).
   - **Biometrics Choice (p.5 top)**: Fill only the "choose to provide biometrics" block with name, signature, and appointment date.
   - **PIPL Confirmation (p.6)**: Tick `□ Yes` on both checkboxes.
   - **PIPL Signature (p.7 top)**: Tick `□ Agree`, sign and date; leave application reference and under-18 sections blank.

**Onsite & Take-Home Retention**
- Arrive **5–10 minutes early (no more than 15 minutes)**; optional VIP lounge services do not affect IRCC processing.
- Keep all returned items together in your visa folder: **passport, national ID, white biometric barcode slip, and any uncollected signed service consent pages** (needed later for PPR stamping). Photograph the barcode slip and log `Biometric ID` + 10-year expiry in your local archive.

</details>

---

## CLI Utilities

Requires Python 3.10+ (run with `uv run` without modifying global Python packages):

| Script | Purpose | Exit Codes |
| :--- | :--- | :--- |
| `scripts/check_uploads.py` | Read-only preflight: decimal MB & binary MiB reporting, extension allowlist, SHA-256, PDF headers/encryption/XFA (with `cryptography` hint for AES XFA), `/Rotate` flags, mobile scanner metadata, image resolution | `0` clean · `1` error · `2` incomplete |
| `scripts/pack_delivery.py` | Builds `1、xxx` numbered delivery ZIPs from JSON manifests, runs preflight checks, excludes `.DS_Store`, and blocks private filenames (`GCKey`, `recovery`, grant card notes, raw phone backups) | `0` ok · `1` error/blocked |
| `scripts/audit_pii.py` | Scans text, PDF text/metadata, and ZIP archives for checksum-verified Chinese IDs, passports/permits, phone numbers, bank accounts, IRCC `VAN`/`UCI`/`Receipt`/`IRCC No.`/`Biometric ID`, VFS refs (`CNXX...`), non-allowlisted emails, and custom blocklists | `0` clean · `1` findings · `2` uninspected binaries |

```bash
# 1. Read-only preflight check
uv run --with pypdf --with cryptography --with pillow python3 \
  skills/canada-conference-visa/scripts/check_uploads.py \
  /path/to/your-visa-folder --max-bytes 4000000 --recursive \
  --json-out /path/to/local-check.json

# 2. Build numbered delivery ZIP (agency/archive only, not for IRCC upload slots)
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

> Offline ZIP packages are available in [Releases](https://github.com/Yuwangzhi/canada-conference-visa-skill/releases). Run `git pull` inside the cloned repository to update.

---

## Changelog

- **`v1.3.0` (2026-12-19)**
  - Added purpose-consistency guidance (aligning conference LOI/VAN reporting with visa filing) and clarified immediate post-filing VAN submission timing.
  - Added VFS returned-items retention (white biometric barcode slip and uncollected service consent pages kept for PPR stamping), `Biometric ID` logging, post-biometrics follow-up rhythm, and university approval-log follow-up guidance.
  - Added 20-digit `Biometric ID` detection and unit test coverage to `audit_pii.py`.
  - Refreshed bilingual README structure and streamlined process documentation to pure, universal workflow guidance.

---

<p align="center">
  <sub>Official reference baseline: <code>2026-12-19</code> (sources <code>[S01]</code>–<code>[S17]</code> in <a href="skills/canada-conference-visa/references/guide-core.zh-CN.md">references/guide-core.zh-CN.md</a>) · Store personal application files in a local non-Git directory</sub>
</p>
