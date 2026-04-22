# HK IPO Analyzer 📊

港股IPO新股分析工具。自动采集招股书数据、孖展数据、市场情绪，生成申购建议报告。

HK IPO New Stock Analysis Tool. Automatically collects prospectus data, margin data, market sentiment, and generates subscription recommendation reports.

---

## ✨ Features

- **10分制评分体系** — 量化打分 + 五级文字评级（强烈申购/申购/谨慎申购/现金一手/放弃）
- **机制A/B区别** — 标准回拨 vs 固定10%不回拨的完整对比
- **甲乙组分配逻辑** — 申购金额分组、货量分配、中签率估算
- **纯Python模块** — 不依赖特定AI Agent，可在任何Python环境运行

---

## 🚀 Quick Start

### Installation

```bash
pip install -e .
```

### Basic Usage

```python
from hk_ipo_analyzer import IPOAnalyzer, IPOData

data = IPOData(
    code="06810.HK",
    name="商米科技-W",
    price=24.86,
    market_cap_hkd=10.6e9,
    revenue_2024=3.456e9,
    net_profit_2024=1.81e8,
)

analyzer = IPOAnalyzer(data)
score = analyzer.calculate_score()
report = analyzer.generate_report()
print(report)
```

---

## 📁 Project Structure

```
hk-ipo-analyst2/
├── README.md                          # 中英文文档 + 快速开始
├── SKILL.md                           # AI Agent 操作指南（Hermes/OpenClaw/Claude Code/Codex 通用）
├── requirements.txt                   # 依赖清单
├── setup.py                           # pip install -e . 可安装
├── .gitignore
│
├── hk_ipo_analyzer/                   # 核心包
│   ├── __init__.py
│   ├── core/
│   │   ├── __init__.py
│   │   └── analyzer.py                # 纯Python分析引擎（10分制评分）
│   ├── scripts/
│   │   ├── __init__.py
│   │   └── ipo_search.py              # 数据采集辅助脚本
│   └── examples/
│       └── example_usage.py           # 使用示例
│
└── scripts/                           # Hermes skill 辅助脚本
    ├── ipo_analyzer.py
    └── ipo_search.py
```

---

## 🔧 Cross-Agent Compatibility

| Agent | 调用方式 | 示例 |
|-------|---------|------|
| **Hermes/OpenClaw** | 加载skill，按SKILL.md流程执行 | `/skill ipo-analyzer` → 提问 |
| **Claude Code** | 读取 SKILL.md，按分析步骤执行 | `直接读取 SKILL.md` → 执行 |
| **Codex** | 同上 | `读取SKILL.md并执行分析流程` |
| **Python/CLI** | 调用模块API | `from hk_ipo_analyzer import IPOAnalyzer` |

---

## 📄 License

MIT
