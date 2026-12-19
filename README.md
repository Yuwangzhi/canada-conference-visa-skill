<div align="center">

# Canada Conference & Visitor Visa Skill

**赴加拿大国际学术会议参会与短期访客签证（TRV）全流程 Agent Skill**

<p>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-2563EB?style=flat-square" alt="License: MIT"></a>
  <a href="https://github.com/Yuwangzhi/canada-conference-visa-skill/releases"><img src="https://img.shields.io/badge/Release-v1.3.0-059669?style=flat-square" alt="Release v1.3.0"></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/Format-SKILL.md-4F46E5?style=flat-square" alt="SKILL.md Format">
  <img src="https://img.shields.io/badge/Agents-Antigravity%20%7C%20Codex%20%7C%20Claude%20Code-1F2937?style=flat-square" alt="Compatible Agents">
  <img src="https://img.shields.io/badge/Mode-DIY%20%26%20Agency-0F766E?style=flat-square" alt="DIY and Agency">
</p>

<p>
  <b>简体中文</b> · <a href="README.en.md">English</a> · <a href="https://github.com/Yuwangzhi/canada-conference-visa-skill/releases">Releases</a>
</p>

<p>
  <a href="#流程总览">流程总览</a> ·
  <a href="#核心流程要点">核心要点</a> ·
  <a href="#递交前核查与录指纹清单">终审与录指纹</a> ·
  <a href="#命令行工具">命令行工具</a> ·
  <a href="#安装与更新">安装与更新</a> ·
  <a href="#使用示例">使用示例</a>
</p>

</div>

---

面向中国大陆高校研究生与青年学者，覆盖赴加拿大参加国际学术会议（AAAI、NeurIPS、ICML、ACL 等）的会议注册、访客签证办理、VFS 录指纹、贴签及高校因公出国审批与报销流程。支持 **DIY 网签** 与 **中介代办核查** 两种模式，兼容 Antigravity、Codex 与 Claude Code。

| 模块 | 内容 | 路径 |
| :--- | :--- | :--- |
| **流程参考** | IRCC 通道与表单规则 `[S01]`–`[S17]`、会议与高校报销、16 项核对要点 | [SKILL.md](skills/canada-conference-visa/SKILL.md) · [references/](skills/canada-conference-visa/references/) |
| **文书与清单** | 11 套中英文文书/沟通模板、申请事实表模板、全流程核对清单 | [templates.zh-CN.md](skills/canada-conference-visa/references/templates.zh-CN.md) · [assets/](skills/canada-conference-visa/assets/) |
| **命令行工具** | 上传前只读检查、按 `1、xxx` 编号打包交付 ZIP、公开前隐私标识符扫描 | [scripts/](skills/canada-conference-visa/scripts/) · [tests/](tests/test_scripts.py) |

---

## 流程总览

```mermaid
flowchart TB
    subgraph S1["一、会议前置与材料准备"]
        direction LR
        A["01 会议注册与邀请函<br/>发票 · 确认邮件 · 邀请函校对"] --> B["02 酒店与拟订航班<br/>可退单人酒店 · 避美签转机"]
        B --> C["03 材料收集与资金链<br/>多源资金分工 · 原件彩扫"]
        C --> D["04 本地检查与打包<br/>check_uploads · pack_delivery"]
    end

    subgraph S2["二、填表递交与签证收尾"]
        direction LR
        E{"05 办理模式"} -->|DIY 网签| F["GCKey + IMM 5257<br/>1a=Other, 1b=活动码<br/>桌面 Adobe Validate"]
        E -->|中介代办| G["前置 5 项要求<br/>递交前 6 项核对"]
        F --> H["06 回执与 VAN 报备<br/>三件套 · VAN 提交 · UCI 归档"]
        G --> H
        H --> I["07 VFS 录指纹<br/>单面打印包 · 退回材料留存"]
        I --> J["08 贴签与校内报销<br/>PPR 贴签 · 批件 · 7日归国登记"]
    end

    D --> E
```

### 办理模式分工

