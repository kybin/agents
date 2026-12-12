# Repository Rules

These rules apply only to this repository. They override the global Git rules
in `global/AGENTS.md`.

## Git
- Never push branches, and do not ask whether to push.
- When a branch is finished, switch to `main` and merge it with
  `git merge --ff-only <branch>`.
- If the fast-forward fails, rebase the branch onto `main` and merge again.
