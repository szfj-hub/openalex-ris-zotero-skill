# OpenAlex → Crossref RIS → Zotero Codex Skill

这是一个可公开分享的双-skill Codex 工作流。用户只需给出研究主题，Codex 会调用 literature-search-openalex 检索论文，通过 DOI 或严格题目匹配从 Crossref 获取元数据，生成并校验标准 RIS；如果用户要求，再导入本机 Zotero，并在经过验证的导入范围内批量尝试“查找全文”。

正常流程不需要用户逐篇选择或进行例行确认，也不需要自建论文数据库或 Crossref API Key。

~~~text
OpenAlex：主题 → 题目/DOI
        ↓ 自动筛选，最多 5 条
Crossref：DOI 精确解析 / 题目+年份唯一匹配
        ↓ 原子生成并校验
标准 RIS 文件
        ↓ 用户要求时才继续
Zotero 官方导入向导
        ↓ 限定到刚导入的父条目
一次批量“查找全文”
~~~

## 这次修正了什么

- Citation Finder 不再是必经步骤。它的网页控件失效时，不会阻断 DOI 已验证的记录。
- 新增零第三方依赖的 build_ris_from_openalex.py，直接读取 OpenAlex CLI JSON，调用公开 Crossref REST API 并生成一个多记录 RIS。
- DOI 缺失时允许进行最多 5 个 Crossref 题目候选的严格匹配；只有唯一题目匹配，并优先满足同年份时才接受。
- RIS 按批次原子写入：任何选中记录出现 DOI/题目不一致、请求失败或结果歧义，都不会留下看似成功的部分文件。
- Zotero 控制改为“精确选择窗口 → 观察 → 单次动作 → 立即刷新”，不复用旧窗口句柄、元素编号、截图 ID 或坐标。
- 默认导入“我的文库”，不再默认创建容易输错名称的分类。只有用户明确指定时才创建分类，并且必须在提交前看到正确名称。
- “查找全文”优先批量执行一次，但只有当前列表已确认恰好包含刚导入记录时才能 Ctrl+A；否则退回逐条处理，避免影响整个文库。

## 前置条件

1. Codex Desktop；导入 Zotero 时需要可用的 Computer Use。
2. Zotero Desktop 已安装、解锁，并有可定位的主窗口。
3. 同时部署本仓库的两个 skill：
   - .agents/skills/openalex-ris-zotero
   - .agents/skills/literature-search-openalex