| 对比项 | DIY 自助网签 | 中介代办 + 申请人核查 |
| :--- | :--- | :--- |
| **适用情形** | 时间充裕，自行填写动态 XFA 表单与整理译文 | 需减少翻译、排版与建档耗时，由申请人把控关键节点 |
| **核心分工** | 自行填表、合并 PDF、上传缴费与跟踪账户消息 | 中介负责建档、翻译、填表与预约；申请人审核表格并放行 |
| **重点核对** | 通道入口、`IMM 5257` 验证、单文件字节上限、译文合规 | 前置 5 项书面要求、递交前 6 项核对、递交当天回收官方凭证 |
| **常用脚本** | `check_uploads.py` | `check_uploads.py` + `pack_delivery.py` |

### 8 阶段产出与核对表

| 阶段 | 主要事项 | 产出文件 | 核对要点 |
| :---: | :--- | :--- | :--- |
| **`01`** | 会议注册与邀请函 | 注册发票 PDF、加载图片后打印的确认邮件 PDF（含二维码）、官方签证邀请函 PDF | 区分注册确认邮件与签证邀请函；对照护照 MRZ 核对姓名、酒店地址与邮编、起止日期及活动码 |
| **`02`** | 酒店与拟订航班 | 可免费取消单人酒店确认单、未出票拟订航班详情截图 | 无美签不选美国转机；对齐起飞日、入境加拿大日与酒店入住日；如实标明 `Paid` / `Reserved` / `Planned` |
| **`03`** | 个人与资助材料 | 平板彩扫证件 PDF、银行电子流水、定存证明、导师资助信、成绩单或收入证明 | 明确核心学术差旅资助与补充财务担保分工，资金转存不重复相加；证件照为近 6 个月内拍摄 |
| **`04`** | 本地检查与打包 | 检查报告 JSON、`1、xxx` 编号交付 ZIP | 实测字节 `<= 4,000,000 B`、无打开密码、检查页面旋转与扫描元数据、拦截私密文件名 |
| **`05`** | 填表与递交前核对 | 动态 XFA 表单（`IMM 5257` / `5645` / `0104`）、合并证明 PDF、签字英文解释信 | 按会议说明走指定通道（如 GCKey + `IMM 5257` + 活动码）；完成 6 项终审后再缴费递交 |
| **`06`** | 回执归档与 VAN 报备 | `IMM 5739`、`Official Receipt`、`BIL (IMM 5756)`、VAN 表单填报与确认双截图 | 递交拿号后尽早（无需等出签）提交 VAN；将永久 `UCI` 记入本地档案；确认护照原件在手边 |
| **`07`** | VFS 录指纹 | VFS 预约信与同意书 PDF、单面打印包、生物识别回执（小白卡）照片 | 收到 BIL 尽快约近期工作日场次；核对 `IRCC No.`；离场妥善留存小白卡及退回的未收走同意书 |
| **`08`** | 审理、贴签与高校报销 | PPR 贴签护照、登机牌与客票、境外保险、校内批件、归国登记与报销票据 | 录指纹满 3–4 周跟进进度；贴签后再买不可退机票；放假前拿外办批件；回国 7 天内完成归国登记 |

---

## 核心流程要点

### 一、通道选择、编号区分与目的合规
- **通道与活动码**：先通读会议方附带的 IRCC Registered Event Info-Letter。经 IRCC 备案的会议常要求使用 **IRCC Secure Account（GCKey）** 提交 `IMM 5257`（`1a` 选 `Other`，`1b` 填当届 Special Event Code），而非新版 IRCC Portal。
- **四类编号不混用**：`Special Event Code`（会议活动码）≠ `Personal Reference Code`（问卷参考码）≠ `VAN`（本次申请编号）≠ `UCI`（永久客户识别号）。
- **申报目的保持一致**：凡申请了会议签证邀请函并需向主办方提供 VAN，签证申请应如实申报参会目的，不把纯旅游签与会议 VAN 混用。已持有效加拿大多次签、未申请签证邀请函的参会者正常注册即可，无需填报 VAN。
- **动态 XFA 表单**：`IMM 5257` 须在桌面 Adobe Acrobat Reader 中填写、点击 `Validate` 生成条码并保存，不打印扫描为静态 PDF。

