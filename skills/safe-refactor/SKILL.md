---
name: safe-refactor
description: Make code smaller, cleaner and easier to understand without changing its behavior, with an audit before and after. Use whenever the user asks to refactor, simplify, clean up, shorten, deduplicate or untangle code, says code is too long, bloated, confusing, overengineered or "AI slop", or wants technical debt reduced, even without the word "refactor". Also use after finishing a feature or a long coding session, to check whether the code that was just written or touched now justifies proposing a refactor.
---

# Safe Refactor

Refactoring changes the internal structure of code to make it easier to understand and cheaper
to change, **without changing its observable behavior**. Here the goal is also less code: fewer
duplicates, fewer layers, fewer concepts to hold in your head.

A simpler program that behaves differently is a bug, not a refactoring. So the rule behind every
step below is: **what you cannot verify, you do not claim, and what you cannot make safe, you do
not change.**

## What counts as behavior

Preserve all of these, not only return values:

- Output, exit codes, error types and messages, and logs that something may parse
- Public API: exports, CLI flags, HTTP routes, payload shapes
- Persisted data: serialized formats, database schema, cache keys, queue and event names
- Names used as strings: reflection, dependency injection, ORM, templates, dynamic imports
- Config keys and environment variables
- Order of side effects, transactions, concurrency and async timing
- Null, empty and boundary handling, numeric precision, performance class

Existing bugs are behavior too. Report them to the user and leave them as they are.

## When to run

**The user asked:** go to Phase 1 with the scope they gave. If they gave none, pick candidates
with the signals below and let them choose.

**Nobody asked:** you may only *propose*. Finish the current task first, then propose if one of
these holds **and reading the code confirms a real problem**:

1. You touched a file that is both changed often and hard to read.
2. New code duplicates logic that already exists in the project.
3. The task was slowed down by how the code is written.
4. 100 commits have passed since the last check.

Keep the proposal to a few lines: what, where, why it is worth it. If the user declines or
nothing is worth doing, move the checkpoint so they are not asked again.

```bash
# Commits since the last check (empty BASE means never checked)
BASE=$(git config --local --get refactor.lastcheck)
[ -n "$BASE" ] && git rev-list --count --no-merges "$BASE"..HEAD

# Hotspots: score (commits x lines), commits, lines, file
git log --since="12 months ago" --no-merges --format= --name-only -- . |
  sed '/^$/d' | sort | uniq -c | sort -rn | head -20 |
  while read -r n f; do
    [ -f "$f" ] && l=$(wc -l < "$f") && printf '%s\t%s\t%s\t%s\n' "$((n*l))" "$n" "$l" "$f"
  done | sort -rn

# Record a completed check
git config --local refactor.lastcheck "$(git rev-parse HEAD)"
```

These commands need a POSIX shell (Git Bash on Windows). Ignore lockfiles and generated,
vendored, minified or snapshot files in the results. If `BASE` is no longer an ancestor of
`HEAD` (rebase, shallow clone), treat the project as never checked. Squash merges make commit
counts small, so also look at how much changed. A project that was never checked has no count:
rely on the other three signals.

The score only says where to look. A long file that reads well needs nothing.

## Phase 1: Pre-audit (read-only)

Stop and explain, without changing anything, if:

- the project is not under version control (offer to initialize it)
- there is uncommitted work (ask the user to commit or stash it; it is theirs)
- the build or tests already fail (refactoring needs a known-good starting point)
- the target is generated, vendored or third-party code

Then record the baseline, keeping the exact commands so Phase 5 can repeat them:

1. **Results:** build, type check, linter and tests. Note existing warnings. Run tests twice to
   expose flaky ones.
2. **Coverage:** which parts of the target are exercised by tests.
3. **Reference map:** for each thing you might rename, move, merge or delete, find its
   definition and every use. Use language tooling where you have it, then also search text:
   strings, config, templates, docs, CI, SQL, scripts. A clean symbol search is not proof,
   especially in dynamic languages.
4. **Public surface:** what code outside this repository can depend on.
5. **Metrics:** lines, duplicated blocks, longest functions and deepest nesting in the target.

Ask first of any new-looking code: **does this already exist in the project?** Re-implementing
an existing helper in different words is a common source of bloat, and linters rarely catch it.

## Phase 2: Plan, then wait for approval

Show the user, in the language they are using:

