# Safe-Refactor

A Claude skill that makes code **smaller, cleaner and easier to understand without changing
what it does**. It audits before and after, and never edits without your approval.

It is aimed at code that is longer or more complex than it needs to be, including AI-generated
code that re-implements helpers your project already has.

## How it works

1. **Pre-audit** — records build, test and lint results, and maps every use of what may change.
2. **Plan** — shows what would change, why, and the risk. Waits for your approval.
3. **Safety net** — writes characterization tests where coverage is missing.
4. **Refactor** — one change, one check, one commit, on its own branch.
5. **Post-audit** — repeats the same checks and reviews the diff.
6. **Report** — PASS, PASS WITH RISKS or FAIL, including what could not be verified.

It will not refactor on top of a failing build or uncommitted work, and it does not push or
merge unless you ask.

## Install

In Claude Code:

```text
/plugin marketplace add GabrielVianaNunes/Safe-Refactor
/plugin install safe-refactor@safe-refactor
```

Or copy [`skills/safe-refactor/SKILL.md`](skills/safe-refactor/SKILL.md) to
`~/.claude/skills/safe-refactor/SKILL.md`.

Requires Git. The shell commands in the skill need a POSIX shell (Git Bash on Windows).

## Use

Ask in your own words:

> Simplify the payments module.

> This file is way too long. Refactor it.

Claude can also *propose* a refactor on its own when a frequently changed, hard-to-read file is
touched, when new code duplicates existing logic, when the code slowed a task down, or after
100 commits since the last check.

A skill is not a background process, so those checks happen only when Claude loads it. To make
that more reliable, add this to your project's `CLAUDE.md`:

```markdown
After finishing a feature, use the safe-refactor skill to check whether a refactor is worth proposing.
```

## Limits

- No tool can prove that behavior is unchanged. The skill reports what it verified and what it
  did not. Review the diff before merging.
- The 100-commit fallback is a chosen convention, not a research result.

## Background

Design notes and sources: [design document](docs/superpowers/specs/2026-12-22-safe-refactor-design.md).

## License

[MIT](LICENSE)
