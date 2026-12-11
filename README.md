# Canada Conference & Visitor Visa Skill (`canada-conference-visa`)

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="License: MIT"></a>
  <a href="https://github.com/Yuwangzhi/canada-conference-visa-skill/releases"><img src="https://img.shields.io/badge/Release-v1.2.0-brightgreen.svg" alt="Release v1.2.0"></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB.svg" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/Agents-Antigravity%20%7C%20Codex%20%7C%20Claude%20Code-7C3AED.svg" alt="Compatible Agents">
  <img src="https://img.shields.io/badge/Mode-DIY%20%26%20Agency-0F766E.svg" alt="DIY and Agency">
</p>

<p align="center">
  <b>中文文档</b> · <a href="README.en.md">English README</a> · <a href="https://github.com/Yuwangzhi/canada-conference-visa-skill/releases">Releases</a>
</p>

面向中国大陆高校研究生与青年学者的赴加拿大国际学术会议（AAAI、NeurIPS、ICML、ACL 等）参会与加拿大短期访客签证（TRV）Agent Skill。支持 DIY 网签与中介代办核查两种模式，兼容 Antigravity、Codex、Claude Code 等支持 `SKILL.md` 规范的工具。

本仓库包含流程文档、中英文文书与沟通模板、以及 3 个用于本地文件检查、编号打包和隐私扫描的 Python 脚本。

---

## 目录

