#!/usr/bin/env python3
"""Validate a generated daily learning pack before state cursors advance."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


DATE_PATTERN = re.compile(r"（(\d{4})年(\d{1,2})月(\d{1,2})日")
QUESTION_PATTERN = re.compile(r"^(\d{1,2})\.\s", re.MULTILINE)
ANSWER_ROW_PATTERN = re.compile(r"^\| 答案 \|(.+)$", re.MULTILINE)
URL_PATTERN = re.compile(r"https?://[^\s)>|]+")

WEEKDAY_BLUEPRINTS = {
    0: (11, 4),  # Monday
    1: (11, 4),
    2: (11, 4),
    3: (10, 5),
    4: (14, 6),
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("pack", type=Path, help="Markdown learning pack to validate")
    return parser.parse_args()


def section(text: str, start: str, end: str | None = None) -> str:
    start_index = text.find(start)
    if start_index < 0:
        return ""
    end_index = text.find(end, start_index + len(start)) if end else -1
    return text[start_index:end_index if end_index >= 0 else None]


def count_item_rows(text: str) -> int:
    overview = section(text, "## 一、", "## 二、")
    rows = 0
    for line in overview.splitlines():
        if not line.startswith("|") or "---" in line or "层级" in line:
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if cells and cells[0] in {"中央", "贵州", "贵州省", "黔东南", "黔东南州", "凯里", "凯里市"}:
            rows += 1
    return rows


def question_counts(text: str) -> tuple[int, int, list[int]]:
    question_part = section(text, "## 三、今日预测题", "<details>")
    single = section(question_part, "### 单项选择题", "### 多项选择题")
    multiple = section(question_part, "### 多项选择题")
    single_ids = [int(value) for value in QUESTION_PATTERN.findall(single)]
    multiple_ids = [int(value) for value in QUESTION_PATTERN.findall(multiple)]
    return len(single_ids), len(multiple_ids), single_ids + multiple_ids


def answer_values(text: str) -> list[str]:
    match = ANSWER_ROW_PATTERN.search(text)
    if not match:
        return []
    return [cell.strip() for cell in match.group(1).strip("|").split("|") if cell.strip()]


def main() -> int:
    args = parse_args()
    errors: list[str] = []
    warnings: list[str] = []

    if not args.pack.is_file():
        print(f"ERROR: 学习包不存在: {args.pack}")
        return 1

    text = args.pack.read_text(encoding="utf-8")
    date_match = DATE_PATTERN.search(text)
    expected: tuple[int, int] | None = None
    if date_match:
        from datetime import date

        pack_date = date(*(int(value) for value in date_match.groups()))
        expected = WEEKDAY_BLUEPRINTS.get(pack_date.weekday())
    else:
        warnings.append("标题中未解析到日期，无法按星期核对题型")

    item_count = count_item_rows(text)
    if not 3 <= item_count <= 8:
        errors.append(f"今日速览事项数应为3—8条，实际{item_count}条")

    single_count, multiple_count, question_ids = question_counts(text)
    if expected and (single_count, multiple_count) != expected:
        errors.append(
            f"题型不符合星期蓝图：应为{expected[0]}单选＋{expected[1]}多选，"
            f"实际{single_count}单选＋{multiple_count}多选"
        )
    if question_ids and question_ids != list(range(1, len(question_ids) + 1)):
        errors.append("题号不连续或重复")

    answers = answer_values(text)
    if len(answers) != len(question_ids):
        errors.append(f"答案数量与题目数量不一致：{len(answers)}个答案/{len(question_ids)}道题")
    if answers.count("ABCD") > max(1, multiple_count // 10):
        errors.append(f"多选全选答案过多：{answers.count('ABCD')}题")

    required_conversion = ("材料归纳", "措施", "论述", "公文")
    conversion = section(text, "遴选转化卡", "来源与时效说明")
    if not conversion:
        errors.append("缺少遴选转化卡")
    else:
        for phrase in required_conversion:
            if phrase not in conversion:
                errors.append(f"遴选转化卡缺少：{phrase}")

    if "修订版本：" not in text:
        warnings.append("未标学习包修订版本；首次生成可用v1")

    analysis = section(text, "答案与逐题解析", "</details>")
    analysis_ids = QUESTION_PATTERN.findall(analysis)
    if len(analysis_ids) != len(question_ids):
        errors.append(f"逐题解析数量不一致：{len(analysis_ids)}条解析/{len(question_ids)}道题")
    if len(URL_PATTERN.findall(analysis)) < len(question_ids):
        errors.append("逐题解析中的来源链接少于题目数量")

    for item in warnings:
        print(f"WARNING: {item}")
    for item in errors:
        print(f"ERROR: {item}")
    if errors:
        print(f"FAIL: {len(errors)} error(s), {len(warnings)} warning(s)")
        return 1
    print(
        f"PASS: {item_count}条事项，{single_count}道单选，{multiple_count}道多选，"
        f"{len(answers)}个答案，0 error(s), {len(warnings)} warning(s)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