### 二、学生常见材料与多源资金
- **护照与出入境记录**：先通过「移民局 12367」查询近 10 年出入境记录；扫描现用护照首页信息页、换发备注页（`OBSERVATIONS`）及所有签证/出入境章页，封面与空白页不扫。
- **户籍与在读材料**：落集体户后《户口迁移证》已失效，可提前确认是否认可当地政务平台官方电子红章《户籍证明》PDF；如纸质户口本在地址、迁户、学历、职业或个人状态上更新滞后，官方表格一律按当前真实状态填写，在解释信中简要说明即可。官方中英文成绩单与绩点说明可与在读证明、导师资助信相互印证。
- **多源资金分工与一致性**：导师/学校经费对应核心学术差旅（资助信保持简洁，不写内部经费卡号）；个人存款、正式产权登记证明与资助人收入/定期存款作为补充财务担保与回国约束力。同一笔资金形态转换或划转时不重复相加。如流水存在校外机构发薪记录，保持流水对手方、单位证明、营业执照与表格经历四处一致。
- **扫描件、照片与本地档案**：纸质原件优先使用平板彩扫保留红章；电子证件照为近 6 个月内拍摄且无修图或 AI 痕迹。可在本地非 Git 目录维护一套个人档案库（含中英文资料、证件彩扫、证件照、透明签名、永久 `UCI` 与 10 年有效 `Biometric ID`），供后续会议复用。

### 三、递交后回执、VFS 录指纹与高校手续
- **VAN 报备时机**：拿到正式 `VAN` 后尽早（于会议截止日前）向主办方提交，无需等待审批结果，保存填表核对页与提交成功页两张截图。
- **录指纹退回材料留存**：录指纹现场不收护照；离场时妥善保管退回的**护照原件、身份证原件、白色生物识别条码回执（小白卡）以及中心暂未收走的已签纸质同意书**，统一留在签证文件袋中供后续 PPR 贴签使用。小白卡勿遮挡护照照片或 MRZ，并记录 `Biometric ID` 与 10 年有效期。
- **审理与 PPR 衔接**：录指纹后进入 IRCC 审理队列（常规数周，可在满 3–4 周设提醒跟进）；获批收到 PPR 后按指引送或寄护照至原签证中心贴签（约 1 周），取回核对签证页后再买不可退机票。
- **高校出国审批与报销**：系统离境/抵境日期按中国边检盖章日期（北京时间）填报，附邀请函中英文两份；如在单一审批环节停留超过 5–7 个工作日及时联系对应老师推进，赶在放假前拿到正式批件；出/入境首末程乘外航按本校规定在批件下发后补报；出发前买齐境外意外伤害保险；回国 7 天内完成归国登记再走报销。

---

## 递交前核查与录指纹清单

### 递交前 6 项终审表

正式缴费上传前，对整理包（或 DIY 定稿）逐项核对：

| 序号 | 检查项 | 常见问题 | 处理方式 |
| :---: | :--- | :--- | :--- |
| `1` | **XFA 原版与预览版** | 包内同时存在动态原版 `imm5257e.pdf` 与静态预览副本 | 仅上传保留动态 XFA 与条码的原版 |
| `2` | **合并 PDF 真实字节数** | 部分系统按二进制显示 `3.90 MiB`，实际十进制已达 `4.09 MB`（超 `4,000,000 B`）；改页后体积可能变大 | 用 `check_uploads.py --max-bytes 4000000` 实测，压至 `3.8 MB` 以内 |
| `3` | **`IMM 5257` 重验证** | `Field of study` 误填学位层级；`EMPLOYMENT` 缺少近 10 年连续经历 | 补全真实专业全称与 10 年经历，在桌面 Adobe Reader 重新点击 `Validate` |
| `4` | **译文逐位校对** | 旧模板残留验证码或校验网址；抄错原件日期、金额或有效次数 | 将译文长编号、日期、金额与中文原件逐位核对 |
| `5` | **页面朝向与无关截图** | 个别扫描页旋转 90°；合并文件混入未翻译的纯中文机票 App 截图 | 检查 `/Rotate` 并扶正页面；删去未翻译纯中文截图 |
| `6` | **英文解释信置顶** | 多源资金分工、未出票航班或旧证件差异分散在各附件中 | 将签字的 1 页英文 `Letter of Explanation` 放于 `Client Information` 第 1 页 |

