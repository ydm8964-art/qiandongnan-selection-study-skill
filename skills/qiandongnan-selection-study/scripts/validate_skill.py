#!/usr/bin/env python3
"""Read-only structural and runtime-state checks for this skill."""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path


REQUIRED_REFERENCES = {
    "automation-setup.md",
    "coverage-and-review.md",
    "daily-current-affairs.md",
    "daily-question-blueprint.md",
    "exam-profile.md",
    "grading-and-corrections.md",
    "historical-paper-monitor.md",
    "runtime-state.md",
    "saturday-paper-blueprint.md",
    "study-cycle.md",
    "system-health.md",
}

REQUIRED_STATE = {
    "correction-log.md",
    "coverage-matrix.md",
    "current-affairs-index.md",
    "historical-paper-index.md",
    "progress.md",
    "question-index.md",
}

REQUIRED_SCRIPTS = {"validate_learning_pack.py", "validate_skill.py"}

LINK_PATTERN = re.compile(r"\[[^\]]+\]\((?!https?://|#)([^)]+\.md)\)")
QUESTION_ID_PATTERN = re.compile(r"^\|\s*(\d{8}-[A-Z]+(?:-[A-Z])?-\d{2})\s*\|")
URL_PATTERN = re.compile(r"https?://[^\s|>)]+")

REQUIRED_ACTIVE_PHRASES = {
    "SKILL.md": ("20道单选、10道多选", "建议120分钟", "saturday-paper-blueprint.md"),
    "references/daily-question-blueprint.md": ("周五 | 14 | 6 | 20",),
    "references/grading-and-corrections.md": ("单选、多选题量与客观题分值来自用户对2026年考试的直接回忆", "合计 | 100"),
    "references/saturday-paper-blueprint.md": ("700—1100字", "500—650字", "每4套中3套活动通知", "33个题号、34个作答小项"),
}

FORBIDDEN_ACTIVE_PHRASES = {
    "除周四外默认约80%单选",
    "默认建议180分钟",
    "每两套至少1套活动通知",
    "材料题、议论文、公文",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--workspace",
        type=Path,
        help="Optional learning workspace containing .qiandongnan-selection-study/.",
    )
    return parser.parse_args()


def duplicates(values: list[str]) -> list[str]:
    return sorted(value for value, count in Counter(values).items() if count > 1)


def check_skill(skill_dir: Path, errors: list[str], warnings: list[str]) -> None:
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        errors.append("缺少 SKILL.md")
        return

    text = skill_md.read_text(encoding="utf-8")
    if not text.startswith("---\n") or "name: qiandongnan-selection-study" not in text:
        errors.append("SKILL.md frontmatter 不完整或名称不匹配")

    reference_dir = skill_dir / "references"
    state_dir = skill_dir / "state"
    missing_refs = sorted(name for name in REQUIRED_REFERENCES if not (reference_dir / name).is_file())
    missing_state = sorted(name for name in REQUIRED_STATE if not (state_dir / name).is_file())
    missing_scripts = sorted(name for name in REQUIRED_SCRIPTS if not (skill_dir / "scripts" / name).is_file())
    if missing_refs:
        errors.append("缺少 reference: " + ", ".join(missing_refs))
    if missing_state:
        errors.append("缺少状态模板: " + ", ".join(missing_state))
    if missing_scripts:
        errors.append("缺少校验脚本: " + ", ".join(missing_scripts))

    for relative, phrases in REQUIRED_ACTIVE_PHRASES.items():
        path = skill_dir / relative
        if not path.is_file():
            continue
        active_text = path.read_text(encoding="utf-8")
        for phrase in phrases:
            if phrase not in active_text:
                errors.append(f"{relative} 缺少主模板一致性标记: {phrase}")

    active_files = [skill_md, *(reference_dir / name for name in REQUIRED_REFERENCES)]
    for path in active_files:
        if not path.is_file():
            continue
        active_text = path.read_text(encoding="utf-8")
        for phrase in FORBIDDEN_ACTIVE_PHRASES:
            if phrase in active_text:
                source = path.relative_to(skill_dir)
                errors.append(f"{source} 残留旧口径: {phrase}")

    for markdown_file in skill_dir.rglob("*.md"):
        markdown = markdown_file.read_text(encoding="utf-8")
        for relative in LINK_PATTERN.findall(markdown):
            target = (markdown_file.parent / relative).resolve()
            if not target.is_file():
                source = markdown_file.relative_to(skill_dir)
                errors.append(f"{source} 引用不存在: {relative}")

    agent_yaml = skill_dir / "agents" / "openai.yaml"
    if not agent_yaml.is_file():
        errors.append("缺少 agents/openai.yaml")
    elif "$qiandongnan-selection-study" not in agent_yaml.read_text(encoding="utf-8"):
        warnings.append("agents/openai.yaml 的 default_prompt 未显式调用 Skill")


def check_runtime(runtime: Path, errors: list[str], warnings: list[str]) -> None:
    if not runtime.is_dir():
        warnings.append(f"未发现运行状态目录: {runtime}")
        return

    missing = sorted(name for name in REQUIRED_STATE if not (runtime / name).is_file())
    if missing:
        errors.append("运行状态缺少文件: " + ", ".join(missing))

    progress = runtime / "progress.md"
    if progress.is_file():
        text = progress.read_text(encoding="utf-8")
        if "目标考试年度：" not in text:
            errors.append("progress.md 缺少目标考试年度")
        if "状态架构版本：" not in text:
            warnings.append("progress.md 尚未标记状态架构版本，可按增量迁移规范补齐")

    question_index = runtime / "question-index.md"
    if question_index.is_file():
        ids = [
            match.group(1)
            for line in question_index.read_text(encoding="utf-8").splitlines()
            if (match := QUESTION_ID_PATTERN.match(line))
        ]
        repeated = duplicates(ids)
        if repeated:
            errors.append("发现重复题目ID: " + ", ".join(repeated))

    current_affairs = runtime / "current-affairs-index.md"
    if current_affairs.is_file():
        urls: list[str] = []
        for line in current_affairs.read_text(encoding="utf-8").splitlines():
            if not line.startswith("|"):
                continue
            urls.extend(URL_PATTERN.findall(line))
        repeated = duplicates(urls)
        if repeated:
            warnings.append("发现重复时政链接: " + ", ".join(repeated))


def main() -> int:
    args = parse_args()
    skill_dir = Path(__file__).resolve().parents[1]
    errors: list[str] = []
    warnings: list[str] = []

    check_skill(skill_dir, errors, warnings)
    if args.workspace:
        check_runtime(args.workspace.resolve() / ".qiandongnan-selection-study", errors, warnings)

    for item in warnings:
        print(f"WARNING: {item}")
    for item in errors:
        print(f"ERROR: {item}")

    if errors:
        print(f"FAIL: {len(errors)} error(s), {len(warnings)} warning(s)")
        return 1
    print(f"PASS: 0 error(s), {len(warnings)} warning(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
