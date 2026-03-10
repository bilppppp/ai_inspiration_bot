# Inspire CLI (Agent-Native Edition)

🚀 **AI Inspiration Bot** 已经全面进化！不再是混乱的面条脚本，而是一个专为自动化获取和极客打造的 **Agent-Native 命令行工具**。

它能一键抓取顶级技术圈的动态与最新 AI 论文（基于自第一性原理的优质源），并在不借助大模型幻觉的情况下（Raw Mode），把最高密度的信息清单送到你面前。

## ✨ 核心特性

- **双引擎获取**：内置 90+ 顶级开发者（参考 Karpathy 收藏）RSS 博客捕获，以及针对 CS.AI / CV / CL 等前沿领域的 Arxiv 论文定点狙击。
- **纯净版数据 (`Raw Mode`)**：打破“被大模型总结强迫喂养”的局面，导出原汁原味的文章清单和部分摘要简介。没有任何幻觉、没有信息折损。
- **AI 智能引擎 (`AI Mode`)**：内置基于大语言模型的深度分析流：
  - **Scout (AI 评分过滤)**：基于“赚钱与创造价值的第一性原理”，自动过滤 PR 稿和伪需求，只保留高价值、高杠杆的信息。
  - **Essence Architect (深度解剖)**：对满分级内容执行“The One”四步拆解（解构核心矛盾、升维高维模型、形式化提取、跨学科迁移），输出极高密度的思想洞察。
- **本地 SQLite 持久化**：告别脆弱的 JSON 存储，内置高效能去重抓取机制，历史回溯不重叠。
- **Agent 友好交互接口**：采用统一的 CLI `argparse` 设计，并附带完全独立的 Antigravity 原生技能包 (`inspiration-daily.skill`)，无缝适配任何 LLM Agent 调度。

---

## 🏗️ 目录结构 (The New Architecture)

目前项目采用了高内聚、低耦合的新一代模块化结构：

```bash
ai_inspiration_bot/
├── cli.py                 # 🔧 唯一指挥官入口 (处理所有命令行交互)
├── core/
│   └── db.py              # 🗄️ SQLite 数据基座 (创建和管理 data/inspire.db)
├── fetchers/
│   ├── config_data.py     # ⚙️ 静态数据：存放 90+ 高质量 RSS 源与 Arxiv 标签目录
│   ├── rss_fetcher.py     # 📰 专门负责抓取技术博客文章并入库
│   └── arxiv_fetcher.py   # 🎓 专门负责请求 Arxiv API 获取顶源论文并入库
├── analyzers/
│   ├── basic_scorer.py    # 🕵️ AI Scout 打分引擎 (基于第一性原理进行严苛过滤)
│   └── deep_diver.py      # 🎯 Essence Architect 引擎 (基于结构论进行核心四步解构)
├── reporters/
│   ├── markdown_gen.py    # 📝 渲染引擎：将库中的硬核数据组装成方便阅读的 Markdown
│   └── charts_gen.py      # 📊 图表引擎：用于生成 AI 打分结果的数据分布可视化
├── data/                  # 🔒 (自动生成) SQLite 数据沉淀在这
└── inspire/               # 📂 (自动生成) 生成的 Markdown 报告默认存放点
```

---

## 🛠️ 快速上手

所有操作建议在虚拟环境 (`venv`) 中运行，以确保依赖完整。

### 1. 抓取情报 (Fetch)
运行这条命令可立刻更新情报库：

```bash
# 获取近 2 天所有的 RSS 动态和最新 Arxiv 论文
./venv/bin/python cli.py fetch --source all --days 2

# 【或者】只单独更新学术圈动态
./venv/bin/python cli.py fetch --source arxiv

# 【或者】只单独捕捉硅谷大佬博客
./venv/bin/python cli.py fetch --source rss --days 1
```

`fetch` 命令按 `--days` 过滤抓取窗口，`digest` 命令按 `--hours` 过滤报告窗口。

### 2. 生成报告 (Digest)
生成纯粹的每日跟进情报看板（Raw Mode）：

```bash
# 从已经抓取的情报库中，导出近 24 小时的纯净快报
./venv/bin/python cli.py digest --mode raw --hours 24
```

生成第一性原理深度洞察简报（AI Mode）：

```bash
# 激活 AI 引擎，对近 60 小时的文章进行跨界解构打分
./venv/bin/python cli.py digest --mode ai --hours 60

# 你还可以自定义文件存放到指定位置
./venv/bin/python cli.py digest --mode ai --output my_ai_dashboard.md
```

系统会默认在工程目录下新建一个 `inspire/` 文件夹，按照系统时间自动存好简报，例如：`inspire/digest_raw_2026-02-25_00xxxx.md` 或 `digest_ai_...md`。

---

> *"Stop scrolling. Start collecting purely."*