4. Python 3.10+ 和 uv。
5. 网络可以访问 OpenAlex 与 Crossref 公共元数据接口。
6. 只有使用可选 Citation Finder 恢复路径时才需要 Browser/Chrome Control。
7. 使用 OpenAlex 前阅读 [OpenAlex API 文档与条款](https://developers.openalex.org/)，并逐篇检查论文许可。

## 安装

把仓库链接和下面的内容发给另一台电脑上的 Codex：

~~~text
请部署 https://github.com/szfj-hub/openalex-ris-zotero-skill 。
使用 $skill-installer，同时安装以下两个路径：
1. .agents/skills/openalex-ris-zotero
2. .agents/skills/literature-search-openalex
不要覆盖已经存在的 skill。安装后运行
openalex-ris-zotero/scripts/check_prerequisites.py，
确认两个 SKILL.md、Crossref RIS builder、Python 3.10+ 和 uv 都可用。
不要索取、复制或打印 API Key。
~~~

也可以克隆仓库后直接在仓库根目录使用：

~~~powershell
git clone https://github.com/szfj-hub/openalex-ris-zotero-skill.git
cd openalex-ris-zotero-skill
python .agents/skills/openalex-ris-zotero/scripts/check_prerequisites.py
~~~

新安装的 skill 通常在下一轮对话可用；必要时重新打开 Codex。

## 推荐测试提示词

只测试检索和 RIS：

~~~text
使用 $openalex-ris-zotero，主题：deep learning for medical image segmentation。
自动完成 OpenAlex 检索、Crossref RIS 生成与校验，把 RIS 文件给我；
不要打开 Zotero，不要获取全文。
~~~

完整流程：

~~~text
使用 $openalex-ris-zotero，主题：图神经网络。
自动完成 OpenAlex 检索、RIS 生成与校验、Zotero 导入，
并在刚导入的记录范围内批量执行一次“查找全文”；正常步骤无需向我确认。
~~~

未指定数量时最多处理 5 条。未指定 Zotero 分类时导入“我的文库”，不会自动新建主题分类。

## OpenAlex → RIS

OpenAlex 检索结果保存为 JSON 后，运行：

~~~powershell
python .agents/skills/openalex-ris-zotero/scripts/build_ris_from_openalex.py openalex-results.json citations.ris --limit 5
python .agents/skills/openalex-ris-zotero/scripts/validate_ris.py citations.ris --json
~~~

Builder 会输出 JSON 报告，列出实际记录数、题目、DOI、OpenAlex URL、Crossref URL 和解析方式。RIS 只包含经过题目/DOI 核对的书目信息，不包含 PDF、本地附件路径或 L1-L4 字段。

Crossref 官方说明其 REST API 可公开使用且普通查询无需注册，参见 [REST API](https://support.crossref.org/hc/en-us/articles/214320426-REST-API) 与 [API 使用建议](https://www.crossref.org/documentation/retrieve-metadata/rest-api/tips-for-using-the-crossref-rest-api/)。

## Citation Finder：仅作为可选恢复

当 Crossref 无法解析某条记录，或用户明确指定 Citation Finder 时，Codex 可以打开 [Citation Finder](https://citation-finder.vercel.app/)。

该网站的辅助功能语义可能不完整，所以可以根据最新截图点击可见输入区域并粘贴精确题目；但粘贴后必须立即确认文字确实出现，并且存在可见的下一步/导出控件。等待一次、刷新一次后仍无反应就停止这一分支。不得猜私有接口、无限点击或把未匹配记录写入 RIS。

Citation Finder 失败不会使已经由 Crossref 验证的记录失效。

## Zotero 控制方法

导入前必须先通过 validate_ris.py：

- 存在完整 TY 到 ER 记录。
- 记录数量与生成报告一致。
- 标题和 DOI 对应 OpenAlex 选择结果。
- 不存在未经审查的 L1-L4 链接或附件字段。

随后使用 Zotero 官方“文件 → 导入…”路径：

1. 重新列出应用和窗口，按 Zotero 应用标识和精确标题选择唯一主窗口。
2. 每次界面变化只执行一个动作，并立即重新获取状态。
3. 导入窗口、系统文件选择器或其他模态层出现后，重新选择当前窗口/最高层状态，不复用旧元素或坐标。
4. 输入 RIS 路径前确认“文件名”编辑框确实获得焦点。
5. 未指定分类时取消“放入新分类”选项。
6. 必须看到“已导入 N 个条目”，或在主列表中核对出相同数量、题目和 DOI，才能报告导入成功。

全文获取优先采用批量方法：只有当前列表已经确认恰好是刚导入的父条目时，才 Ctrl+A，并核对“已选择 N 个条目”后右键一次“查找全文”。如果当前列表混有其他文献，禁止全选，改为逐条处理预期题目。

完整控制规则见 [.agents/skills/openalex-ris-zotero/references/zotero-computer-use.md](.agents/skills/openalex-ris-zotero/references/zotero-computer-use.md)。

## 校园网和数据库权限

OpenAlex 检索、Crossref 元数据、RIS 生成与 Zotero 导入通常不依赖校园网。开放获取论文也可能在普通网络直接下载。

下载学校订阅数据库中的全文时，当前电脑必须已经拥有相应权限，并处于校园网环境，或连接学校认可的 VPN/校外访问系统。校园网不代表学校订阅了所有论文；Skill 不会创建权限、索取机构账号、代登录或绕过付费墙。

## 权限与安全边界

- RIS-only 请求不会打开或修改 Zotero。
- 完整流程请求只授权导入该次经过校验的记录，以及对该批记录执行一次全文查找。
- 不自动删除、移动或合并重复条目。
- 登录、验证码、机构认证、同意页面和付费墙交还用户处理。
- 只有 Zotero 中实际出现新 PDF/全文附件时才报告 downloaded。
- .gitignore 排除 RIS、PDF、环境文件和常见下载目录，防止提交私人文献或凭据。

## 目录

~~~text
.agents/skills/openalex-ris-zotero/
├── SKILL.md
├── agents/openai.yaml
├── references/
│   ├── workflow.md
│   ├── zotero-computer-use.md
│   └── troubleshooting.md
└── scripts/
    ├── build_ris_from_openalex.py
    ├── check_prerequisites.py
    └── validate_ris.py
.agents/skills/literature-search-openalex/
├── SKILL.md
├── references/
└── scripts/openalex_cli.py
third_party/
├── google-deepmind-science-skills-APACHE-2.0.txt
└── google-deepmind-science-skills-PROVENANCE.md
~~~

## 来源与许可

- [Google DeepMind science-skills](https://github.com/google-deepmind/science-skills)
- [OpenAlex API](https://developers.openalex.org/)
- [Crossref REST API](https://support.crossref.org/hc/en-us/articles/214320426-REST-API)
- [Citation Finder](https://citation-finder.vercel.app/)
- [Zotero：导入标准格式](https://www.zotero.org/support/kb/importing_standardized_formats)
- [Zotero：PDF retrieval](https://www.zotero.org/blog/improved-pdf-retrieval-with-unpaywall-integration/)

本仓库的原创编排代码和说明采用 MIT License。literature-search-openalex 来自 Google DeepMind science-skills 的固定提交 0b42509800f49e6eb7809505d96e20a890ef99bd，按 Apache-2.0 分发，详见 third_party/。仓库不包含 OpenAlex/Crossref 数据、Zotero 数据库或论文全文。
