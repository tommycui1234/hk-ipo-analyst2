#!/usr/bin/env python3
"""
HK IPO Analyzer 使用示例
"""

from hk_ipo_analyzer import IPOAnalyzer, IPOData, CornerstoneInvestor

# 示例：商米科技-W
data = IPOData(
    code="06810.HK",
    name="商米科技-W",
    price=24.86,
    market_cap_hkd=10.6e9,
    revenue_2024=3.456e9,
    net_profit_2024=1.81e8,
    gross_margin_2024=0.289,
    hardware_revenue_ratio=0.995,
    software_revenue_ratio=0.005,
    overseas_revenue_ratio=0.71,
    top5_customer_ratio=0.411,
    customer_count=1965,
    customer_count_prev=2506,
    market_position="全球最大安卓端BIoT解决方案提供商",
    market_share=0.10,
    industry_cagr=0.237,
    cornerstones=[
        CornerstoneInvestor("China Orient Enhanced Income", 2286e4, 0.169),
        CornerstoneInvestor("XINWUTANG CO., LIMITED", 1371e4, 0.101),
    ],
    sponsors=["德意志银行", "中信证券", "农银国际"],
    mechanism="A",
    has_greenshoe=True,
    wvr_structure=True,
    major_risks=[
        "3.54亿美元巴西仲裁（净利润14倍）",
        "客户数量流失-21.6%",
        "99%收入依赖硬件",
    ],
)

analyzer = IPOAnalyzer(data)
print(analyzer.generate_report(compact=True))
print("
" + "=" * 60)
print(analyzer.to_json())
