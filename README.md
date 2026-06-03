<p align="center">
  <a href="#chinese">简体中文</a> |
  <a href="#traditional-chinese">繁體中文</a> |
  <a href="#english">English</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-blue.svg" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License">
  <img src="https://img.shields.io/badge/Tests-Passing-brightgreen.svg" alt="Tests Passing">
  <img src="https://img.shields.io/badge/Dependencies-Zero-orange.svg" alt="Zero Dependencies">
  <img src="https://img.shields.io/badge/Platforms-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg" alt="Cross Platform">
</p>

---

<a id="chinese"></a>

# LockLens

> 轻量级终端依赖锁文件智能分析引擎

## 🎉 项目介绍

LockLens 是一款专为开发者打造的轻量级终端工具，能够智能解析和分析各类编程语言的依赖锁文件。无论你的技术栈是 JavaScript、Python、Ruby、Rust、Go 还是 Java，LockLens 都能帮你快速洞察项目依赖的全貌。

在日常开发中，我们经常需要回答这些问题：项目里到底引入了多少依赖？有没有过时的包需要升级？是否存在已知的安全漏洞？不同版本的锁文件之间到底改了什么？这些看似简单的问题，在没有趁手工具的情况下往往需要耗费大量时间去手动排查。

LockLens 正是为了解决这些痛点而诞生的。它零外部依赖、纯 Python 实现，一条命令即可完成从扫描、分析到生成报告的全流程。无论是个人项目的日常维护，还是团队级别的批量安全审计，LockLens 都能游刃有余。

**核心亮点：**

- 支持 **14 种**主流锁文件格式，覆盖前端、后端、系统级编程语言
- 提供 **9 个** CLI 子命令，满足从基础分析到深度审计的各类需求
- 集成 **OSV.dev** 安全漏洞数据库，实时检测已知漏洞
- 支持 **JSON / Markdown / HTML / CSV** 四种报告输出格式
- 纯 Python 3.8+ 实现，**零外部依赖**，安装即用
- 跨平台支持 Windows、macOS、Linux

## ✨ 核心特性

### 🔍 全格式解析引擎

LockLens 内置了针对 14 种主流锁文件格式的专用解析器，每种格式都经过精心适配，能够准确提取依赖名称、版本号、来源渠道等关键信息。

| 锁文件 | 语言 / 生态 | 格式类型 |
|--------|------------|---------|
| `package-lock.json` | JavaScript (npm) | JSON |
| `yarn.lock` | JavaScript (Yarn) | YAML-like |
| `pnpm-lock.yaml` | JavaScript (pnpm) | YAML |
| `requirements.txt` | Python (pip) | 纯文本 |
| `Pipfile.lock` | Python (Pipenv) | JSON / TOML |
| `poetry.lock` | Python (Poetry) | TOML-like |
| `Gemfile.lock` | Ruby (Bundler) | 纯文本 |
| `Cargo.lock` | Rust (Cargo) | TOML |
| `go.sum` | Go Modules | 纯文本 |
| `composer.lock` | PHP (Composer) | JSON |
| `pom.xml` | Java (Maven) | XML |
| `build.gradle` | Java (Gradle) | Groovy DSL |
| `gradle.lockfile` | Java (Gradle) | 纯文本 |

### 🛡️ 安全漏洞扫描