<details>
<summary><b>展开查看：VFS 录指纹单面打印包、4 处手写位置与退回材料留存</b></summary>

<br>

收到 BIL 后预约近期工作日时段，核对预约信姓名、参考编号、日期时间、类型（`仅生物识别`）与 `IRCC No.`（须与 BIL 第 2 页一致）。

**现场携带 5 项（纸质件黑白/彩色均可，单面打印，常规共 11 页）**

1. **护照原件**（现场核验后当场退还）
2. **身份证原件**
3. **护照首页（生物信息页）复印件 1 张**
4. **BIL 录指纹信全页打印件**（通常 3 页，空白不写字）
5. **VFS 预约信 + 服务同意书 + 《个人信息保护法》同意函全页打印件**（通常 7 页，按中心指引手写 4 处，日期统一写录指纹当天，其余栏留空）：
   - **服务同意书（第 3 页底 + 第 4 页顶）**：正楷姓名、现住址、手机号、邮箱、签名、录指纹当天日期、签于（`所在城市，中国`）；下方委托人与授权栏留空。
   - **生物信息声明页（第 5 页上半部分）**：填写「选择提供指纹等生物信息的申请人」的姓名、签名与当天日期；下方「选择不提供」留空。
   - **PIPL 同意函确认页（第 6 页）**：两处问题在 `□ Yes 是` 打 `√`。
   - **PIPL 同意函签字页（第 7 页上半部分）**：在 `□ Agree 同意` 打 `√`，签名/日期框填本人签名与当天日期；「您的申请编号」框与下方未满 18 周岁栏均留空。

**现场与离场留存**
- 提前 **5–10 分钟（不超过 15 分钟）**到达，不晚于预约时间；非必要不购买 VIP 服务。
- 离场带走并妥善保存：**护照原件 + 身份证原件 + 白色生物识别条码回执（小白卡）+ 中心退回的未收走纸质同意书**，供后续 PPR 贴签使用；拍照存档并记下 `Biometric ID` 与 10 年有效期；已扫码用完的预约信待出签后再销毁。

</details>

<details>
<summary><b>展开查看：推荐本地非 Git 目录结构（跨会议复用 + 单案隔离）</b></summary>

<br>

```text
Personal_Archive/                                # 位于 Git 仓库之外
├── 00_个人档案与复用信息库/                       # 跨会议复用（含永久 UCI、Biometric ID、证件彩扫与证件照）
│   ├── 01_个人全量档案_中英对照.md
│   ├── 02_高频填表复制卡片.md
│   ├── 03_personal_profile.json
│   └── 素材与证件原件/
└── Conference_YYYY_City_Visa/                   # 单次会议案件目录
    ├── 00_总览与待办清单.md
    ├── 01_个人与参会信息速查卡.md
    ├── 02_全流程操作与核对清单.md
    ├── 01_会议注册与缴费/                        # 发票 + 含二维码注册确认邮件 + 后台全页
    ├── 02_酒店预订/                              # 可免费取消单人酒店确认单（递签版 + 报销版）
    ├── 03_加拿大签证材料/
    │   ├── 本人正式扫描件/                       # 平板彩扫 PDF + 50×70mm 网签证件照
    │   ├── 家庭辅助材料/                         # 资助人证明 / 流水 / 定期存款 / 产权与亲属关系
    │   ├── 中介对接材料/                         # 合同资质 + 首批预审包 + 递交前整理包留底
    │   ├── 递交回执与录指纹_VAN/                  # IMM5739 + Receipt + BIL + VAN截图 + VFS打印包 + 小白卡留底
    │   ├── Funding_Support_Letter.pdf
    │   └── Letter_of_Explanation.pdf
    ├── 04_个人证件手机拍留底/                     # 与正式扫描件分目录存放
    └── 05_高校出国审批与报销参考/                  # 邀请函中文译件 + 审批日志 + 住宿标准表 + 报销票据
```

</details>

<details>
<summary><b>展开查看：11 套内置中英文文书与沟通模板索引</b></summary>

<br>