- each change, the problem it solves and its risk
- which tests will be added first
- what you found but will not touch, and why
- suspected bugs

**Do not edit anything until the user approves.** This applies even when they asked for the
refactoring, because they have not yet seen what it involves.

Keep the plan small enough to review. Prefer a few valuable changes over cleaning everything;
code improves over several passes. If a change would not make the code noticeably easier to
work with, leave it out.

## Phase 3: Safety net

Create a branch following the project's conventions.

Where the code you will change is not covered, write **characterization tests** that record what
it does now, not what it should do: call it, assert a placeholder, run, then paste in the real
result. Cover the edges: empty, null, zero, boundaries, errors. Confirm they pass on the
untouched code and commit them separately.

If the code cannot be tested, limit yourself to tool-driven renames and removals that a
compiler verifies, and say so. If even that is not verifiable, do not change it.

## Phase 4: Refactor

Repeat: **one named change → run the fast checks → commit.** Run the full suite after each
group of related changes. If a check fails, revert that step and try a smaller one. Never patch
forward, and never edit an assertion to make a test pass.

Follow the repository's commit conventions and the user's preferences for authorship. Do not
push or merge unless asked.

**Renaming, moving or changing a signature:** update the definition and every use in the
reference map in one commit, only if that commit stays small and every caller is in the
repository. Otherwise add the new form, make the old one delegate to it, migrate callers, and
remove the old one last. For public interfaces and persisted data, removal needs explicit
approval. Afterwards search for the old name and account for every remaining hit.

### Simplifications and their traps

Each of these looks harmless and can change behavior. Check the right column first.

| Simplification | Check before applying |
|---|---|
| Merge a re-implemented helper | Compare edge cases: null, empty, rounding, locale, errors, mutation. Similar is not equal |
| Remove `try/catch` | It may swallow, translate, log, retry or clean up. Usually only a bare rethrow is safe |
| Remove a defensive check | Prove every caller guarantees it. Keep checks on input, network and files; static types do not validate runtime data |
| Inline a single-use wrapper | It may be public, a mock target, a registration point, or bind `this` |
| Collapse a one-implementation interface or factory | Plugins, test doubles, classes chosen by config |
| Delete unused code, parameters or options | Reflection, string names, templates, outside consumers, positional arguments, import side effects |
| Flatten nesting with guard clauses | Evaluation order, `finally` and cleanup, side effects between conditions |
| Merge conditions | Short-circuiting, truthiness of `0`, `""` and `null`, branch order |
| Replace a loop with a library call | Laziness, sort stability, mutation, early exit, sequential versus parallel `await` |
| Remove temporaries, caches or copies | Aliasing, repeated side effects, performance |
| Remove `async` or a redundant `await` | Timing, synchronous throw versus rejected promise, `await` inside `try` |
| Remove comments | Delete only those that restate the code. Keep reasons, licences, tool directives, doc-generator input |
| Remove logs | Something may parse or alert on them |

**Smaller is not the same as clearer.** Do not produce dense one-liners, clever tricks or
abstractions added only to lower a number. If the result takes longer to understand, revert it.

## Phase 5: Post-audit

1. Repeat the Phase 1 commands. No new failures or warnings, and no fewer tests.
2. Characterization tests pass **unmodified**. Other test edits are mechanical only (imports,
   renamed symbols); no skipped, deleted or loosened tests.
3. The public surface is unchanged, or every change was approved.
4. Old names are gone, including in strings and config.
5. Review the whole diff against "What counts as behavior" and the trap table. If you can start
   a subagent with no memory of this session, have it review the diff, because the author tends
   to see what they meant to write. Every hunk must be explained by a planned change.
6. Compare metrics. Count production code separately from the added tests. Moving complexity
   elsewhere is not an improvement. If production code grew, justify it or revert.

A new failure you cannot resolve with a smaller step, an unexplained hunk, or an unapproved
surface change means **FAIL**: revert to the baseline and say what happened.

## Phase 6: Report

```markdown
**Verdict:** PASS | PASS WITH RISKS | FAIL
**Changed:** <change: why it is simpler>
**Before → after:** <lines, duplicates, longest function, tests>
**Verified:** <commands run and their results>
**Not verified:** <what has no evidence; never omit this line>
**Found but left alone:** <suspected bugs, risky areas>
```

Then record the checkpoint and leave the branch for the user to review.