通过集成 [OSV.dev](https://osv.dev/) 开源漏洞数据库，LockLens 能自动检测项目中所有依赖的已知安全漏洞，并给出严重等级和修复建议。支持在线和离线两种扫描模式。

### 🌳 依赖树可视化

以直观的树状结构展示依赖关系层级，支持自定义显示深度、隐藏版本号、扁平化列表等多种视图模式，帮助你快速理解复杂的依赖网络。

### 📋 许可证合规检查

自动识别项目中所有依赖的开源许可证类型，按宽松许可、Copyleft 许可、未知许可进行分类汇总，让许可证合规审查变得轻松高效。

### 📊 多格式报告生成

支持将分析结果导出为 JSON（便于程序处理）、Markdown（便于文档集成）、HTML（便于分享展示）和 CSV（便于表格分析）四种格式，满足不同场景的输出需求。

### 🔃 锁文件差异对比

精确对比两个锁文件之间的差异，清晰展示新增、删除、版本变更的依赖项，是版本发布前 review 的得力助手。

### 📦 批量项目扫描

一键扫描指定目录下的所有项目，自动识别其中的锁文件并逐一分析，特别适合团队级别的依赖管理和安全巡检。

### 🔍 重复依赖检测

自动发现项目中同一包名的不同版本共存的情况，帮助识别潜在的版本冲突风险。

## 🚀 快速开始

### 环境要求

- Python 3.8 或更高版本
- 无需安装任何第三方依赖

### 安装方式

**方式一：通过 pip 安装（推荐）**

```bash
pip install locklens
```

**方式二：从源码安装**

```bash
git clone https://github.com/USER/LockLens.git
cd LockLens
pip install -e .
```

**方式三：安装开发版本（含测试依赖）**

```bash
git clone https://github.com/USER/LockLens.git
cd LockLens
pip install -e ".[dev]"
```

### 验证安装

```bash
locklens --version
# 输出: LockLens v1.0.0
```

### 三分钟上手

```bash
# 1. 扫描当前项目的所有锁文件
locklens scan .

# 2. 分析某个具体的锁文件
locklens analyze package-lock.json

# 3. 检查是否存在安全漏洞
locklens audit package-lock.json

# 4. 生成一份 HTML 格式的分析报告
locklens report yarn.lock -f html -o report.html
```

## 📖 详细使用指南

### `scan` — 扫描项目目录

自动发现并识别指定目录中的所有锁文件，快速了解项目使用了哪些包管理器。

```bash
locklens scan <path>          # 扫描指定目录
locklens scan . --no-color    # 禁用彩色输出
```

输出示例：
```
  🔍 Scanning directory: /home/user/my-project
  ──────────────────────────────────────────────────

  ✅ package-lock.json - 487 dependencies (npm)
  ✅ requirements.txt - 23 dependencies (pip)

  ⭐ Found 2 lock file(s)
```

### `analyze` — 深度分析锁文件

对指定锁文件进行全面解析，输出依赖总数、直接依赖与间接依赖的分布、版本分布统计等信息。

```bash
locklens analyze <lockfile>       # 文本格式输出
locklens analyze <lockfile> --json  # JSON 格式输出
```

### `outdated` — 检查过时依赖

逐一检查锁文件中记录的每个依赖是否已有更新版本，帮助你保持项目的依赖新鲜度。

```bash
locklens outdated <lockfile>           # 在线检查（默认）
locklens outdated <lockfile> --no-remote  # 离线模式，仅本地判断
```

### `audit` — 安全漏洞扫描

基于 OSV.dev 数据库对锁文件中的所有依赖进行安全漏洞扫描，输出漏洞详情和修复建议。

```bash
locklens audit <lockfile>          # 标准扫描
locklens audit <lockfile> -v       # 显示详细扫描过程
```

### `tree` — 依赖树可视化

以树状结构展示依赖的层级关系，支持多种自定义选项。

```bash
locklens tree <lockfile>               # 默认树状展示（最大深度 5）
locklens tree <lockfile> -d 3         # 限制显示深度为 3 层
locklens tree <lockfile> --no-versions # 隐藏版本号
locklens tree <lockfile> --flat        # 扁平列表展示
```

### `licenses` — 许可证合规检查

自动识别并分类所有依赖的许可证信息。

```bash
locklens licenses <lockfile>
```

输出会将许可证分为四类：
- **宽松许可**（Permissive）：MIT、Apache-2.0、BSD 等
- **Copyleft 许可**：GPL 系列、MPL 等
- **未知许可**：未明确声明许可证的包
- **专有许可**：明确声明为专有的包

### `diff` — 锁文件差异对比

精确对比两个锁文件之间的差异变化。

```bash
locklens diff <file1> <file2>
# 例如：
locklens diff package-lock-v1.json package-lock-v2.json
```

### `report` — 生成分析报告

将分析结果导出为指定格式的报告文件。

```bash
locklens report <lockfile> -f json          # JSON 报告
locklens report <lockfile> -f md            # Markdown 报告
locklens report <lockfile> -f html -o report.html  # HTML 报告（指定输出路径）
locklens report <lockfile> -f csv           # CSV 报告
```

### `list` — 查看支持的格式

列出 LockLens 当前支持的所有锁文件格式。

```bash
locklens list
```

## 💡 设计思路与迭代规划

### 设计哲学

LockLens 的设计遵循以下核心原则：

1. **零依赖原则**：不引入任何第三方 Python 库，确保安装即用、环境干净，避免依赖冲突。
2. **格式专精**：为每种锁文件格式编写专用解析器，而非使用通用的模糊匹配，确保解析的准确性和完整性。
3. **渐进式信息呈现**：从快速扫描到深度分析，从单文件到批量处理，用户可以按需选择信息粒度。
4. **终端优先**：所有功能均可在终端中完成，输出经过精心排版，支持彩色高亮和表格对齐。
5. **离线友好**：核心解析和分析功能完全离线可用，网络请求仅用于版本检查和漏洞扫描等可选功能。

### 架构概览

```
locklens/
├── cli.py              # CLI 入口，命令路由与参数解析
├── core/
│   ├── parser.py       # 解析引擎，统一调度各格式解析器
│   ├── analyzer.py     # 依赖分析，过时检查，许可证分类
│   ├── scanner.py      # 安全漏洞扫描（OSV.dev）
│   ├── visualizer.py   # 依赖树可视化
│   ├── differ.py       # 锁文件差异对比
│   └── reporter.py     # 多格式报告生成
├── parsers/            # 各格式专用解析器
│   ├── npm.py          # package-lock.json
│   ├── yarn.py         # yarn.lock
│   ├── pnpm.py         # pnpm-lock.yaml
│   ├── pip.py          # requirements.txt
│   ├── pipenv.py       # Pipfile.lock
│   ├── poetry.py       # poetry.lock
│   ├── gem.py          # Gemfile.lock
│   ├── cargo.py        # Cargo.lock
│   ├── gomod.py        # go.sum
│   ├── composer.py     # composer.lock
│   ├── maven.py        # pom.xml
│   └── gradle.py       # build.gradle / gradle.lockfile
└── utils/
    ├── colors.py       # 终端彩色输出与表格排版
    └── network.py      # 网络请求工具
```

### 迭代规划

**v1.0（当前版本）**
- 14 种锁文件格式解析
- 9 个 CLI 子命令
- OSV.dev 安全漏洞扫描
- 四种报告格式输出
- 依赖树可视化

**v1.1（规划中）**
- 支持 `pubspec.lock`（Dart/Flutter）和 `mix.lock`（Elixir）
- 增加交互式 TUI 模式
- 支持自定义许可证策略规则文件

**v1.2（远期规划）**
- 支持 CI/CD 集成（GitHub Actions、GitLab CI）
- 提供 Web Dashboard 可视化界面
- 支持依赖变更历史追踪

## 📦 打包与部署指南

### 使用 setuptools 构建

```bash
# 安装构建工具
pip install setuptools wheel

# 构建 sdist 和 wheel
python setup.py sdist bdist_wheel

# 构建产物位于 dist/ 目录
ls dist/
# locklens-1.0.0-py3-none-any.whl
# locklens-1.0.0.tar.gz
```

### 使用 build 模块构建（推荐）

```bash
pip install build
python -m build

# 构建产物位于 dist/ 目录
```

### 发布到 PyPI

```bash
# 安装 Twine
pip install twine

# 检查包的元数据
twine check dist/*

# 上传到 PyPI（正式）
twine upload dist/*

# 上传到 TestPyPI（测试）
twine upload --repository testpypi dist/*
```

### 使用 Makefile 快捷操作

项目内置了 Makefile，提供以下常用操作：

```bash
make install      # 以开发模式安装
make dev          # 安装含测试依赖
make test         # 运行测试
make test-cov     # 运行测试并生成覆盖率报告
make lint         # 代码语法检查
make clean        # 清理构建产物
make uninstall    # 卸载 locklens
```

### Docker 部署

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install -e .
ENTRYPOINT ["locklens"]
```

```bash
docker build -t locklens .
docker run --rm -v $(pwd):/workspace locklens scan /workspace
```

## 🤝 贡献指南

我们欢迎并感谢每一位贡献者！无论是提交 Bug 报告、改进文档，还是贡献新功能，都是对项目的宝贵支持。

### 贡献流程

1. **Fork** 本仓库到你的 GitHub 账号
2. **Clone** 你 fork 的仓库到本地：`git clone https://github.com/YOUR_USERNAME/LockLens.git`
3. 创建功能分支：`git checkout -b feature/your-feature-name`
4. 安装开发依赖：`pip install -e ".[dev]"`
5. 编写代码并确保通过测试：`make test`
6. 提交变更：`git commit -m "feat: add your feature description"`
7. 推送到远程：`git push origin feature/your-feature-name`
8. 创建 **Pull Request**

### 开发规范

- 代码需兼容 Python 3.8+
- 遵循 PEP 8 编码风格
- 为新增功能编写对应的单元测试
- 提交信息遵循 [Conventional Commits](https://www.conventionalcommits.org/) 规范
- 新增锁文件格式解析器时，请在 `locklens/parsers/` 目录下创建独立的解析模块

### 提交 Bug 报告

请通过 GitHub Issues 提交 Bug 报告，并尽量包含以下信息：

- LockLens 版本号（`locklens --version`）
- 操作系统和 Python 版本
- 复现问题的最小示例
- 完整的错误输出信息

## 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。

```
MIT License

Copyright (c) 2024 LockLens Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

<a id="traditional-chinese"></a>

# LockLens

> 輕量級終端依賴鎖檔案智慧分析引擎

## 🎉 專案介紹

LockLens 是一款專為開發者打造的輕量級終端工具，能夠智慧解析與分析各類程式語言的依賴鎖檔案。無論你的技術棧是 JavaScript、Python、Ruby、Rust、Go 還是 Java，LockLens 都能幫你快速洞察專案依賴的全貌。

在日常開發中，我們經常需要回答這些問題：專案裡到底引入了多少依賴？有沒有過時的套件需要升級？是否存在已知的安全漏洞？不同版本的鎖檔案之間到底改了什麼？這些看似簡單的問題，在沒有趁手工具的情況下往往需要耗費大量時間去手動排查。

LockLens 正是為了解決這些痛點而誕生的。它零外部依賴、純 Python 實作，一條指令即可完成從掃描、分析到產生報告的全流程。無論是個人專案的日常維護，還是團隊級別的批次安全審計，LockLens 都能遊刃有餘。

**核心亮點：**

- 支援 **14 種**主流鎖檔案格式，涵蓋前端、後端、系統級程式語言
- 提供 **9 個** CLI 子指令，滿足從基礎分析到深度審計的各類需求
- 整合 **OSV.dev** 安全漏洞資料庫，即時偵測已知漏洞
- 支援 **JSON / Markdown / HTML / CSV** 四種報告輸出格式
- 純 Python 3.8+ 實作，**零外部依賴**，安裝即用
- 跨平台支援 Windows、macOS、Linux

## ✨ 核心特性

### 🔍 全格式解析引擎

LockLens 內建了針對 14 種主流鎖檔案格式的專用解析器，每種格式都經過精心調校，能夠準確提取依賴名稱、版本號、來源管道等關鍵資訊。

| 鎖檔案 | 語言 / 生態系 | 格式類型 |
|--------|-------------|---------|
| `package-lock.json` | JavaScript (npm) | JSON |
| `yarn.lock` | JavaScript (Yarn) | YAML-like |
| `pnpm-lock.yaml` | JavaScript (pnpm) | YAML |
| `requirements.txt` | Python (pip) | 純文字 |
| `Pipfile.lock` | Python (Pipenv) | JSON / TOML |
| `poetry.lock` | Python (Poetry) | TOML-like |
| `Gemfile.lock` | Ruby (Bundler) | 純文字 |
| `Cargo.lock` | Rust (Cargo) | TOML |
| `go.sum` | Go Modules | 純文字 |
| `composer.lock` | PHP (Composer) | JSON |
| `pom.xml` | Java (Maven) | XML |
| `build.gradle` | Java (Gradle) | Groovy DSL |
| `gradle.lockfile` | Java (Gradle) | 純文字 |

### 🛡️ 安全漏洞掃描

透過整合 [OSV.dev](https://osv.dev/) 開源漏洞資料庫，LockLens 能自動偵測專案中所有依賴的已知安全漏洞，並給出嚴重等級和修復建議。支援線上和離線兩種掃描模式。

### 🌳 依賴樹視覺化

以直觀的樹狀結構展示依賴關係層級，支援自訂顯示深度、隱藏版本號、扁平化清單等多種檢視模式，幫助你快速理解複雜的依賴網路。

### 📋 授權條款合規檢查

自動識別專案中所有依賴的開源授權條款類型，按寬鬆授權、Copyleft 授權、未知授權進行分類彙總，讓授權條款合規審查變得輕鬆高效。

### 📊 多格式報告產生

支援將分析結果匯出為 JSON（便於程式處理）、Markdown（便於文件整合）、HTML（便於分享展示）和 CSV（便於表格分析）四種格式，滿足不同場景的輸出需求。

### 🔃 鎖檔案差異對比

精確對比兩個鎖檔案之間的差異，清晰展示新增、刪除、版本變更的依賴項，是版本發布前 review 的得力助手。

### 📦 批次專案掃描

一鍵掃描指定目錄下的所有專案，自動識別其中的鎖檔案並逐一分析，特別適合團隊級別的依賴管理和安全巡檢。

### 🔍 重複依賴偵測

自動發現專案中同一套件名的不同版本共存的情況，幫助識別潛在的版本衝突風險。

## 🚀 快速開始

### 環境需求

- Python 3.8 或更高版本
- 無須安裝任何第三方依賴

### 安裝方式

**方式一：透過 pip 安裝（推薦）**

```bash
pip install locklens
```

**方式二：從原始碼安裝**

```bash
git clone https://github.com/USER/LockLens.git
cd LockLens
pip install -e .
```

**方式三：安裝開發版本（含測試依賴）**

```bash
git clone https://github.com/USER/LockLens.git
cd LockLens
pip install -e ".[dev]"
```

### 驗證安裝

```bash
locklens --version
# 輸出: LockLens v1.0.0
```

### 三分鐘上手

```bash
# 1. 掃描目前專案的所有鎖檔案
locklens scan .

# 2. 分析某個具體的鎖檔案
locklens analyze package-lock.json

# 3. 檢查是否存在安全漏洞
locklens audit package-lock.json

# 4. 產生一份 HTML 格式的分析報告
locklens report yarn.lock -f html -o report.html
```

## 📖 詳細使用指南

### `scan` — 掃描專案目錄

自動發現並識別指定目錄中的所有鎖檔案，快速了解專案使用了哪些套件管理器。

```bash
locklens scan <path>          # 掃描指定目錄
locklens scan . --no-color    # 停用彩色輸出
```

### `analyze` — 深度分析鎖檔案

對指定鎖檔案進行全面解析，輸出依賴總數、直接依賴與間接依賴的分布、版本分布統計等資訊。

```bash
locklens analyze <lockfile>       # 文字格式輸出
locklens analyze <lockfile> --json  # JSON 格式輸出
```

### `outdated` — 檢查過時依賴

逐一檢查鎖檔案中記錄的每個依賴是否已有更新版本，幫助你保持專案的依賴新鮮度。

```bash
locklens outdated <lockfile>           # 線上檢查（預設）
locklens outdated <lockfile> --no-remote  # 離線模式，僅本地判斷
```

### `audit` — 安全漏洞掃描

基於 OSV.dev 資料庫對鎖檔案中的所有依賴進行安全漏洞掃描，輸出漏洞詳情和修復建議。

```bash
locklens audit <lockfile>          # 標準掃描
locklens audit <lockfile> -v       # 顯示詳細掃描過程
```

### `tree` — 依賴樹視覺化

以樹狀結構展示依賴的層級關係，支援多種自訂選項。

```bash
locklens tree <lockfile>               # 預設樹狀展示（最大深度 5）
locklens tree <lockfile> -d 3         # 限制顯示深度為 3 層
locklens tree <lockfile> --no-versions # 隱藏版本號
locklens tree <lockfile> --flat        # 扁平清單展示
```

### `licenses` — 授權條款合規檢查

自動識別並分類所有依賴的授權條款資訊。

```bash
locklens licenses <lockfile>
```

輸出會將授權條款分為四類：
- **寬鬆授權**（Permissive）：MIT、Apache-2.0、BSD 等
- **Copyleft 授權**：GPL 系列、MPL 等
- **未知授權**：未明確宣告授權條款的套件
- **專有授權**：明確宣告為專有的套件

### `diff` — 鎖檔案差異對比

精確對比兩個鎖檔案之間的差異變化。

```bash
locklens diff <file1> <file2>
# 例如：
locklens diff package-lock-v1.json package-lock-v2.json
```

### `report` — 產生分析報告

將分析結果匯出為指定格式的報告檔案。

```bash
locklens report <lockfile> -f json          # JSON 報告
locklens report <lockfile> -f md            # Markdown 報告
locklens report <lockfile> -f html -o report.html  # HTML 報告（指定輸出路徑）
locklens report <lockfile> -f csv           # CSV 報告
```

### `list` — 查看支援的格式

列出 LockLens 目前支援的所有鎖檔案格式。

```bash
locklens list
```

## 💡 設計思路與迭代規劃

### 設計哲學

LockLens 的設計遵循以下核心原則：

1. **零依賴原則**：不引入任何第三方 Python 函式庫，確保安裝即用、環境乾淨，避免依賴衝突。
2. **格式專精**：為每種鎖檔案格式編寫專用解析器，而非使用通用的模糊比對，確保解析的準確性和完整性。
3. **漸進式資訊呈現**：從快速掃描到深度分析，從單檔案到批次處理，使用者可以按需選擇資訊粒度。
4. **終端優先**：所有功能均可在終端中完成，輸出經過精心排版，支援彩色高亮和表格對齊。
5. **離線友善**：核心解析和分析功能完全離線可用，網路請求僅用於版本檢查和漏洞掃描等可選功能。

### 架構概覽

```
locklens/
├── cli.py              # CLI 入口，指令路由與參數解析
├── core/
│   ├── parser.py       # 解析引擎，統一調度各格式解析器
│   ├── analyzer.py     # 依賴分析，過時檢查，授權條款分類
│   ├── scanner.py      # 安全漏洞掃描（OSV.dev）
│   ├── visualizer.py   # 依賴樹視覺化
│   ├── differ.py       # 鎖檔案差異對比
│   └── reporter.py     # 多格式報告產生
├── parsers/            # 各格式專用解析器
│   ├── npm.py          # package-lock.json
│   ├── yarn.py         # yarn.lock
│   ├── pnpm.py         # pnpm-lock.yaml
│   ├── pip.py          # requirements.txt
│   ├── pipenv.py       # Pipfile.lock
│   ├── poetry.py       # poetry.lock
│   ├── gem.py          # Gemfile.lock
│   ├── cargo.py        # Cargo.lock
│   ├── gomod.py        # go.sum
│   ├── composer.py     # composer.lock
│   ├── maven.py        # pom.xml
│   └── gradle.py       # build.gradle / gradle.lockfile
└── utils/
    ├── colors.py       # 終端彩色輸出與表格排版
    └── network.py      # 網路請求工具
```

### 迭代規劃

**v1.0（目前版本）**
- 14 種鎖檔案格式解析
- 9 個 CLI 子指令
- OSV.dev 安全漏洞掃描
- 四種報告格式輸出
- 依賴樹視覺化

**v1.1（規劃中）**
- 支援 `pubspec.lock`（Dart/Flutter）和 `mix.lock`（Elixir）
- 增加互動式 TUI 模式
- 支援自訂授權條款策略規則檔案

**v1.2（遠期規劃）**
- 支援 CI/CD 整合（GitHub Actions、GitLab CI）
- 提供 Web Dashboard 視覺化介面
- 支援依賴變更歷史追蹤

## 📦 打包與部署指南

### 使用 setuptools 建置

```bash
# 安裝建置工具
pip install setuptools wheel

# 建置 sdist 和 wheel
python setup.py sdist bdist_wheel

# 建置產物位於 dist/ 目錄
ls dist/
# locklens-1.0.0-py3-none-any.whl
# locklens-1.0.0.tar.gz
```

### 使用 build 模組建置（推薦）

```bash
pip install build
python -m build

# 建置產物位於 dist/ 目錄
```

### 發布到 PyPI

```bash
# 安裝 Twine
pip install twine

# 檢查套件的元資料
twine check dist/*

# 上傳到 PyPI（正式）
twine upload dist/*

# 上傳到 TestPyPI（測試）
twine upload --repository testpypi dist/*
```

### 使用 Makefile 快捷操作

專案內建了 Makefile，提供以下常用操作：

```bash
make install      # 以開發模式安裝
make dev          # 安裝含測試依賴
make test         # 執行測試
make test-cov     # 執行測試並產生涵蓋率報告
make lint         # 程式碼語法檢查
make clean        # 清理建置產物
make uninstall    # 解除安裝 locklens
```

### Docker 部署

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install -e .
ENTRYPOINT ["locklens"]
```

```bash
docker build -t locklens .
docker run --rm -v $(pwd):/workspace locklens scan /workspace
```

## 🤝 貢獻指南

我們歡迎並感謝每一位貢獻者！無論是提交 Bug 回報、改進文件，還是貢獻新功能，都是對專案的寶貴支持。

### 貢獻流程

1. **Fork** 本儲存庫到你的 GitHub 帳號
2. **Clone** 你 fork 的儲存庫到本地：`git clone https://github.com/YOUR_USERNAME/LockLens.git`
3. 建立功能分支：`git checkout -b feature/your-feature-name`
4. 安裝開發依賴：`pip install -e ".[dev]"`
5. 撰寫程式碼並確保通過測試：`make test`
6. 提交變更：`git commit -m "feat: add your feature description"`
7. 推送到遠端：`git push origin feature/your-feature-name`
8. 建立 **Pull Request**

### 開發規範

- 程式碼需相容 Python 3.8+
- 遵循 PEP 8 編碼風格
- 為新增功能撰寫對應的單元測試
- 提交資訊遵循 [Conventional Commits](https://www.conventionalcommits.org/) 規範
- 新增鎖檔案格式解析器時，請在 `locklens/parsers/` 目錄下建立獨立的解析模組

### 提交 Bug 回報

請透過 GitHub Issues 提交 Bug 回報，並盡量包含以下資訊：

- LockLens 版本號（`locklens --version`）
- 作業系統和 Python 版本
- 重現問題的最小範例
- 完整的錯誤輸出資訊

## 📄 開源協議

本專案基於 [MIT License](LICENSE) 開源。

```
MIT License

Copyright (c) 2024 LockLens Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

<a id="english"></a>

# LockLens

> A lightweight terminal dependency lock file intelligent analysis engine

## 🎉 Project Introduction

LockLens is a lightweight terminal tool purpose-built for developers to intelligently parse and analyze dependency lock files across a wide range of programming languages. Whether your stack is JavaScript, Python, Ruby, Rust, Go, or Java, LockLens gives you a clear and comprehensive view of your project's dependency landscape.

In day-to-day development, we constantly face the same questions: How many dependencies does this project actually pull in? Are any of them outdated? Do any carry known security vulnerabilities? What exactly changed between two versions of a lock file? Without the right tooling, answering these seemingly simple questions can consume a disproportionate amount of time.

LockLens was born to solve exactly these pain points. Built with pure Python and zero external dependencies, it lets you go from scanning to analysis to report generation in a single command. Whether you are maintaining a personal project or running batch security audits across an entire organization, LockLens has you covered.

**Key highlights:**

- Supports **14** mainstream lock file formats, covering frontend, backend, and systems programming languages
- Provides **9** CLI subcommands, from basic analysis to deep security auditing
- Integrates the **OSV.dev** vulnerability database for real-time vulnerability detection
- Outputs reports in **JSON / Markdown / HTML / CSV** formats
- Pure Python 3.8+ implementation with **zero external dependencies** -- install and run
- Cross-platform support for Windows, macOS, and Linux

## ✨ Core Features

### 🔍 Universal Format Parsing Engine

LockLens ships with purpose-built parsers for 14 mainstream lock file formats. Each parser is carefully tailored to accurately extract dependency names, version numbers, source registries, and other critical metadata.

| Lock File | Language / Ecosystem | Format Type |
|-----------|---------------------|-------------|
| `package-lock.json` | JavaScript (npm) | JSON |
| `yarn.lock` | JavaScript (Yarn) | YAML-like |
| `pnpm-lock.yaml` | JavaScript (pnpm) | YAML |
| `requirements.txt` | Python (pip) | Plain text |
| `Pipfile.lock` | Python (Pipenv) | JSON / TOML |
| `poetry.lock` | Python (Poetry) | TOML-like |
| `Gemfile.lock` | Ruby (Bundler) | Plain text |
| `Cargo.lock` | Rust (Cargo) | TOML |
| `go.sum` | Go Modules | Plain text |
| `composer.lock` | PHP (Composer) | JSON |
| `pom.xml` | Java (Maven) | XML |
| `build.gradle` | Java (Gradle) | Groovy DSL |
| `gradle.lockfile` | Java (Gradle) | Plain text |

### 🛡️ Security Vulnerability Scanning

By integrating with the [OSV.dev](https://osv.dev/) open-source vulnerability database, LockLens automatically detects known security vulnerabilities across all dependencies in your project, providing severity ratings and remediation guidance. Both online and offline scanning modes are supported.

### 🌳 Dependency Tree Visualization

Displays dependency relationships in an intuitive tree structure. Supports configurable display depth, version hiding, and flat-list view modes to help you quickly make sense of complex dependency graphs.

### 📋 License Compliance Checking

Automatically identifies the open-source license type for every dependency in your project, categorizing them into permissive, copyleft, and unknown license groups. Makes license compliance audits effortless.

### 📊 Multi-Format Report Generation

Export analysis results as JSON (for programmatic consumption), Markdown (for documentation integration), HTML (for shareable presentations), or CSV (for spreadsheet analysis) -- whatever suits your workflow.

### 🔃 Lock File Diff Comparison

Precisely compare two lock files and clearly surface added, removed, and version-changed dependencies. An invaluable companion for pre-release reviews.

### 📦 Batch Project Scanning

Scan an entire directory tree in one shot. LockLens automatically discovers and analyzes every lock file it finds, making it ideal for team-level dependency management and security audits.

### 🔍 Duplicate Dependency Detection

Automatically identifies cases where the same package exists in multiple versions within a project, helping you spot potential version conflict risks before they become problems.

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or later
- No third-party dependencies required

### Installation

**Option 1: Install via pip (recommended)**

```bash
pip install locklens
```

**Option 2: Install from source**

```bash
git clone https://github.com/USER/LockLens.git
cd LockLens
pip install -e .
```

**Option 3: Install development version (with test dependencies)**

```bash
git clone https://github.com/USER/LockLens.git
cd LockLens
pip install -e ".[dev]"
```

### Verify Installation

```bash
locklens --version
# Output: LockLens v1.0.0
```

### Three-Minute Tour

```bash
# 1. Scan your project for all lock files
locklens scan .

# 2. Analyze a specific lock file
locklens analyze package-lock.json

# 3. Run a security vulnerability audit
locklens audit package-lock.json

# 4. Generate an HTML analysis report
locklens report yarn.lock -f html -o report.html
```

## 📖 Detailed Usage Guide

### `scan` -- Scan a Project Directory

Automatically discovers and identifies all lock files in the given directory, giving you a quick overview of which package managers your project uses.

```bash
locklens scan <path>          # Scan the specified directory
locklens scan . --no-color    # Disable colored output
```

### `analyze` -- Deep Analysis of a Lock File

Performs a comprehensive parse of the specified lock file, outputting total dependency count, direct vs. transitive distribution, version statistics, and more.

```bash
locklens analyze <lockfile>       # Text output
locklens analyze <lockfile> --json  # JSON output
```

### `outdated` -- Check for Outdated Dependencies

Checks every dependency recorded in the lock file against the latest available version, helping you keep your project's dependencies up to date.

```bash
locklens outdated <lockfile>           # Online check (default)
locklens outdated <lockfile> --no-remote  # Offline mode, local comparison only
```

### `audit` -- Security Vulnerability Scan

Scans all dependencies in the lock file against the OSV.dev database for known security vulnerabilities, outputting detailed findings and remediation advice.

```bash
locklens audit <lockfile>          # Standard scan
locklens audit <lockfile> -v       # Verbose output during scanning
```

### `tree` -- Dependency Tree Visualization

Renders the dependency hierarchy as a tree structure with several customization options.

```bash
locklens tree <lockfile>               # Default tree view (max depth 5)
locklens tree <lockfile> -d 3         # Limit depth to 3 levels
locklens tree <lockfile> --no-versions # Hide version numbers
locklens tree <lockfile> --flat        # Flat list view
```

### `licenses` -- License Compliance Check

Automatically identifies and categorizes the license information for all dependencies.

```bash
locklens licenses <lockfile>
```

Output is organized into four categories:
- **Permissive licenses**: MIT, Apache-2.0, BSD, etc.
- **Copyleft licenses**: GPL family, MPL, etc.
- **Unknown licenses**: Packages without a declared license
- **Proprietary licenses**: Packages explicitly declared as proprietary

### `diff` -- Lock File Comparison

Precisely compares the differences between two lock files.

```bash
locklens diff <file1> <file2>
# Example:
locklens diff package-lock-v1.json package-lock-v2.json
```

### `report` -- Generate Analysis Reports

Exports analysis results in the specified format.

```bash
locklens report <lockfile> -f json          # JSON report
locklens report <lockfile> -f md            # Markdown report
locklens report <lockfile> -f html -o report.html  # HTML report (with output path)
locklens report <lockfile> -f csv           # CSV report
```

### `list` -- List Supported Formats

Displays all lock file formats currently supported by LockLens.

```bash
locklens list
```

## 💡 Design Philosophy & Roadmap

### Design Principles

LockLens is built on the following core principles:

1. **Zero-Dependency Policy**: No third-party Python libraries are introduced, ensuring a clean environment, instant usability, and no dependency conflicts.
2. **Format-Specific Parsers**: Each lock file format gets a purpose-built parser rather than generic fuzzy matching, guaranteeing accuracy and completeness.
3. **Progressive Information Disclosure**: From quick scans to deep analysis, from single files to batch processing -- users choose the level of detail they need.
4. **Terminal-First**: Every feature works entirely within the terminal. Output is carefully formatted with color highlighting and aligned tables.
5. **Offline-Friendly**: Core parsing and analysis work entirely offline. Network requests are only used for optional features like version checks and vulnerability scanning.

### Architecture Overview

```
locklens/
├── cli.py              # CLI entry point, command routing, and argument parsing
├── core/
│   ├── parser.py       # Parsing engine, unified dispatch to format-specific parsers
│   ├── analyzer.py     # Dependency analysis, outdated checks, license categorization
│   ├── scanner.py      # Security vulnerability scanning (OSV.dev)
│   ├── visualizer.py   # Dependency tree visualization
│   ├── differ.py       # Lock file diff comparison
│   └── reporter.py     # Multi-format report generation
├── parsers/            # Format-specific parsers
│   ├── npm.py          # package-lock.json
│   ├── yarn.py         # yarn.lock
│   ├── pnpm.py         # pnpm-lock.yaml
│   ├── pip.py          # requirements.txt
│   ├── pipenv.py       # Pipfile.lock
│   ├── poetry.py       # poetry.lock
│   ├── gem.py          # Gemfile.lock
│   ├── cargo.py        # Cargo.lock
│   ├── gomod.py        # go.sum
│   ├── composer.py     # composer.lock
│   ├── maven.py        # pom.xml
│   └── gradle.py       # build.gradle / gradle.lockfile
└── utils/
    ├── colors.py       # Terminal color output and table formatting
    └── network.py      # HTTP request utilities
```

### Roadmap

**v1.0 (Current)**
- 14 lock file format parsers
- 9 CLI subcommands
- OSV.dev vulnerability scanning
- Four report output formats
- Dependency tree visualization

**v1.1 (Planned)**
- Support for `pubspec.lock` (Dart/Flutter) and `mix.lock` (Elixir)
- Interactive TUI mode
- Custom license policy rule files

**v1.2 (Long-Term)**
- CI/CD integration (GitHub Actions, GitLab CI)
- Web Dashboard visualization interface
- Dependency change history tracking

## 📦 Packaging & Deployment

### Building with setuptools

```bash
# Install build tools
pip install setuptools wheel

# Build sdist and wheel distributions
python setup.py sdist bdist_wheel

# Build artifacts are in the dist/ directory
ls dist/
# locklens-1.0.0-py3-none-any.whl
# locklens-1.0.0.tar.gz
```

### Building with the build module (recommended)

```bash
pip install build
python -m build

# Build artifacts are in the dist/ directory
```

### Publishing to PyPI

```bash
# Install Twine
pip install twine

# Verify package metadata
twine check dist/*

# Upload to PyPI (production)
twine upload dist/*

# Upload to TestPyPI (staging)
twine upload --repository testpypi dist/*
```

### Using the Makefile

The project includes a Makefile with convenient shortcuts:

```bash
make install      # Install in development mode
make dev          # Install with test dependencies
make test         # Run the test suite
make test-cov     # Run tests with coverage report
make lint         # Run syntax checks
make clean        # Remove build artifacts
make uninstall    # Uninstall locklens
```

### Docker Deployment

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install -e .
ENTRYPOINT ["locklens"]
```

```bash
docker build -t locklens .
docker run --rm -v $(pwd):/workspace locklens scan /workspace
```

## 🤝 Contributing

We welcome and appreciate every contributor! Whether it is filing a bug report, improving documentation, or contributing a new feature, every contribution matters.

### How to Contribute

1. **Fork** this repository to your GitHub account
2. **Clone** your fork locally: `git clone https://github.com/YOUR_USERNAME/LockLens.git`
3. Create a feature branch: `git checkout -b feature/your-feature-name`
4. Install development dependencies: `pip install -e ".[dev]"`
5. Write your code and ensure tests pass: `make test`
6. Commit your changes: `git commit -m "feat: add your feature description"`
7. Push to your fork: `git push origin feature/your-feature-name`
8. Open a **Pull Request**

### Development Standards

- Code must be compatible with Python 3.8+
- Follow PEP 8 coding style
- Write unit tests for new features
- Use [Conventional Commits](https://www.conventionalcommits.org/) for commit messages
- When adding a new lock file format parser, create a dedicated module in `locklens/parsers/`

### Filing Bug Reports

Please file bug reports via GitHub Issues and include the following information when possible:

- LockLens version (`locklens --version`)
- Operating system and Python version
- Minimal reproducible example
- Full error output

## 📄 License

This project is released under the [MIT License](LICENSE).

```
MIT License

Copyright (c) 2024 LockLens Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

<p align="center">
  <a href="#chinese">简体中文</a> |
  <a href="#traditional-chinese">繁體中文</a> |
  <a href="#english">English</a>
</p>
