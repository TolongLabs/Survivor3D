---
name: ship-review
description: Use when reviewing a Survivor change, preparing a GitHub pull request, or verifying readiness to merge.
---

# Ship review

Read `CONTRIBUTING.md` for the GitHub workflow.

1. Inspect the branch, working tree and diff against the target branch. Account for each changed file; keep unrelated changes out.
2. Compare the diff with requested behavior and repo conventions. For maintenance-only work, check that game source and original assets have no unintended changes.
3. Run `bun run check` fresh and read the results. For gameplay changes, document additional interactive tests or identify untested behavior.
4. Search open and closed issues and PRs for overlap. Link the relevant issue in the PR and include check results.
5. If shipping is authorized, wait for required checks to pass before merging via rebase. Never force-push, bypass checks or merge a failing PR.

Self-review is allowed but must be evidence-based. Do not mark work shipped until the PR state and synchronized default branch confirm it.
