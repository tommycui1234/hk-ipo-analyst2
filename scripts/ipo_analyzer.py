#!/usr/bin/env python3
"""
IPO Analyzer - 通用港股IPO分析引擎
适用于 Hermes / OpenClaw / Claude Code / Codex 等任何 Python 环境

使用示例：
    from ipo_analyzer import IPOAnalyzer, IPOData, RatingDimension
    
    data = IPOData(
        code="06810.HK",
        name="商米科技-W",
        price=24.86,
        market_cap_hkd=10.6e9,
        revenue_2024=3.456e9,  # RMB
        net_profit_2024=1.81e8,  # RMB
        # ... 其他字段
    )
    
    analyzer = IPOAnalyzer(data)
    score = analyzer.calculate_score()
    report = analyzer.generate_report()
    print(report)
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict
from enum import Enum
import json


class RatingLevel(Enum):
    """推荐等级"""
    STRONGLY_RECOMMENDED = ("强烈推荐", 9.0, 10.0)
    RECOMMENDED = ("推荐申购", 7.5, 8.9)
    CAUTION = ("谨慎申购", 6.0, 7.4)
    CASH_ONE_LOT = ("现金申购一手", 4.5, 5.9)
    AVOID = ("回避", 0.0, 4.4)
    
    def __init__(self, label: str, min_score: float, max_score: float):
        self.label = label
        self.min_score = min_score
        self.max_score = max_score
    
    @classmethod
    def from_score(cls, score: float) -> "RatingLevel":
        for level in cls:
            if level.min_score <= score <= level.max_score:
                return level
        return cls.AVOID


@dataclass
class CornerstoneInvestor:
    """基石投资者"""
    name: str
    amount_usd: float  # 万美元
    stake_percent: float  # 占发售比例


@dataclass
class SponsorTrackRecord:
    """保荐人历史项目"""
    sponsor: str
    project: str
    year: int
    open_return: float  # 开盘涨幅%
    close_return: float  # 收盘涨幅%


@dataclass
class IPOData:
    """IPO核心数据"""
    # 基本信息
    code: str
    name: str
    name_en: str = ""
    listing_board: str = "主板"
    offer_start: str = ""  # YYYY-MM-DD
    offer_end: str = ""
    listing_date: str = ""
    price: float = 0.0
    price_type: str = "固定"  # 固定 / 区间
    price_low: Optional[float] = None
    price_high: Optional[float] = None
    lot_size: int = 1000
    entry_fee: float = 0.0
    total_shares: float = 0.0  # 万股
    public_offer_ratio: float = 0.10
    international_ratio: float = 0.90
    proceeds_net: float = 0.0  # 港元
    market_cap_hkd: float = 0.0  # 港元
    
    # 发售机制
    mechanism: str = "A"  # A / B
    has_greenshoe: bool = True
    greenshoe_ratio: float = 0.15
    stabilizing_manager: str = ""
    
    # 财务数据（RMB）
    revenue_2022: Optional[float] = None
    revenue_2023: Optional[float] = None
    revenue_2024: Optional[float] = None
    revenue_ttm: Optional[float] = None
    net_profit_2022: Optional[float] = None
    net_profit_2023: Optional[float] = None
    net_profit_2024: Optional[float] = None
    net_profit_ttm: Optional[float] = None
    gross_margin_2024: Optional[float] = None
    gross_margin_ttm: Optional[float] = None
    
    # 业务结构
    hardware_revenue_ratio: float = 1.0
    software_revenue_ratio: float = 0.0
    overseas_revenue_ratio: float = 0.0
    top5_customer_ratio: float = 0.0
    customer_count: Optional[int] = None
    customer_count_prev: Optional[int] = None
    
    # 行业地位
    market_position: str = ""  # 如"全球安卓BIoT龙头"
    market_share: float = 0.0
    industry_cagr: float = 0.0
    
    # 基石投资者
    cornerstones: List[CornerstoneInvestor] = field(default_factory=list)
    
    # 保荐人
    sponsors: List[str] = field(default_factory=list)
    sponsor_records: List[SponsorTrackRecord] = field(default_factory=list)
    
    # 孖展数据
    margin_amount: float = 0.0  # 孖展金额港元
    margin_multiple: float = 0.0  # 超购倍数
    
    # 风险因素
    major_risks: List[str] = field(default_factory=list)
    arbitration_amount_usd: float = 0.0
    
    # 股东结构
    wvr_structure: bool = False  # 同股不同权
    founder_voting_control: float = 0.0
    
    # 同业对比
    peers: List[Dict] = field(default_factory=list)
    
    # 招股书引用
    prospectus_quotes: List[Dict] = field(default_factory=list)
    
    # 评分覆盖
    score_override: Optional[float] = None  # 人工覆盖分数


@dataclass
class RatingDimension:
    """评分维度"""
    name: str
    weight: float
    score: float  # 0-10
    rationale: str


class IPOAnalyzer:
    """港股IPO分析引擎"""
    
    # 默认权重配置
    DEFAULT_WEIGHTS = {
        "fundamentals": 0.25,
        "valuation": 0.25,
        "market_heat": 0.20,
        "cornerstones": 0.15,
        "sponsors": 0.10,
        "mechanism": 0.05,
    }
    
    def __init__(self, data: IPOData, weights: Optional[Dict[str, float]] = None):
        self.data = data
        self.weights = weights or self.DEFAULT_WEIGHTS.copy()
        self.dimensions: List[RatingDimension] = []
    
    def _score_fundamentals(self) -> RatingDimension:
        """基本面评分"""
        score = 5.0
        reasons = []
        
        # 增长性
        if self.data.revenue_2024 and self.data.revenue_2023:
            growth = (self.data.revenue_2024 - self.data.revenue_2023) / self.data.revenue_2023
            if growth > 0.3:
                score += 1.5
                reasons.append(f"营收高增长({growth*100:.1f}%)")
            elif growth > 0.1:
                score += 0.5
                reasons.append(f"营收正增长({growth*100:.1f}%)")
            elif growth < 0:
                score -= 1.5
                reasons.append(f"营收下滑({growth*100:.1f}%)")
        
        # 盈利能力
        if self.data.net_profit_2024 and self.data.net_profit_2024 > 0:
            if self.data.net_profit_ttm and self.data.net_profit_ttm > self.data.net_profit_2024:
                score += 0.5
                reasons.append("最新利润改善")
        else:
            score -= 1.0
            reasons.append("未实现盈利")
        
        # 毛利率
        if self.data.gross_margin_2024:
            if self.data.gross_margin_2024 > 0.4:
                score += 1.0
                reasons.append("高毛利率")
            elif self.data.gross_margin_2024 < 0.2:
                score -= 1.0
                reasons.append("毛利率较低")
        
        # 业务结构多元化
        if self.data.software_revenue_ratio < 0.05:
            score -= 1.0
            reasons.append("业务结构单一（硬件依赖）")
        elif self.data.software_revenue_ratio > 0.2:
            score += 1.0
            reasons.append("软件/服务占比高")
        
        # 客户集中度
        if self.data.top5_customer_ratio > 0.5:
            score -= 1.0
            reasons.append("客户集中度高")
        
        # 客户流失
        if self.data.customer_count and self.data.customer_count_prev:
            change = (self.data.customer_count - self.data.customer_count_prev) / self.data.customer_count_prev
            if change < -0.15:
                score -= 1.0
                reasons.append(f"客户大幅流失({change*100:.1f}%)")
        
        # 行业地位
        if self.data.market_position:
            if "龙头" in self.data.market_position or "第一" in self.data.market_position:
                score += 1.0
                reasons.append("行业龙头地位")
        
        # 仲裁风险
        if self.data.arbitration_amount_usd > 1e8:
            score -= 2.0
            reasons.append(f"巨额仲裁风险(${self.data.arbitration_amount_usd/1e8:.1f}亿)")
        
        score = max(0, min(10, score))
        return RatingDimension(
            name="基本面",
            weight=self.weights["fundamentals"],
            score=round(score, 1),
            rationale="; ".join(reasons) if reasons else "中规中矩"
        )
    
    def _score_valuation(self) -> RatingDimension:
        """估值评分"""
        score = 5.0
        reasons = []
        
        if self.data.market_cap_hkd > 0:
            # PE估值
            if self.data.net_profit_2024 and self.data.net_profit_2024 > 0:
                pe = self.data.market_cap_hkd / (self.data.net_profit_2024 * 1.08)  # 简单汇率换算
                if pe < 15:
                    score += 2.0
                    reasons.append(f"PE低({pe:.1f}x)")
                elif pe < 25:
                    score += 1.0
                    reasons.append(f"PE合理({pe:.1f}x)")
                elif pe > 50:
                    score -= 1.5
                    reasons.append(f"PE偏高({pe:.1f}x)")
                elif pe > 100:
                    score -= 2.5
                    reasons.append(f"PE过高({pe:.1f}x)")
                else:
                    reasons.append(f"PE={pe:.1f}x")
            
            # PS估值
            if self.data.revenue_2024 and self.data.revenue_2024 > 0:
                ps = self.data.market_cap_hkd / (self.data.revenue_2024 * 1.08)
                if ps < 2:
                    score += 1.0
                    reasons.append(f"PS低({ps:.1f}x)")
                elif ps > 5:
                    score -= 1.0
                    reasons.append(f"PS偏高({ps:.1f}x)")
                else:
                    reasons.append(f"PS={ps:.1f}x")
        
        score = max(0, min(10, score))
        return RatingDimension(
            name="估值",
            weight=self.weights["valuation"],
            score=round(score, 1),
            rationale="; ".join(reasons) if reasons else "中规中矩"
        )
    
    def _score_market_heat(self) -> RatingDimension:
        """市场热度评分"""
        score = 5.0
        reasons = []
        
        # 孖展超购倍数
        if self.data.margin_multiple > 100:
            score += 2.5
            reasons.append(f"超购百倍({self.data.margin_multiple:.0f}x)")
        elif self.data.margin_multiple > 50:
            score += 1.5
            reasons.append(f"超购热烈({self.data.margin_multiple:.0f}x)")
        elif self.data.margin_multiple > 15:
            score += 0.5
            reasons.append(f"超购良好({self.data.margin_multiple:.0f}x)")
        elif self.data.margin_multiple > 0:
            score -= 0.5
            reasons.append(f"超购不足({self.data.margin_multiple:.0f}x)")
        else:
            reasons.append("孖展数据未公布")
        
        # 基石锁定比例
        total_cornerstone = sum(c.stake_percent for c in self.data.cornerstones)
        if total_cornerstone > 0.5:
            score += 1.0
            reasons.append(f"基石锁定高({total_cornerstone*100:.0f}%)")
        elif total_cornerstone > 0.3:
            score += 0.5
            reasons.append(f"基石锁定OK({total_cornerstone*100:.0f}%)")
        
        score = max(0, min(10, score))
        return RatingDimension(
            name="市场热度",
            weight=self.weights["market_heat"],
            score=round(score, 1),
            rationale="; ".join(reasons) if reasons else "中规中矩"
        )
    
    def _score_cornerstones(self) -> RatingDimension:
        """基石评分"""
        score = 5.0
        reasons = []
        
        total_cornerstone = sum(c.stake_percent for c in self.data.cornerstones)
        
        if not self.data.cornerstones:
            score -= 2.0
            reasons.append("无基石投资者")
        else:
            reasons.append(f"{len(self.data.cornerstones)}家基石")
            
            # 顶级机构背书
            top_tier = ["GIC", "Temasek", "BlackRock", "Fidelity", "Baillie Gifford", 
                       "Capital Group", "Alibaba", "Tencent", "阿里", "腾讯", "淡马锡"]
            has_top_tier = any(
                any(t in c.name for t in top_tier)
                for c in self.data.cornerstones
            )
            if has_top_tier:
                score += 1.5
                reasons.append("顶级机构背书")
            
            if total_cornerstone > 0.3:
                score += 0.5
                reasons.append(f"锁定{total_cornerstone*100:.0f}%")
            elif total_cornerstone < 0.1:
                score -= 1.0
                reasons.append(f"锁定低({total_cornerstone*100:.0f}%)")
        
        score = max(0, min(10, score))
        return RatingDimension(
            name="基石",
            weight=self.weights["cornerstones"],
            score=round(score, 1),
            rationale="; ".join(reasons) if reasons else "中规中矩"
        )
    
    def _score_sponsors(self) -> RatingDimension:
        """保荐人评分"""
        score = 5.0
        reasons = []
        
        if not self.data.sponsors:
            score -= 1.0
            reasons.append("无保荐人信息")
        else:
            reasons.append(f"保荐人: {', '.join(self.data.sponsors)}")
            
            # 头部保荐人加分
            tier1 = ["高盛", "摩根士丹利", "美林", "金沙江", "德意志银行",
                    "中信证券", "中国国际金融", "海通国际"]
            tier1_count = sum(1 for s in self.data.sponsors if any(t in s for t in tier1))
            if tier1_count >= 2:
                score += 1.0
                reasons.append("双头部保荐")
            elif tier1_count >= 1:
                score += 0.5
                reasons.append("头部保荐")
            
            # 历史表现
            if self.data.sponsor_records:
                avg_open = sum(r.open_return for r in self.data.sponsor_records) / len(self.data.sponsor_records)
                if avg_open > 20:
                    score += 1.0
                    reasons.append(f"历史开盘均涨{avg_open:.0f}%")
                elif avg_open < 0:
                    score -= 0.5
                    reasons.append(f"历史开盘均跌{avg_open:.0f}%")
        
        score = max(0, min(10, score))
        return RatingDimension(
            name="保荐人",
            weight=self.weights["sponsors"],
            score=round(score, 1),
            rationale="; ".join(reasons) if reasons else "中规中矩"
        )
    
    def _score_mechanism(self) -> RatingDimension:
        """发售机制评分"""
        score = 5.0
        reasons = []
        
        if self.data.mechanism == "A":
            reasons.append("机制A（可回拨）")
        elif self.data.mechanism == "B":
            score += 0.5
            reasons.append("机制B（固定回拨）")
        
        if self.data.has_greenshoe:
            reasons.append(f"绿鞋{self.data.greenshoe_ratio*100:.0f}%")
        else:
            score -= 0.5
            reasons.append("无绿鞋")
        
        # 港股通考量
        if self.data.wvr_structure:
            score -= 0.5
            reasons.append("同股不同权，暂不入通")
        
        score = max(0, min(10, score))
        return RatingDimension(
            name="发售机制",
            weight=self.weights["mechanism"],
            score=round(score, 1),
            rationale="; ".join(reasons) if reasons else "中规中矩"
        )
    
    def calculate_score(self) -> float:
        """计算总分"""
        if self.data.score_override is not None:
            return self.data.score_override
        
        self.dimensions = [
            self._score_fundamentals(),
            self._score_valuation(),
            self._score_market_heat(),
            self._score_cornerstones(),
            self._score_sponsors(),
            self._score_mechanism(),
        ]
        
        total = sum(d.score * d.weight for d in self.dimensions)
        return round(total, 1)
    
    def get_rating_level(self) -> RatingLevel:
        """获取推荐等级"""
        score = self.calculate_score()
        return RatingLevel.from_score(score)
    
    def generate_report(self, compact: bool = False) -> str:
        """生成分析报告"""
        score = self.calculate_score()
        level = self.get_rating_level()
        d = self.data
        
        if compact:
            return self._generate_compact_report(score, level)
        
        lines = [
            "═" * 60,
            f"📊 {d.name} ({d.code}) IPO分析报告",
            "═" * 60,
            "",
            "【基本信息】",
            f"股票代码: {d.code}",
            f"招股期: {d.offer_start} 至 {d.offer_end}",
            f"上市日: {d.listing_date}",
            f"发售价: {d.price} 港元 ({d.price_type})",
            f"入场费: {d.entry_fee:,.0f} 港元",
            f"市值: {d.market_cap_hkd/1e8:.1f}亿港元",
            "",
            "【财务摘要】",
        ]
        
        if d.revenue_2024:
            lines.append(f"2024年营收: {d.revenue_2024/1e8:.2f}亿元")
        if d.net_profit_2024:
            lines.append(f"2024年净利润: {d.net_profit_2024/1e8:.2f}亿元")
        if d.gross_margin_2024:
            lines.append(f"2024年毛利率: {d.gross_margin_2024*100:.1f}%")
        
        lines.extend([
            "",
            "【基石投资者】",
        ])
        if d.cornerstones:
            for c in d.cornerstones:
                lines.append(f"  • {c.name}: {c.amount_usd/1e4:.0f}万美元 ({c.stake_percent*100:.1f}%)")
        else:
            lines.append("  无")
        
        lines.extend([
            "",
            "【10分评分体系】",
            f"{'维度':<10} {'权重':<8} {'得分':<8} {'理由'}",
            "-" * 50,
        ])
        
        for dim in self.dimensions:
            lines.append(f"{dim.name:<10} {dim.weight*100:.0f}%     {dim.score:.1f}/10  {dim.rationale}")
        
        lines.extend([
            "-" * 50,
            f"总分: {score}/10  →  {level.label}",
            "",
            "【核心风险】",
        ])
        
        for i, risk in enumerate(d.major_risks[:5], 1):
            lines.append(f"{i}. {risk}")
        
        lines.extend([
            "",
            "【投资建议】",
            f"评级: {level.label}",
            f"操作: 现金申购1手，不建议上孖展" if score < 6.0 else "操作: 可适量申购，密切关注暗盘",
            "",
            "═" * 60,
        ])
        
        return "\n".join(lines)
    
    def _generate_compact_report(self, score: float, level: RatingLevel) -> str:
        """紧凖报告"""
        d = self.data
        lines = [
            f"{d.code} {d.name} | 分数: {score}/10 | {level.label}",
            f"发售价: {d.price}港元 | 市值: {d.market_cap_hkd/1e8:.0f}亿 | 入场费: {d.entry_fee:,.0f}",
        ]
        if d.revenue_2024 and d.net_profit_2024:
            pe = d.market_cap_hkd / (d.net_profit_2024 * 1.08)
            lines.append(f"2024营收: {d.revenue_2024/1e8:.1f}亿 | 净利: {d.net_profit_2024/1e8:.1f}亿 | PE: {pe:.0f}x")
        
        lines.append(f"基石: {len(d.cornerstones)}家 | 保荐人: {', '.join(d.sponsors) if d.sponsors else '无'}")
        lines.append(f"风险: {', '.join(d.major_risks[:3]) if d.major_risks else '暂无'}")
        return " | ".join(lines)
    
    def to_dict(self) -> dict:
        """导出为字典"""
        score = self.calculate_score()
        level = self.get_rating_level()
        return {
            "code": self.data.code,
            "name": self.data.name,
            "score": score,
            "rating": level.label,
            "dimensions": [
                {
                    "name": d.name,
                    "weight": d.weight,
                    "score": d.score,
                    "rationale": d.rationale
                }
                for d in self.dimensions
            ]
        }
    
    def to_json(self) -> str:
        """导出为JSON"""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)


# 便捷函数：快速分析
def quick_analyze(
    code: str,
    name: str,
    price: float,
    market_cap_hkd: float,
    revenue_2024: float,
    net_profit_2024: float,
    **kwargs
) -> IPOAnalyzer:
    """快速创建分析器"""
    data = IPOData(
        code=code,
        name=name,
        price=price,
        market_cap_hkd=market_cap_hkd,
        revenue_2024=revenue_2024,
        net_profit_2024=net_profit_2024,
        **kwargs
    )
    return IPOAnalyzer(data)


if __name__ == "__main__":
    # 测试示例：商米科技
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
        founder_voting_control=0.79,
        arbitration_amount_usd=354e6,
        major_risks=[
            "3.54亿美元巴西仲裁（净利润14倍）",
            "客户数量流失-21.6%",
            "99%收入依赖硬件",
            "同股不同权架构",
            "客户集中度高",
        ],
    )
    
    analyzer = IPOAnalyzer(data)
    print(analyzer.generate_report(compact=True))
    print("\n" + "=" * 60)
    print(analyzer.to_json())