全部模板位于 [references/templates.zh-CN.md](skills/canada-conference-visa/references/templates.zh-CN.md)，按实际原件替换占位符使用：

| 编号 | 模板名称 | 用途 |
| :---: | :--- | :--- |
| `01` | 导师英文资助证明 | 说明全日制在读、学术参会与核心差旅资助 |
| `02` | 申请人英文解释信（Letter of Explanation） | 放于 `Client Information` 第 1 页，汇总行程、资金分工与备注 |
| `03` | 父母/资助人资助信（中英文） | 区分未转账承诺态与已转账实转态 |
| `04` | 资金来源说明（Source of Funds） | 说明大额转账或资金形态转换过程，避免重复计算 |
| `05` | 拟定行程与预算表 | 标注各项 `Paid` / `Reserved (Free Cancellation)` / `Planned` 状态 |
| `06` | 第三方译者宣誓清单草稿 | 非认证译者走法定宣誓流程的清单参考 |
| `07` | 中介首轮建档与 5 项要求话术 | 随首批预审包发送，明确通道、填码、审表与回执要求 |
| `08` | 一页中英文双语实习/在职收入证明 | 简洁排版，便于套单位抬头纸打印盖章 |
| `09` | 首批预审后一次性确认话术 | 汇总照片、资产够用度与地名口径一次确认 |
| `10` | 中介最终整理包核对反馈与放行话术 | 列出体积、表单重验证、译文与旋转修正，并确认递交后凭证 |
| `11` | 收到 BIL 后 VFS 录指纹预约话术 | 约定工作日时段并索取预约单与同意书 PDF |

</details>

---

## 命令行工具

需要 Python 3.10+，可通过 `uv run` 直接执行，无需修改全局 Python 环境。

| 脚本 | 功能 | 退出码 |
| :--- | :--- | :--- |
| `scripts/check_uploads.py` | 只读检查十进制 MB / 二进制 MiB 体积上限、后缀、SHA-256、PDF 头/加密/XFA（含 AES 依赖提示）、页面 `/Rotate` 旋转、手机扫描元数据与图片分辨率 | `0` 正常 · `1` 错误 · `2` 未检项 |
| `scripts/pack_delivery.py` | 按 JSON 清单生成 `1、xxx` 编号交付 ZIP 与清单说明，拦截 `GCKey`/`recovery`/`经费卡`/`手机拍`/`旧单` 等文件名，排除 `.DS_Store` | `0` 成功 · `1` 失败/拦截 |
| `scripts/audit_pii.py` | 扫描文本、PDF 文本/元数据及 ZIP 中的身份证号（含校验位）、护照/通行证号、电话、银行卡号、IRCC `VAN`/`UCI`/`Receipt`/`IRCC No.`/`Biometric ID`、VFS 预约号、非白名单邮箱与自定义黑名单 | `0` 干净 · `1` 命中 · `2` 未检二进制 |

```bash
# 1. 上传前只读检查
uv run --with pypdf --with cryptography --with pillow python3 \
  skills/canada-conference-visa/scripts/check_uploads.py \
  /path/to/your-visa-folder --max-bytes 4000000 --recursive \
  --json-out /path/to/local-check.json

# 2. 按 1、xxx 编号打包交付 ZIP（仅供中介交付或归档，不直接传 IRCC）
uv run --with pypdf --with cryptography --with pillow python3 \
  skills/canada-conference-visa/scripts/pack_delivery.py \
  /path/to/your-manifest.json --base-dir /path/to/your-case-folder \
  --out /path/to/delivery.zip --max-bytes 4000000

# 3. 公开前隐私标识符扫描
uv run --with pypdf python3 \
  skills/canada-conference-visa/scripts/audit_pii.py \
  /path/to/public-repo --extra-terms-file /path/to/my-private-blocklist.txt

# 4. 运行单元测试
uv run --with pypdf --with cryptography --with pillow python3 -m unittest discover -s tests -v
```

---

## 安装与更新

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

