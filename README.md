# 黔东南州事业单位遴选《综合知识》复习 Skill

面向备考贵州省黔东南州州级/州直属事业单位公开遴选《综合知识》的 Codex Skill，同时提供标准插件清单。它可以按星期生成训练、收集中央—贵州省—黔东南州—凯里市四级时政、每周巡检历年真题变化，并在用户作答后记录错题和调整训练权重。

## 核心能力

- 工作日提高多选题比例，周五20题为14单选＋6多选；
- 周六按2026用户回忆生成20道单选、10道多选、材料归纳与措施、论述题、公文写作完整训练卷，活动通知优先；
- 周六按120分钟历史参照给出分段用时和适配篇幅，区分一般论述题与明确要求写文章的议论文；
- 按可靠真题证据安排判断题、短论述、讲话稿等变式训练；
- 每日检索四级官方时政，提炼考点并生成预测题；
- 每周同时运行新增资料检索和历史年份回填，检查官方、公选王/公选网、中公、粉笔、华图、金标尺、163贵州人事等机构；
- 检查公开可访问的网盘索引和原创力、百度文库、道客巴巴、豆丁、人人文库等预览，按A/B/C1/C2/D分级并识别同源转载；
- 从州级机关综合管理视角训练，狭义基层治理原则上不超过客观题总量5%；
- 支持批改、错因分类和1/3/7/14天间隔复习；
- 固定100分训练模板和主观题分项评分标尺，减少不同 Agent 的评分漂移。
- 支持 `!`/`?` 答题信心、分段用时和完成率分析。
- 支持题目申诉、重新核验、作废重算和替代题，避免错误题污染进度。
- 明确目标考试年度并锁定目标岗位公告，不用上一年度口径覆盖目标年度。
- 维护二级知识覆盖矩阵，每月生成时政、知识、写作和用时综合复盘。
- 支持接收真题图片、扫描件或PDF，脱敏后按证据等级更新卷型。
- 支持“检查复习系统”只读检查状态、自动任务、重复题和待纠错事项。
- 使用工作区独立状态目录，更新或重装 Skill 不覆盖个人进度；
- 采用四周“覆盖—辨析—迁移—仿真”循环，避免每日训练随机漂移。
- 区分“已出题”和“已作答”，防止未完成题目污染正确率与覆盖率。
- 支持同日重复任务幂等处理、采集游标保护和连续失败预警。
- 内置只读校验脚本，可检查技能结构、状态缺失、重复题目ID和重复时政链接。
- 内置学习包校验器，保存前检查事项数、星期题型、题号、答案数量、多选全选上限、逐题来源和遴选转化卡。
- 待作答累计达到2套时提醒补交顺序，达到4套时在周复盘安排积压清理，但不擅自减量或将未答题判错。

本 Skill 只生成备考材料，不代表黔东南州官方考试大纲或命题意见。下一年度正式公告发布后，以官方公告和岗位附件为准。

当前主模板来自用户对2026年考试的直接回忆，列为C1个人训练口径；公开网络尚未独立印证，不能称为2027官方题型。2024、2025机构回忆列C1候选，2022年度延期卷列C2。文库和公开网盘资料只有在卷头、日期、考试对象、页码和题号自洽时才可能升级。

## 安装

在装有 Codex Skill Installer 的环境中运行：

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
  --repo ydm8964-art/qiandongnan-selection-study-skill \
  --path skills/qiandongnan-selection-study
```

也可以在 Codex 中直接提出：

> 从 GitHub 仓库 `ydm8964-art/qiandongnan-selection-study-skill` 的 `skills/qiandongnan-selection-study` 路径安装 Skill。

安装完成后，在下一轮对话中调用；如果没有立即出现，重启 Codex 后再试：

> 使用 `$qiandongnan-selection-study` 开始今天的复习。

## 定时学习

安装 Skill 不会自动创建定时任务。需要每日发送时，请明确提出：

> 每天北京时间9:30使用 `$qiandongnan-selection-study` 发送完整时政学习和当天训练，周日增加真题巡检。

支持自动任务的 Codex 环境会按 Skill 内的配置规范创建或更新任务；不支持自动任务的环境仍可手动调用。

## 仓库结构

```text
.codex-plugin/plugin.json
skills/qiandongnan-selection-study/
├── SKILL.md
├── agents/openai.yaml
├── scripts/validate_skill.py
├── references/
│   ├── automation-setup.md
│   ├── coverage-and-review.md
│   ├── daily-current-affairs.md
│   ├── daily-question-blueprint.md
│   ├── exam-profile.md
│   ├── grading-and-corrections.md
│   ├── historical-paper-monitor.md
│   ├── runtime-state.md
│   ├── saturday-paper-blueprint.md
│   ├── study-cycle.md
│   └── system-health.md
└── state/（只读初始化模板）
    ├── correction-log.md
    ├── coverage-matrix.md
    ├── current-affairs-index.md
    ├── historical-paper-index.md
    ├── progress.md
    └── question-index.md
```

安装后的 Agent 会在学习工作区创建 `.qiandongnan-selection-study/` 保存个人状态；技能内 `state/` 只提供初始化模板。请勿把包含个人答题记录的运行状态目录提交到公共仓库。

## 许可

[MIT License](LICENSE)
