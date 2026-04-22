#!/usr/bin/env python3
"""
港股IPO新股分析辅助脚本
用途: 采集新股数据、生成报告模板

使用示例:
    python3 ipo_search.py --search "小米集团"
    python3 ipo_search.py --template --code "01810.HK" --name "小米集团"
    python3 ipo_search.py --margin "小米集团"
"""

import argparse
import json
import sys
import re
from datetime import datetime
from urllib.parse import quote

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    print("缺少依赖: pip install requests beautifulsoup4")
    sys.exit(1)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}


def search_ipo_info(query: str) -> dict:
    """
    通过搜索引擎获取新股基本信息。
    注意: 此为辅助函数，结果需要人工核实。
    """
    print(f"[搜索] 正在查找: {query}")
    # 返回一个空框架，实际数据需要通过 browser/web_search 工具获取
    return {
        "query": query,
        "note": "请使用 web_search 或 browser_navigate 获取实时数据",
        "suggested_sources": [
            f"https://www.google.com/search?q={quote(query + ' 招股 港股')}",
            "https://www.hkexnews.hk",
            "https://www.futunn.com/ipo",
            "https://www.aastocks.com/ipo",
        ],
    }


def fetch_margin_data(stock_name: str) -> dict:
    """
    尝试从公开源抓取孬展数据。
    由于网页结构经常变化，此函数仅作为参考。
    """
    print(f"[孬展] 尝试获取: {stock_name}")
    result = {
        "stock_name": stock_name,
        "timestamp": datetime.now().isoformat(),
        "sources_checked": [],
        "margin_data": None,
        "note": "",
    }

    # 尝试阿斯达克
    try:
        url = f"https://www.aastocks.com/ipo"
        resp = requests.get(url, headers=HEADERS, timeout=10)
        result["sources_checked"].append("aastocks_ipo_page")
        if resp.status_code == 200:
            result["note"] += "阿斯达克IPO页面可访问，需要手动查找具体股票孬展数据。"
    except Exception as e:
        result["sources_checked"].append(f"aastocks_error: {e}")

    # 尝试AIPO
    try:
        url = "https://www.aipo.com"
        resp = requests.get(url, headers=HEADERS, timeout=10)
        result["sources_checked"].append("aipo_page")
        if resp.status_code == 200:
            result["note"] += " AIPO页面可访问，需要手动查找具体股票孬展数据。"
    except Exception as e:
        result["sources_checked"].append(f"aipo_error: {e}")

    result[
        "note"
    ] += " \n建议使用 browser_navigate 访问富途牛牛(https://www.futunn.com/ipo) 获取实时孬展数据。"
    return result


