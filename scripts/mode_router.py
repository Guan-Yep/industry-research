#!/usr/bin/env python3
"""Classify red-industry-research mode and output-format gaps."""

from __future__ import annotations

import argparse
import json
import re

MODES = {
    "速查模式": [
        "快速", "速查", "一页", "看懂", "背调", "概览", "简报",
        "quick", "brief", "summary", "snapshot",
        "快速了解", "快速浏览", "一页看懂", "会前准备"
    ],
    "完整行业分析": [
        "详细", "完整", "行业分析", "系统", "研究报告",
        "深度", "全面", "全景", "行业研究",
        "comprehensive", "full report", "deep dive",
        "全面了解", "系统分析", "深度分析"
    ],
    "市场洞察报告": [
        "市场洞察", "洞察", "趋势报告", "咨询", "战略机会",
        "消费者", "渠道", "品类", "shopper", "retail",
        "消费趋势", "市场机会", "战略", "机会",
        "insight", "consulting", "strategic",
        "咨询报告", "洞察报告"
    ],
    "一级市场研究": [
        "一级市场", "PE", "VC", "投资", "融资", "退出", "投委会",
        "IPO", "并购", "估值", "基金", "LP", "GP",
        "venture", "private equity", "fundraising",
        "deal", "portfolio", "exit",
        "投融资", "投资机构", "资本", "投资人",
        "募资", "轮次", "天使轮", "A轮", "B轮", "C轮"
    ],
    "竞品分析": [
        "竞品", "竞争", "对比", "公司比较", "产品比较", "定位",
        "玩家", "赛道", "格局", "头部", "对标",
        "competitor", "benchmark", "comparison",
        "竞争对手", "竞争格局", "市场份额", "占据",
        "有哪些公司", "有哪些企业", "哪些玩家",
        "排名", "前", "格局", "对比分析"
    ],
}

FORMAT_KEYWORDS = {
    "PDF": ["pdf", "打印", "报告文件", "文档", "document"],
    "DOCX": ["docx", "word", "可编辑", "修改", "编辑", "editable"],
    "PPTX": ["pptx", "ppt", "幻灯片", "slides", "演示", "汇报", "presentation", "讲稿"],
}


def score_mode(text: str) -> tuple[str | None, dict[str, int]]:
    scores = {}
    lower = text.lower()
    for mode, keywords in MODES.items():
        score = 0
        for keyword in keywords:
            if keyword.lower() in lower:
                score += 1
        # Bonus: longer phrase matches count more
        for keyword in keywords:
            if len(keyword) >= 6 and keyword.lower() in lower:
                score += 1
        scores[mode] = score
    best_mode, best_score = max(scores.items(), key=lambda item: item[1])

    # Only return a mode if it has a meaningful lead
    if best_score == 0:
        return None, scores

    # Require minimum score or significant lead over second-best
    sorted_scores = sorted(scores.values(), reverse=True)
    if best_score < 2 and len(sorted_scores) > 1 and sorted_scores[1] >= best_score:
        return None, scores  # Too ambiguous

    return best_mode, scores


def detect_format(text: str) -> str | None:
    upper = text.upper()
    best_fmt = None
    best_score = 0
    for fmt, keywords in FORMAT_KEYWORDS.items():
        score = 0
        for keyword in keywords:
            if keyword.upper() in upper:
                score += 1
        if score > best_score:
            best_score = score
            best_fmt = fmt
    return best_fmt if best_score > 0 else None


def detect_audience(text: str) -> str | None:
    """Detect target audience from text."""
    lower = text.lower()
    audience_map = [
        (["投委会", "投资委员会", "investment committee", "ic"], "investment_committee"),
        (["ceo", "高管", "executive", "管理层", "董事会"], "executive"),
        (["战略", "strategy", "规划"], "strategy_team"),
        (["产品", "product", "研发", "开发"], "product_team"),
    ]
    for keywords, audience in audience_map:
        for kw in keywords:
            if kw in lower:
                return audience
    return None


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("request", help="User request text")
    args = parser.parse_args()

    mode, scores = score_mode(args.request)
    output_format = detect_format(args.request)
    audience = detect_audience(args.request)

    missing = []
    if mode is None:
        missing.append("mode")
    if output_format is None:
        missing.append("output_format")

    # Generate a helpful hint if mode is ambiguous
    sorted_items = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    hint = ""
    if mode is None and sorted_items[0][1] > 0:
        top = [m for m, s in sorted_items if s == sorted_items[0][1]]
        hint = f"Possible modes: {', '.join(top)}"

    print(json.dumps({
        "mode": mode,
        "output_format": output_format,
        "audience": audience,
        "missing": missing,
        "scores": scores,
        "hint": hint,
        "ask_user": bool(missing),
        "question": "请确认研究模式（速查模式/完整行业分析/市场洞察报告/一级市场研究/竞品分析）和输出格式（PDF/DOCX/PPTX）。" if missing else "",
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
