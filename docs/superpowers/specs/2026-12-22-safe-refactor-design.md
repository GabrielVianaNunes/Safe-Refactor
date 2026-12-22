# safe-refactor — design

## Goal

A single-file skill that makes code **smaller, cleaner and easier to understand without
changing what it does**. The main target is code that is longer or more complex than it needs
to be, including AI-generated code that re-implements what the project already has.

## Scope

- One `SKILL.md`, with no scripts and no reference files.
- Language-agnostic.
- Distributed as a Claude Code plugin; the skill folder can also be copied by hand.

## Behavior

| Phase | Changes code? | Output |
|---|---|---|
| 1. Pre-audit | No | Baseline results, reference map, public surface, metrics |
| 2. Plan | No | Proposed changes with risk; **user approval required** |
| 3. Safety net | Tests only | Characterization tests where coverage is missing |
| 4. Refactor | Yes | One change, one check, one commit |
| 5. Post-audit | No | Same commands as the pre-audit, compared; independent diff review |
| 6. Report | No | PASS, PASS WITH RISKS or FAIL, with unverified items listed |

## Triggers

The skill runs when the user asks. Otherwise it only *proposes*, when code activity justifies it:

1. A file that is both frequently changed and hard to read was touched.
2. New code duplicates logic that already exists.
3. The current task was slowed down by how the code is written.
4. Fallback: 100 commits since the last check.

The checkpoint is stored in the repository's local git config (`refactor.lastcheck`), so nothing
is added to the working tree. It does not travel between clones.

A skill is not a background process. These checks happen only while the skill is loaded.

## Safety rules

- Refuse on a broken baseline, uncommitted work, or generated or third-party code.
- Never mix refactoring with fixes or features. Report bugs; do not fix them.
- Public interfaces and persisted data use expand → migrate → contract, with approval.
- Never push or merge unless asked.

## Evidence and its limits

- Definition of refactoring: <https://martinfowler.com/bliki/DefinitionOfRefactoring.html>
- Workflows: <https://martinfowler.com/articles/workflowsOfRefactoring/fallback.html>
- Parallel change: <https://martinfowler.com/bliki/ParallelChange.html>
- Small changes: <https://google.github.io/eng-practices/review/developer/small-cls.html>
- Large-scale changes: <https://abseil.io/resources/swe-book/html/ch22.html>
- Characterization tests: <https://michaelfeathers.silvrback.com/characterization-testing>
- Hotspots: <https://codescene.io/docs/guides/technical/hotspots.html>
- Redundancy in AI-generated code: <https://arxiv.org/html/2601.21276v1>

No source validates a trigger formula or a commit count. The 100-commit fallback and every
numeric threshold are chosen conventions.

## Testing

Three small fixture projects, each run with and without the skill: a name referenced only as a
string, a module with no tests, and a public interface with edge-case behavior.

First run (one sample per configuration): with the skill, all three projects kept identical
behavior under the comparison probes. Without it, two kept identical behavior and one changed
the wording of an error message. Only the runs with the skill worked on a branch, committed
characterization tests (where tests were missing or thin) and listed what was not verified.
They used about 15% more tokens and took about 2.5 times as long. These fixtures are small and
do not show how the skill behaves on a large codebase. The approval gate was not tested,
because the prompts approved the plan in advance.