> **离线包与更新**：也可从 [Releases](https://github.com/Yuwangzhi/canada-conference-visa-skill/releases) 下载 `.zip`，将 `skills/canada-conference-visa` 解压到对应 `skills/` 目录；日常更新在克隆仓库中运行 `git pull`。

---

## 使用示例

安装后，在 Antigravity、Codex 或 Claude Code 中按当前阶段提问即可：

1. **建档与行程核对**
   > “我计划赴加拿大参加学术会议并走中介办访客签。请用 `$canada-conference-visa` 在本地非 Git 目录建好事实表和清单，核对注册材料、可免费取消单人酒店与避开美国转机的拟订航班。”
2. **文件检查与首批打包**
   > “对本地签证目录运行 `check_uploads.py` 检查字节上限、加密、页面旋转和分辨率，再用 `pack_delivery.py` 按 `1、xxx` 编号打包首批预审材料并生成给中介的对接消息。”
3. **递交前终审**
   > “中介发回了准备上传 GCKey 的最终整理包，请逐项检查 XFA 原版与预览版、单文件是否超过 4,000,000 字节、IMM 5257 专业全称与 10 年经历、译文编号与日期是否一致、有无旋转页，并起草一页签字英文解释信。”
4. **回执归档与录指纹准备**
   > “已收到 Submission Confirmation、缴费收据、BIL 和 VFS 预约信，请核对编号、将永久 UCI 写入个人档案库、准备 VAN 表单提交信息，并整理 VFS 单面打印包与同意书手写清单。”
5. **校内出国审批协同**
   > “根据拟订航班和会期计算高校出国系统里的北京时间出入境日期和天数，核对酒店日均价与学校住宿标准，并生成邀请函中文译件 PDF。”
6. **公开前隐私扫描**
   > “运行 `audit_pii.py` 配合本地黑名单扫描公开目录，检查是否存在证件号、手机号、VAN、UCI、Biometric ID、VFS 预约号或自定义敏感词。”

---

## 仓库结构与版本记录

<details>
<summary><b>展开查看：仓库目录树</b></summary>

<br>

```text
canada-conference-visa-skill/
├── README.md                                       # 简体中文文档
├── README.en.md                                    # English README
├── LICENSE                                         # MIT License
├── skills/
│   └── canada-conference-visa/
│       ├── SKILL.md                                # Skill 主指令
│       ├── agents/openai.yaml                      # UI 元数据
│       ├── assets/
│       │   ├── case-facts.template.md              # 申请事实表模板
│       │   ├── checklist.template.md               # 全流程核对清单模板
│       │   └── delivery-manifest.example.json      # 交付打包清单示例
│       ├── references/
│       │   ├── guide-core.zh-CN.md                 # IRCC 核心规则、表格、资金链与递交后流程 [S01-S17]
│       │   ├── conference-logistics.zh-CN.md       # 会议注册、邀请函、酒店航班时区与高校审批报销
│       │   ├── agency-and-pitfalls.zh-CN.md        # 中介核查 5 项要求与 16 项流程要点
│       │   └── templates.zh-CN.md                  # 11 套中英文文书与沟通模板
│       └── scripts/
│           ├── check_uploads.py                    # 上传前只读检查脚本
│           ├── pack_delivery.py                    # 编号交付 ZIP 打包脚本
│           └── audit_pii.py                        # 敏感标识符扫描脚本
└── tests/
    └── test_scripts.py                             # 单元测试
```

</details>

### 版本记录

- **`v1.3.0`（2026-12-19）**
  - 补充申报目的合规一致性说明（会议邀请函 / VAN 与签证目的保持一致）及 VAN 递交后尽早报备时机。
  - 补充 VFS 录指纹现场退回材料留存（小白卡与未收走同意书留作后续 PPR 贴签使用）、`Biometric ID` 归档、录指纹后审理跟进节奏及高校审批节点催办提醒。
  - `audit_pii.py` 新增 20 位 `Biometric ID` 检测及对应单元测试。
  - 统一精简流程文档与中英文 README 排版结构，保留纯通用流程说明。

---

<p align="center">
  <sub>官方规则核对基线：<code>2026-12-19</code>（来源列表见 <a href="skills/canada-conference-visa/references/guide-core.zh-CN.md">references/guide-core.zh-CN.md</a> 末尾 <code>[S01]</code>–<code>[S17]</code>）· 个人申请文件请存放在本地非 Git 目录</sub>
</p>