def generate_template(code: str = "", name: str = "") -> str:
    """生成IPO分析报告空模板。"""
    today = datetime.now().strftime("%Y-%m-%d")
    return f"""# {name or '[公司名称]'} ({code or '[股票代码]'}) IPO 分析报告

## 一、新股概况

| 项目 | 内容 |
|------|------|
| 公司名称 | {name or '-'} |
| 股票代码 | {code or '-'} |
| 上市板块 | 主板 / GEM |
| 保荐人 | [待填写] |
| 招股价格区间 | HK$X.XX - HK$Y.YY |
| 每手股数 | X股 |
| 每手入场费 | HK$X,XXX |
| 招股日期 | YYYY-MM-DD ~ YYYY-MM-DD |
| 定价日期 | YYYY-MM-DD |
| 上市日期 | YYYY-MM-DD |
| 全球发售股份 | X亿股 |
| 公开发售比例 | XX% |
| 国际配唦比例 | XX% |
| 基石投资者 | X家，认购XX%，锁定期X个月 |
| 预计筹资总额 | HK$XX亿 |

---

## 二、公司基本面

### 2.1 主营业务
[摘录招股书原文描述，引用具体章节]

### 2.2 行业前景
[行业规模、CAGR、竞争格局，可引用招股书行业概览章节原文数据]

### 2.3 竞争优势
1. [...]
2. [...]
3. [...]

### 2.4 财务分析

**最近3年核心财务指标：**

| 指标 | Year N-2 | Year N-1 | 最近一年 | 复合增长率 |
|-------|----------|----------|---------|-----------|
| 营收 (亿元) | | | | |
| 净利润 (亿元) | | | | |
| 毛利率 | | | | |
| 净利率 | | | | |
| 经营现金流 (亿元) | | | | |
| 资产负债率 | | | | |
| ROE | | | | |

**财务分析小结**: [...]

---

## 三、估值分析

### 3.1 定价区间估值
- 招股价格中数：HK$X.XX
- 按中数计算市值：约HK$XX亿
- PE（按最近一年净利润）：约XX倍
- PB（按最近一期净资产）：约XX倍

### 3.2 同业比较

| 公司 | 代码 | PE | PB | 市盈率 | 市值 |
|------|------|-----|-----|---------|------|
| [目标公司] | | XX.x | XX.x | XX.x% | HK$XX亿 |
| [可比公司1] | | XX.x | XX.x | XX.x% | HK$XX亿 |
| [可比公司2] | | XX.x | XX.x | XX.x% | HK$XX亿 |
| [可比公司3] | | XX.x | XX.x | XX.x% | HK$XX亿 |

### 3.3 估值结论
[偏贵 / 偏便宜 / 合理，给出理由，可引用招股书中的估值讨论]

---

## 四、认购情况

### 4.1 孬展数据
- 截止[{today}]，孬展总额：HK$XX亿
- 超额认购倍数：约XX倍
- 主要券商借出：[列表]

### 4.2 孬展趋势
[逐日变化描述，如可获取]

### 4.3 认购情绪评估
[热门 / 温和 / 冷清，结合孬展倍数判断]

---

## 五、保荐人分析

- 保荐人：[XXX]
- 近年保荐新股数量：X只
- 平均首日涨幅：+X.X%
- 破发率：XX%

[保荐人历史表现评价]

---

## 六、综合评估

### 6.1 利好因素
1. [...]
2. [...]
3. [...]

### 6.2 风险因素
1. [...]
2. [...]
3. [...]

### 6.3 市场环境
- 恒指近期走势：[上涨/下跌/震荡，X.X%]
- 同期新股首日表现：[平均+X.X%]
- 行业热度：[热门/中性/冷门]

---

## 七、申购建议

### 评级：[强烈申购 / 申购 / 谨慎申购 / 现金一手 / 放弃]

**评级理由：**
[用一段话综合各维度，说明为什么给出该评级。可引用招股书原文支持观点。]

**建议策略：**
- 现金认购：建议申购X手
- 融资认购：如选择融资，建议X倍孬展申购X手（若适用）

**风险提示：**
[列出1-2个最关键的风险点]

---

*免责声明：本分析仅供参考，不构成投资建议。数据来源于公开信息，不保证完全准确。投资有风险，入市需谨慎。Steven（微信博主）的观点未纳入本分析。*
"""


def main():
    parser = argparse.ArgumentParser(description="港股IPO新股分析辅助脚本")
    parser.add_argument("--search", type=str, help="搜索新股信息（返回建议数据源）")
    parser.add_argument("--margin", type=str, help="尝试获取孬展数据（需要手动核实）")
    parser.add_argument("--template", action="store_true", help="生成报告模板")
    parser.add_argument("--code", type=str, default="", help="股票代码（仅用于--template）")
    parser.add_argument("--name", type=str, default="", help="公司名称（仅用于--template）")
    parser.add_argument("--json", action="store_true", help="以JSON格式输出")

    args = parser.parse_args()

    if args.search:
        result = search_ipo_info(args.search)
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print(f"\n搜索结果: {result['query']}")
            print(f"说明: {result['note']}")
            print("\n推荐数据源:")
            for src in result["suggested_sources"]:
                print(f"  - {src}")

    elif args.margin:
        result = fetch_margin_data(args.margin)
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print(f"\n孬展数据: {result['stock_name']}")
            print(f"时间: {result['timestamp']}")
            print(f"检查源: {', '.join(result['sources_checked'])}")
            print(f"说明: {result['note']}")

    elif args.template:
        template = generate_template(args.code, args.name)
        print(template)

    else:
        parser.print_help()
        print("\n示例:")
        print('  python3 ipo_search.py --search "小米集团"')
        print('  python3 ipo_search.py --template --code "01810.HK" --name "小米集团"')
        print('  python3 ipo_search.py --margin "小米集团"')


if __name__ == "__main__":
    main()
