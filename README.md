# OpenAlex → Citation Finder → Zotero Codex Skill

这是一个可公开分享的双-skill Codex 工作流：仓库同时包含主流程 `openalex-ris-zotero` 和检索依赖 `literature-search-openalex`。用户只需给出研究主题，它会自动选取最多 5 条高相关结果，再通过 [Citation Finder](https://citation-finder.vercel.app/) 获取 RIS，校验后导入本机 Zotero，最后对没有 PDF 的条目尝试“查找全文”。正常流程不设置人工选择或导入确认点。

```text
OpenAlex 题目/DOI
        ↓ 自动筛选高相关结果
Citation Finder 导出 RIS
        ↓ 结构与题目校验
主题分类 → Zotero 自动导入
        ↓
查找全文 → 下载成功 / 已存在 / 未找到 / 需人工登录
```

## 它解决什么

- 不需要自建论文数据库；检索阶段使用 OpenAlex。
- RIS 是清晰的交接点：可以在导入 Zotero 前核对题目、DOI 和记录数量。
- 把浏览器失效、Zotero 窗口不可见、付费墙等情况写成停止条件，避免 Codex 反复乱点或误报成功。
- 附带零依赖的 `validate_ris.py`，只读取 RIS 并输出导入预览，不修改文件。

## 前置条件

1. Codex Desktop，且可用 Browser/Chrome Control 与 Computer Use。
2. Zotero Desktop 已安装；运行自动化时窗口必须恢复、可见，并位于当前 Windows 桌面。
3. 安装时必须同时部署仓库中的 `openalex-ris-zotero` 与 `literature-search-openalex`；后者来自 Google DeepMind `science-skills`，按 Apache-2.0 许可原样打包。
4. Python 3.10+，仅用于本地 RIS 校验脚本。
5. 使用 OpenAlex 前阅读 [OpenAlex API 文档与条款](https://developers.openalex.org/)。每篇论文的全文许可必须单独检查。
6. 如果要下载学校订阅数据库中的全文，当前电脑必须已经具备相应数据库权限，并处于校园网环境，或已连接学校认可的 VPN/校外访问系统。Skill 不会创建数据库权限，也不会代替用户完成机构登录。

> **全文权限说明：** OpenAlex 检索、题目/DOI 获取和 RIS 导入通常不依赖校园网。开放获取论文也可能在普通网络下直接下载；但订阅型全文能否由 Zotero 获取，取决于学校实际订阅范围和当前电脑的机构访问状态。即使处于校园网，也不保证每篇论文都可下载。

## 安装

### 交给另一个 Codex 自动部署

把仓库链接和下面这段话一起发给它：

```text
请部署 https://github.com/szfj-hub/openalex-ris-zotero-skill 。
使用 $skill-installer，同时安装以下两个路径，不能只安装主 skill：
1. .agents/skills/openalex-ris-zotero
2. .agents/skills/literature-search-openalex
安装后运行 openalex-ris-zotero/scripts/check_prerequisites.py，确认两个 SKILL.md、
Python 3.10+ 和 uv 都可用。不要覆盖已有 skill，不要索取或复制 API Key。
```

Skill Installer 支持在同一次安装中传入多个仓库路径。若其中一个目录已经存在，让 Codex 只安装缺少的那个，避免安装器因目标目录存在而中止。安装完成后开始一个新对话回合；必要时重启或重新打开 Codex。

### 克隆仓库使用

克隆仓库，然后直接在 Codex 中打开仓库根目录。Codex 会发现 `.agents/skills` 下的两个 skill：

```powershell
git clone https://github.com/szfj-hub/openalex-ris-zotero-skill.git
cd openalex-ris-zotero-skill
```

如果希望手动安装为个人 skill，请复制两个目录，然后运行前置条件检查：

```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\.agents\skills" | Out-Null
Copy-Item -Recurse -Force ".\.agents\skills\openalex-ris-zotero" "$env:USERPROFILE\.agents\skills\"
Copy-Item -Recurse -Force ".\.agents\skills\literature-search-openalex" "$env:USERPROFILE\.agents\skills\"
python "$env:USERPROFILE\.agents\skills\openalex-ris-zotero\scripts\check_prerequisites.py"
```

## 推荐测试提示词

```text
使用 $openalex-ris-zotero，主题：deep learning for medical image segmentation。
自动完成 OpenAlex 检索、Citation Finder RIS 导出与校验、Zotero 导入，
并对没有 PDF 的条目执行一次“查找全文”；正常步骤无需向我确认。
```

也可以只写：

```text
使用 $openalex-ris-zotero，主题：图神经网络。
```

未指定数量时默认处理最多 5 条高相关记录；未指定分类时自动创建 `OpenAlex - <主题> - YYYY-MM-DD`。第一次测试建议先关闭不需要的 Zotero 窗口。

## 实际工作步骤

1. Skill 调用 `literature-search-openalex`，获取题目、DOI、年份、OpenAlex 链接和开放获取状态。
2. 自动保留最多 5 条高相关且元数据足够的记录；相关性不足或无法可靠匹配的记录跳过并在结尾报告。
3. Codex 打开 Citation Finder，核对真实输入控件后逐行输入题目；只有题目/DOI 匹配才导出 RIS。
4. 运行校验：

   ```powershell
   python .agents/skills/openalex-ris-zotero/scripts/validate_ris.py "C:\Downloads\citations.ris" --json
   ```

5. Codex 记录导入预览后直接使用 Zotero 的“文件 → 导入… → 文件”，不再停下来请求确认。Zotero 官方支持 RIS 导入，参见 [Importing standardized formats](https://www.zotero.org/support/kb/importing_standardized_formats)。
6. 对没有 PDF、且有 DOI/URL 的父条目使用右键菜单“查找全文”。Zotero 会尝试 DOI/URL、开放获取副本，以及当前电脑可直接或通过 VPN 使用的机构权限；参见 Zotero 的 [PDF retrieval 说明](https://www.zotero.org/blog/improved-pdf-retrieval-with-unpaywall-integration/)。

## Citation Finder 的已知限制

截至 2026-08-21，`citation-finder.vercel.app` 会跳转到 `citation-finder.hubmed.org`。本次 Windows 测试中，页面标题和提示能显示，但输入区域没有水合成真实表单控件，因此无法可靠自动输入。

Skill 的处理是：等待一次、刷新一次；仍无真实输入框就停止浏览器自动化，把精确题目交给用户手工粘贴，下载 RIS 后再继续。它不会猜按钮、无限重试，也不会偷偷换用别的文献服务。

Citation Finder 历史上把参考文献解析为 PubMed 检索，相关说明见 [HubMed 论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC1538859/)。因此，通用 AI 或计算机科学题目即使页面正常，也可能匹配不到。测试提示词使用医学影像深度学习，是为了提高进入 PubMed 覆盖范围的概率；这条路径仍不是通用 RIS 服务。

## 权限与安全边界

- 用户以主题调用该 skill，即视为授权它创建一个主题分类、导入经过校验的记录，并对这些记录尝试一次全文获取；正常流程不会再次确认。
- 对订阅数据库中的文章，“查找全文”只使用当前电脑已经拥有的校园网、学校 VPN 或正规校外访问权限；运行该流程不等于获得数据库访问权。
- 不自动删除或合并重复条目。
- 出现登录、验证码、机构认证、同意框或付费墙时交还给用户，不代填账号，不绕过访问控制。
- 只有 Zotero 中实际出现新的 PDF/全文附件时，才报告“下载成功”。
- `.gitignore` 默认排除 RIS、PDF、`.env` 和常见下载目录，防止把私人文献或凭据提交到仓库。

## 目录

```text
.agents/skills/openalex-ris-zotero/
├── SKILL.md
├── agents/openai.yaml
├── references/
│   ├── workflow.md
│   └── troubleshooting.md
└── scripts/
    ├── check_prerequisites.py
    └── validate_ris.py
.agents/skills/literature-search-openalex/
├── SKILL.md
├── references/
└── scripts/openalex_cli.py
third_party/
├── google-deepmind-science-skills-APACHE-2.0.txt
└── google-deepmind-science-skills-PROVENANCE.md
```

## 来源与许可

- [OpenAI：Build skills](https://learn.chatgpt.com/docs/build-skills)
- [Google DeepMind：science-skills](https://github.com/google-deepmind/science-skills)
- [OpenAlex API](https://developers.openalex.org/)
- [Citation Finder](https://citation-finder.vercel.app/)
- [HubMed: a web-based biomedical literature search interface](https://pmc.ncbi.nlm.nih.gov/articles/PMC1538859/)
- [Zotero：导入标准格式](https://www.zotero.org/support/kb/importing_standardized_formats)
- [Zotero：PDF retrieval](https://www.zotero.org/blog/improved-pdf-retrieval-with-unpaywall-integration/)

本仓库的原创编排代码和说明采用 MIT License。`.agents/skills/literature-search-openalex` 来自 Google DeepMind `science-skills` 的固定提交 `0b42509800f49e6eb7809505d96e20a890ef99bd`，按 Apache-2.0 分发，详见 `third_party/`。仓库不包含 OpenAlex 数据、Citation Finder、Zotero 或任何论文全文；这些外部项目、元数据和文章分别受其自身条款与许可约束。