- [流程概览](#流程概览)
- [常见问题与核对要点](#常见问题与核对要点)
- [递交前检查与录指纹准备](#递交前检查与录指纹准备)
- [本地目录结构建议](#本地目录结构建议)
- [内置文书与沟通模板](#内置文书与沟通模板)
- [命令行工具](#命令行工具)
- [安装与更新](#安装与更新)
- [使用示例](#使用示例)
- [仓库结构与版本记录](#仓库结构与版本记录)

---

## 流程概览

```mermaid
flowchart LR
    A["1. 会议注册与邀请函<br/>发票 + 确认邮件 + 邀请函核对"] --> B["2. 酒店与拟订航班<br/>可退单人酒店 + 避美签转机"]
    B --> C["3. 材料收集与整理<br/>多源资金分工 + 16 项核对"]
    C --> D["4. 本地检查与打包<br/>check_uploads + pack_delivery"]
    D --> E{"5. 办理方式"}
    E -->|DIY 网签| F["GCKey + IMM 5257<br/>1a=Other, 1b=活动码<br/>Adobe Validate"]
    E -->|中介代办| G["前置确认 5 项要求<br/>递交前 6 项核对"]
    F --> H["6. 递交后收据与报备<br/>回执三件套 + VAN 回传 + UCI 归档"]
    G --> H
    H --> I["7. VFS 录指纹<br/>单面打印 + 同意书手写 + 回执留底"]
    I --> J["8. 贴签与校内手续<br/>PPR 贴签 + 出票买险 + 审批报销"]
```

| 阶段 | 主要任务 | 产出文件 | 核对要点 |
| :---: | :--- | :--- | :--- |
| **1** | 会议注册与邀请函 | 注册发票 PDF、加载图片后打印的确认邮件 PDF（含二维码）、官方签证邀请函 PDF | 区分注册确认邮件与签证邀请函；对照护照 MRZ 核对邀请函姓名、酒店地址与邮编、起止日期、Special Event Code 与 CBSA 备案号 |
| **2** | 酒店与拟订航班 | 可免费取消单人酒店确认单、未出票拟订航班详情截图 | 无美签不选美国转机；核对起飞日、入境加拿大日与酒店入住日；如实标注 `Paid`、`Reserved (Free Cancellation)`、`Planned` |
| **3** | 个人与资助材料 | 平板彩扫证件 PDF、银行电子流水、定存证明、导师资助信、双语收入或成绩证明 | 区分核心学术差旅资助与补充财务担保，理财赎回转定期不重复相加；机构发薪流水与证明、执照、表格保持一致；证件照为近 6 个月内拍摄 |
| **4** | 本地检查与打包 | 检查报告 JSON、`1、xxx` 编号交付 ZIP | 单文件不超过 `4,000,000` 字节、PDF 无打开密码、检查页面旋转与手机扫描元数据、拦截账号恢复码与经费卡号文件 |
| **5** | 填表与递交前核对 | 动态 XFA 表单（`IMM 5257` / `5645` / `0104`）、合并证明 PDF、签字英文解释信 | 按会议说明走对应通道（如 GCKey + `IMM 5257` + 活动码）；完成递交前 6 项检查后再缴费提交 |
| **6** | 递交回执与 VAN 报备 | `Submission Confirmation (IMM 5739)`、`Official Receipt`、`BIL (IMM 5756)`、VAN 表单填报与提交确认截图 | 拿到 VAN 后尽快向会议官方填报并留截图；将永久 `UCI` 记入本地个人档案库；确认护照原件存放位置 |
| **7** | VFS 录指纹 | VFS 预约信与同意书 PDF、单面打印包、生物识别回执贴纸照片 | 收到 BIL 后预约近期工作日场次（录指纹后 IRCC 开始审理）；核对预约信 `IRCC No.` 与 BIL 一致；单面打印并按指引手写 4 处 |
| **8** | 贴签与校内报销 | PPR 贴签护照、机票行程单与登机牌、境外意外险、校内出国批件、归国登记与报销票据 | 获签后再买不可退机票；在学校放假前拿到外办批件；外航首末程按学校规定在获批件后报备；回国 7 天内完成系统归国登记 |

---

## 常见问题与核对要点

### 一、通道、编号与表格
1. **备案会议通道与编号区分**：先通读会议方随附的 IRCC Registered Event Info-Letter。不少备案会议指定使用 IRCC Secure Account（GCKey）提交 `IMM 5257`（`1a` 选 `Other`，`1b` 填当届 Special Event Code），而非新版 IRCC Portal。区分 `Special Event Code`（活动码）、`Personal Reference Code`（问卷参考码）、`VAN`（本次申请编号）和 `UCI`（长期客户号）。
2. **动态 XFA 表单验证**：`IMM 5257` 在浏览器或系统预览中常只显示 1 页提示页，需用桌面版 Adobe Acrobat Reader 打开填写，点击 `Validate` 生成条码后保存，不要打印扫描为静态 PDF。
3. **现用护照与旧护照扫描范围**：先通过「移民局 12367」查询近 10 年出入境记录。现用护照的换发备注页（`OBSERVATIONS`）和近年出入境章通常已在新护照中，扫描首页信息页、备注页和所有签证/章页即可，封面与空白页不扫。

### 二、学生材料与资金链
4. **户口迁移证与电子户籍证明**：入学落户后《户口迁移证》已失效，不能替代集体户口页。借取纸质集体户口页前，可先确认是否认可当地公安政务服务平台出具的带电子红章《户籍证明》PDF。
5. **纸质户口本信息滞后**：纸质户口本因长期未换发，可能滞后于当前的婚姻、迁户、曾用名、职业、学历或地址状态。官方表格统一按当前真实法律状态填写，若与旧户口本存在差异，在英文解释信中简要说明即可。
6. **单位中英文证明校对**：收到单位盖章的中英文在职/收入证明后，逐字核对两页的姓名、金额币种、入职日期与用途表述（资助人不随行时，检查英文页是否误套员工本人申签模板）。有误优先请单位重开，或由解释信说明。
7. **额外机构发薪流水的一致性**：若银行流水包含学校助研津贴之外的机构发薪记录（如实习、联培补贴或兼职），需保证银行流水交易对手、单位营业执照/证明、无下划线一页中英文双语证明、表格经历栏四处信息一致。
8. **多源资金分工与产权证明选用**：导师/学校经费对应核心学术差旅（资助信保持简洁，不写内部经费卡号）；个人余额、不动产或机动车登记证书等正式产权证明（优先于仅证资格的驾驶证）及资助人收入/定存作为财务补充与回国约束力。理财赎回转存定期时按时间顺序串联凭证，同一笔资金不重复相加。
9. **中英文成绩单与绩点说明**：高校教务系统导出的官方红章中英文成绩单（中文页常含导师姓名）及绩点说明，可同时佐证师生关系与在读状态。
10. **扫描方式与证件照时效**：纸质件优先使用平板扫描仪彩色直扫 PDF 以保留红章。电子证件照需为近 6 个月内拍摄、无修图或 AI 重绘，避免与较早的身份证照片相同。
11. **首批预审一次性确认**：发完首批材料后，将照片可用性、资产证明是否足够、地名口径等问题合并成 3–4 条是非题一次确认，减少重复补扫。
12. **本地非 Git 个人档案库**：可在本地非 Git 目录维护一套个人档案（中英文 Markdown、结构化 JSON、证件彩扫、50×70mm 证件照、透明签名及永久 UCI），供后续多场会议复用。

### 三、中介核查、录指纹与高校手续
13. **中介代办前置确认与分批交付**：将官方会议说明放在交付包第 1 组（`1、必读`），用 `1、xxx` 编号先发首批材料提前建档，递交前逐项审核表格与译文，递交当天收齐官方回执三件套。
14. **递交前 6 项核对**：见下方[递交前 6 项检查表](#1-递交前-6-项检查表)。
15. **回执核对、VAN 回传与录指纹准备**：收到 `IMM 5739`、`Official Receipt` 和 `BIL (IMM 5756)` 后逐字核对信息，当天完成会议 VAN 表单提交并保存填表页与确认页两张截图，记录永久 UCI；同时确认护照原件在本人手边，并保持银行定期存款证明在冻结期内不解冻。
16. **中国高校因公出国审批与报销**：外事系统的出入境日期按中国边检盖章日期（北京时间）填报，跨北美返程通常在当地起飞后次日落地中国；附件同时准备英文邀请函与中文译件；出/入境首末程拟乘外航时，按学校规定在正式批件下发后提交外航报备；在寒暑假前确认拿到正式批件，出发前购买境外意外伤害保险，回国 7 天内完成系统归国登记再走报销。

---

## 递交前检查与录指纹准备

### 1. 递交前 6 项检查表

收到中介发回的最终整理包（或 DIY 合并定稿）后，正式缴费上传前逐项检查：

| 序号 | 检查项 | 常见问题 | 处理方式 |
| :---: | :--- | :--- | :--- |
| 1 | XFA 原版与预览版 | 包内同时有动态原版 `imm5257e.pdf` 和静态预览副本 | 上传保留动态 XFA 与条码的原版，不传静态副本 |
| 2 | 合并 PDF 字节数 | 部分系统按二进制显示 `3.90 MiB`，但十进制已达 `4.09 MB`（超 `4,000,000 B`）；替换单页后体积可能增加 | 运行 `check_uploads.py --max-bytes 4000000` 实测，压至 `3.8 MB` 以内 |
| 3 | `IMM 5257` 字段与重验证 | `Field of study` 填成学位层级而非专业全称；`EMPLOYMENT` 缺少近 10 年连续经历 | 补齐专业全称与 10 年经历，用桌面 Adobe Reader 重新点击 `Validate` |
| 4 | 英文译文逐位核对 | 套用旧模板残留他人验证码或校验网址；抄错原件金额、日期、有效次数或参数 | 将译文中的编号、日期、金额、次数与前一页中文原件逐位比对 |
| 5 | 页面朝向与无关截图 | 个别扫描页旋转 90° 未扶正；合并文件中混入未翻译的纯中文机票 App 截图 | 检查 `/Rotate` 并扶正页面；删掉未翻译的纯中文截图 |
| 6 | 英文解释信 | 多源资金、未出票航班或旧证件差异缺乏统一说明 | 将签字的 1 页英文 `Letter of Explanation` 放在 `Client Information` 第 1 页 |

### 2. VFS 录指纹准备清单

收到 BIL 后预约近期工作日时段，核对 VFS 预约信上的姓名、参考编号、日期时间、预约类型（仅生物识别）以及 `IRCC No.`（须与 BIL 第 2 页一致）。

**现场携带 5 项（纸质件黑白或彩色均可，单面打印，常规共 11 页）**：
1. 护照原件（核验后当场退还，不收护照）
2. 身份证原件
3. 护照首页（生物信息页）复印件 1 张（可直接从本人护照彩扫 PDF 裁出单页打印）
4. BIL 录指纹通知信全页打印件（通常 3 页，不填写）
5. VFS 预约信 + 服务同意书 + 《个人信息保护法》同意函全页打印件（通常 7 页，按中心指引手写以下 4 处，日期统一写录指纹当天，其余栏留空）：
   - **服务同意书（第 3 页底 + 第 4 页顶）**：正楷姓名、现住址、手机号、邮箱、签名、录指纹当天日期、签于（`所在城市，中国`）；下方「委托人授权同意书」「授权声明书」不填。
   - **生物信息声明页（第 5 页上半部分）**：填写「选择提供指纹等生物信息的申请人」一栏的姓名、签名、录指纹当天日期；下方「选择不提供」不填。
   - **PIPL 同意函确认页（第 6 页）**：两处问题在 `□ Yes 是` 打 `√`。
   - **PIPL 同意函签字页（第 7 页上半部分）**：在 `□ Agree 同意` 打 `√`，签名/日期框填本人签名与录指纹当天日期；「您的申请编号」框不填，下方未满 18 周岁栏不填。

**现场注意事项**：在预约时间前 5–10 分钟（不超过 15 分钟）到达，不晚于预约时间；VIP 贵宾服务仅减少现场排队，不影响签证审理，一般无需购买；录完带走护照原件、身份证原件及生物识别小白卡/条码回执并拍照留底。

---

## 本地目录结构建议

将个人材料存放在本地非 Git 目录中，区分正式扫描件、手机拍留底、中介交付包与长期个人档案：

```text
Personal_Archive/                                # 位于 Git 仓库之外
├── 00_个人档案与复用信息库/                       # 跨会议复用（含永久 UCI、证件彩扫、证件照）
│   ├── 01_个人全量档案_中英对照.md
│   ├── 02_高频填表极速复制卡片.md
│   ├── 03_personal_profile.json
│   └── 素材与证件原件/
└── Conference_YYYY_City_Visa/                   # 单次会议案件目录
    ├── 00_总览与待办清单.md
    ├── 01_个人与参会信息速查卡.md
    ├── 02_全流程操作与核对清单.md
    ├── 01_会议注册与缴费/                        # 发票 + 含二维码注册确认邮件 + 后台全页
    ├── 02_酒店预订/                              # 单人可退酒店确认单（英文递签版 + 报销版）
    ├── 03_加拿大签证材料/
    │   ├── 本人正式扫描件/                       # 平板彩扫 PDF + 50×70mm 网签证件照
    │   ├── 家庭辅助材料/                         # 资助人证明 / 流水 / 定期存款 / 产权与亲属关系
    │   ├── 中介对接材料/                         # 合同资质 + 首批预审包 + 递交前整理包留底
    │   ├── 递交回执与录指纹_VAN/                  # IMM5739 + Receipt + BIL + VAN截图 + VFS单面打印包
    │   ├── Funding_Support_Letter.pdf
    │   └── Letter_of_Explanation.pdf
    ├── 04_个人证件手机拍留底/                     # 与正式扫描件分目录存放
    └── 05_高校出国审批与报销参考/                  # 邀请函中文译件 + 审批留底 + 住宿标准表 + 报销票据
```

---

## 内置文书与沟通模板

均位于 [references/templates.zh-CN.md](skills/canada-conference-visa/references/templates.zh-CN.md)，按实际原件替换占位符使用：

| 编号 | 模板名称 | 用途 |
| :---: | :--- | :--- |
| 1 | 导师英文资助证明 | 说明全日制在读、学术参会与核心差旅资助 |
| 2 | 申请人英文解释信（Letter of Explanation） | 放于 `Client Information` 第 1 页，汇总行程、资金分工与特殊备注 |
| 3 | 父母/资助人资助信（中英文） | 区分未转账承诺态与已转账实转态 |
| 4 | 资金链说明（Source of Funds） | 说明理财赎回转定期等资金转换过程，避免重复计算 |
| 5 | 拟定行程与预算表 | 标注各项的 `Paid`、`Reserved (Free Cancellation)`、`Planned` 状态 |
| 6 | 第三方译者宣誓清单草稿 | 非认证译者走法定宣誓流程的清单结构参考 |
| 7 | 中介首轮建档与 5 项要求话术 | 随首批预审包发送，明确通道、填码、审表与回执要求 |
| 8 | 一页中英文双语实习/在职收入证明 | 去除空白下划线，便于套单位抬头纸打印盖章 |
| 9 | 首批预审后一次性确认话术 | 汇总照片、资产够用度、地名口径等问题一次确认 |
| 10 | 中介最终整理包核对反馈与放行话术 | 列出体积压缩、表格重验证、译文与旋转修正，并确认递交后回执 |
| 11 | 收到 BIL 后 VFS 录指纹预约话术 | 约定工作日时段并索取 VFS 预约确认单与同意书 PDF |

---

## 命令行工具

需要 Python 3.10+，可通过 `uv run` 直接运行，不修改全局 Python 环境。

### 1. `scripts/check_uploads.py` — 上传前只读检查
检查字节上限（同时输出十进制 `size_mb_decimal` 与二进制 `size_mib_binary`）、后缀白名单、SHA-256、PDF 头、加密与只读权限、动态 XFA 标记（遇到 AES 加密 PDF 缺少 `cryptography` 时给出明确安装提示）、页面 `/Rotate` 旋转与横竖混排、手机扫描 App 元数据及图片分辨率。

```bash
uv run --with pypdf --with cryptography --with pillow python3 \
  skills/canada-conference-visa/scripts/check_uploads.py \
  /path/to/your-visa-folder \
  --max-bytes 4000000 \
  --recursive \
  --json-out /path/to/local-check.json
```

### 2. `scripts/pack_delivery.py` — 按 `1、xxx` 编号打包交付 ZIP
按 JSON 清单复制重命名并生成 `0、材料清单与把关说明.txt`，拦截文件名含 `GCKey`、`recovery`、`经费卡`、`手机拍`、`旧单` 等字样的文件，内置检查并排除 `.DS_Store`（ZIP 用于交付中介或本地归档，不直接上传至 IRCC 上传栏）。

```bash
uv run --with pypdf --with cryptography --with pillow python3 \
  skills/canada-conference-visa/scripts/pack_delivery.py \
  /path/to/your-manifest.json \
  --base-dir /path/to/your-case-folder \
  --out /path/to/delivery.zip \
  --max-bytes 4000000
```

### 3. `scripts/audit_pii.py` — 公开前敏感标识符扫描
扫描文本、PDF 文本与元数据及 ZIP 归档中的中国居民身份证号（含校验位验证）、护照与通行证号、中国大陆手机号与座机、16–19 位银行卡号、IRCC `VAN` / `UCI` / `Receipt` / `IRCC No.`、VFS 预约参考号（`CNXX...`）、非白名单邮箱及自定义黑名单。

```bash
uv run --with pypdf python3 \
  skills/canada-conference-visa/scripts/audit_pii.py \
  /path/to/public-repo \
  --extra-terms-file /path/to/my-private-blocklist.txt
```

### 退出码与单元测试

| 退出码 | `check_uploads.py` | `pack_delivery.py` | `audit_pii.py` |
| :---: | :--- | :--- | :--- |
| `0` | 无错误且检查完整 | 打包成功并通过检查 | 0 命中且全部文件完成检查 |
| `1` | 存在硬错误（超限、需密码、损坏等） | 缺文件、触发拦截或检查失败 | 检测到匹配项或黑名单命中 |
| `2` | 存在未检项（未传 `--max-bytes`、未递归或缺少依赖） | — | 0 命中但有未检二进制文件（见 `uninspected_files`） |

```bash
uv run --with pypdf --with cryptography --with pillow python3 -m unittest discover -s tests -v
```

---

## 安装与更新

### macOS / Linux

```bash
git clone https://github.com/Yuwangzhi/canada-conference-visa-skill.git \
  ~/.codex/skill-repos/canada-conference-visa-skill

mkdir -p ~/.agents/skills
ln -sfn ~/.codex/skill-repos/canada-conference-visa-skill/skills/canada-conference-visa \
  ~/.agents/skills/canada-conference-visa

# 如同时使用 Codex 或 Claude Code，可建立软链共享同一份目录
mkdir -p ~/.codex/skills ~/.claude/skills
ln -sfn ~/.agents/skills/canada-conference-visa ~/.codex/skills/canada-conference-visa
ln -sfn ~/.agents/skills/canada-conference-visa ~/.claude/skills/canada-conference-visa
```

### Windows（PowerShell，无需管理员权限）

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

### 离线包与更新

- 离线安装：从 [Releases](https://github.com/Yuwangzhi/canada-conference-visa-skill/releases) 下载 `.zip`，将 `skills/canada-conference-visa` 解压到 `~/.agents/skills/`（或 `~/.codex/skills/`、`~/.claude/skills/`）。
- 更新：进入 `~/.codex/skill-repos/canada-conference-visa-skill` 运行 `git pull`。

---

## 使用示例

安装后，可在 Antigravity、Codex 或 Claude Code 中按当前阶段直接提问：

1. **建档与行程核对**
   > “我计划去加拿大参加学术会议并走中介办访客签。请用 `$canada-conference-visa` 在本地非 Git 目录建好事实表和清单，核对注册材料、可免费取消单人酒店和避开美国转机的拟订航班。”
2. **文件检查与首批打包**
   > “对本地签证目录运行 `check_uploads.py` 检查大小、加密、页面旋转和图片分辨率，再按 `1、xxx` 编号打包首批预审材料并生成给中介的对接消息。”
3. **递交前终审**
   > “中介发回了准备上传 GCKey 的最终整理包，请逐项检查 XFA 原版与预览版、单文件是否超过 4,000,000 字节、IMM 5257 专业与 10 年经历、译文编号与日期是否一致、是否有旋转页，并起草一页签字英文解释信。”
4. **回执归档与录指纹准备**
   > “中介发回了 Submission Confirmation、缴费收据、BIL 和 VFS 预约信，请核对编号、将永久 UCI 写入个人档案库、整理 VAN 表单填写内容，并将 BIL、VFS 同意书和护照首页合并进单面打印目录。”
5. **校内出国审批协同**
   > “根据拟订航班和会期计算高校出国系统里的北京时间出入境日期和天数，核对酒店日均价是否符合住宿标准，并生成邀请函中文译件 PDF。”
6. **公开前隐私扫描**
   > “用 `audit_pii.py` 配合本地黑名单扫描公开目录，检查是否存在证件号、手机号、VAN、UCI、VFS 预约号或自定义敏感词。”

---

## 仓库结构与版本记录

```text
canada-conference-visa-skill/
├── README.md                                       # 中文文档
├── README.en.md                                    # English README
├── LICENSE                                         # MIT License
├── skills/
│   └── canada-conference-visa/
│       ├── SKILL.md                                # Skill 主指令
│       ├── agents/openai.yaml                      # UI 展示配置
│       ├── assets/
│       │   ├── case-facts.template.md              # 申请事实表模板
│       │   ├── checklist.template.md               # 全流程清单模板
│       │   └── delivery-manifest.example.json      # 交付打包清单示例
│       ├── references/
│       │   ├── guide-core.zh-CN.md                 # IRCC 核心规则、表格、资金链与递交后流程 [S01-S17]
│       │   ├── conference-logistics.zh-CN.md       # 会议注册、邀请函、酒店航班时区与高校审批报销
│       │   ├── agency-and-pitfalls.zh-CN.md        # 中介核查 5 项要求与 16 项常见问题
│       │   └── templates.zh-CN.md                  # 11 套中英文文书与沟通模板
│       └── scripts/
│           ├── check_uploads.py                    # 上传前只读检查脚本
│           ├── pack_delivery.py                    # 编号交付 ZIP 打包脚本
│           └── audit_pii.py                        # 敏感标识符扫描脚本
└── tests/
    └── test_scripts.py                             # 单元测试
```

### 版本记录

- **`v1.2.0`（2026-12-11）**
  - 补充递交前 6 项核对、官方回执三件套与永久 UCI 归档、VFS 录指纹单面打印与同意书手写清单、高校出国审批双时区边界与回国 7 天登记流程。
  - 新增模板 10（最终整理包核对反馈）与模板 11（VFS 录指纹预约）。
  - `check_uploads.py` 增加十进制 MB / 二进制 MiB 体积输出及 AES 加密 XFA 表单依赖提示；`audit_pii.py` 增加 VFS 预约号、IRCC 收据号及 13 位 `IRCC No.` 检测。
  - 重写中英文 README，补充各阶段产出表、检查表、目录结构、CLI 参数与使用示例。

---

> 官方规则核对基线：`2026-12-11`（来源见 [references/guide-core.zh-CN.md](skills/canada-conference-visa/references/guide-core.zh-CN.md) 末尾 `[S01]`–`[S17]`）。个人申请文件请存放在本地非 Git 目录。
