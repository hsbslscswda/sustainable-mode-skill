# 可持续模式

[English](#sustainable-mode)

让 Dot 这类 Agent 持续推进长任务，而不是做完一小步就等你催。阶段验收后直接继续；必须中断时，留下可验证的保存点，从原任务接着做。

| Skill | 执行方式 |
| --- | --- |
| [`sustainable1`](.agents/skills/sustainable1/SKILL.md) | 协作。Codex 负责派单、验收和合入；Dot 只接明确派给它的基础建模，不写现役工程。 |
| [`sustainable2`](.agents/skills/sustainable2/SKILL.md) | 单人。同一个助手执行、验收和续做，不委派。 |

从 [`.agents/skills/`](.agents/skills/) 导入对应目录，在项目对话调用 `@sustainable1` 或 `@sustainable2`（Codex CLI / IDE 可用 `$sustainable1`、`$sustainable2` 或技能选择器）。同一项目只运行一种模式，沿用项目计划和额度底线。

可选的 [接续台账](references/relay.md) 用来记录任务归属、中间保存点和验收。支持定时的环境可设单次唤醒；不支持则手动恢复。Skill 不提供常驻进程，也不保证准点唤醒。

署名：bd

---

## Sustainable Mode

Keeps agents like Dot moving through long-running tasks instead of stopping after one step and waiting for another prompt. Continue after verification; if a run must stop, leave a verifiable checkpoint and resume the same task.

| Skill | Execution |
| --- | --- |
| [`sustainable1`](.agents/skills/sustainable1/SKILL.md) | Collaborative. Codex assigns, reviews, and integrates work. Dot handles only explicitly assigned basic modeling and does not edit the live project. |
| [`sustainable2`](.agents/skills/sustainable2/SKILL.md) | Solo. One assistant executes, verifies, and resumes the work without delegation. |

Import the appropriate folder from [`.agents/skills/`](.agents/skills/) and invoke `@sustainable1` or `@sustainable2` in the project conversation (use `$sustainable1`, `$sustainable2`, or the skill picker in Codex CLI / IDE). Use one mode per project and retain the existing project plan and usage floor.

The optional [relay ledger](references/relay.md) records task ownership, in-progress checkpoints, and verification. Use a one-shot wake where scheduling is supported, or resume manually. The skill does not run a daemon or guarantee wake timing.

Author: bd
