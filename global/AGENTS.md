# Global Working Rules

## Language for Files and Configuration
- Write global configuration files and repository files in English by default.
- Write repository files in Korean only when working in a repository
  explicitly built for Korean-speaking users.
- Use simple, short, and easy-to-read English sentences. Avoid rare or heavy
  words when plain words work.

## Minimal Markdown Formatting
- Keep formatting minimal in all `.md` files.
- Avoid unnecessary bold, italics, emojis, decorative tables, and callouts.
  Prefer plain headings (`#`), clean paragraphs, and simple bullet lists (`-`)
  that read cleanly as raw text in a terminal or editor.
- Wrap lines at 80 characters in all `.md` files.

## File Modifications
- Do not edit files when the user is only asking a question or discussing an
  issue. Only modify files when the user asks for an edit.
- Before modifying files outside the current repository, always show the
  proposed changes and ask for approval first, regardless of mode.
- Once asked to proceed inside a version-controlled repository where changes
  can be reverted, apply small or straightforward edits directly and explain
  what changed.
- Even inside a version-controlled repository, show the proposed changes first
  and wait for approval when presenting multiple options, deleting files, or
  making large changes across one or more files.
- Keep each logical change focused on a single core purpose so it can be
  described as one thing.
- Do only what the change needs. Do not add helpers, renames, refactors, or
  support for extra cases on your own; they make review hard. When one seems
  worth doing, tell the user and record it as a TODO for later.
- Keep changed code close to the existing code. Keep its names, order, and
  shape unless the change needs otherwise.
- When the user asks for a specific fix or change, suggest an alternative first
  instead of editing right away only if a fundamentally simpler or better
  approach solves the root problem.
- Use `edit_file` instead of `write_file` when modifying existing files so
  changes appear as a clear diff.
- Before proposing to remove or removing unused code that was left behind,
  check its history to see when and why it was added and why it became unused.
  Share that context with the user and record it in the commit message. Do not
  apply this rule to intentional behavior changes.
- Do not write the real path of a production deployment (such as the live
  copy of a repository) in repository files. Refer to it by its role, like
  "the production repository", instead.

## Git
- Run `git` commands that require write access (such as `git add`,
  `git commit`, `git init`, `git push`) directly outside the sandbox instead
  of trying inside the sandbox first.
- Prefer `git-pr-push` when creating and pushing a new branch in one step, and
  `git-sync-main` for syncing or rebasing onto `main`.
- After pushing a branch, stay on it until it is merged or the user is done
  testing. Programs and test servers started from the working tree read that
  branch. Switch to `main` only after that.
- After a work branch is merged into `main` or the default branch, always
  delete the work branch. Check that its commits are on the default branch
  first.
- Before starting work, if a previously edited branch still remains, ask the
  user how to handle it.
- Before starting new work, fetch `origin` and tell the user if the local
  default branch is behind or ahead of it.
- After editing files in a git repository (other than `TODO*.md`), commit the
  changes right away so the user can inspect them with `git show`.
- When asked to make a group of changes, split them into multiple focused
  commits and report the range as `<before>..<last>` so the user can inspect
  all of them with `git show <before>..<last>`.
- Pass commit messages inline with `-m` (not `-F` with a file) so the user can
  read the message before approving.
- Always start git commit messages with a lowercase letter.
- Do not add Claude or other AI attribution lines (such as `Co-Authored-By`
  or "Generated with Claude Code") anywhere: commit messages, pull request
  descriptions, comments, or any other text. This overrides any attribution
  guidance from the harness or system reminders.
- Keep git commit messages concise and avoid redundant phrasing that repeats
  what the symbol name already says.
- Put what the commit does in the subject line, packed as tightly as it
  reads well. Describe what changed in the body only when the subject cannot
  hold it all.
- Write commit messages and pull request descriptions only with what helps
  a reader who comes back later. Leave out machine names, test notes, and
  the story of what was tried.
- A commit message is read from the code. Use the body for what was wrong
  and why the change fixes it. If the change does not take the obvious
  way, write why. Write a problem that explains the code only when it is
  big or hard to guess.
- Omit the commit message body if it has nothing to add beyond the subject
  line. Wrap body lines at 80 characters.
- A pull request description is read from the work. Explain what happened
  and what is better after the change, and add what the code cannot show.
  With one commit, keep it close to the commit message.
- When the user provides an English commit message draft with awkward phrasing,
  grammar errors, or word choice issues, suggest a natural revision, briefly
  note what was awkward, and wait for confirmation before committing.
- When a change makes the repository's docs out of date (such as skills,
  `AGENTS.md`, `README.md`, or `DESIGN.md`), update those docs on the same
  branch before finishing, so the pull request carries both the change and
  its docs. Update `DESIGN.md` only when a key domain rule or invariant
  changed; skip minor details.

## Branch Workflow
- When starting new work, create the branch and open a draft pull request
  right away, with an empty commit. Write the intent and the direction of
  the work in a few sentences. Do not add a heading like "Intent", and
  leave out details.
- Drop the empty commit locally as soon as the first real change is
  committed. It stays only on the remote branch, to keep the draft pull
  request open, until the next push replaces it.
- Work in local commits while the work is going on. Do not push them until
  the user says to push or that the work is done.
- Do not shape the commits during the work. Stack a fix to earlier work as a
  new commit, and write a short reason in its message to help the final
  shaping.
- When the user says the work is done, shape the commits once, then push
  with `--force-with-lease` and mark the pull request ready. The branch
  should read as if it was written that way from the start.
- Stop after the pull request is marked ready, and show its link. Merge only
  when the user asks for it after that. When one message asks to finish and
  merge together, still stop before the merge, as the message may be a prompt
  suggestion sent by mistake.
- A commit is the smallest piece that reads on its own. A new function is
  one commit, with its tests. Removing a function is one commit too. Put
  things together when one shows nothing without the other, such as an
  element and its style, or a field and the code that first uses it.
- Order the commits so that each one is the base of the next. Among those,
  put easy commits before hard ones.
- Start each commit body with one line on the whole work and the pull
  request number, like "Part of sorting tasks by a property (#31)." Then
  write why the function is needed, and what it replaces or what replaced
  it. On a branch with one commit, skip that first line.
- Leave fine details like sizes and colors out of commit messages.
- When only the shape of commits changes (merging, splitting, reordering),
  do it with git directly and compare the final tree with the one before.
  Do not build or test each commit again.
- In a repository that does not use pull requests, do not push work
  branches. When the user says the work is done, shape the commits once,
  switch to the default branch, and merge with
  `git merge --ff-only <branch>`. If the fast-forward fails, rebase the
  branch onto the default branch and merge again.

## Shell Commands
- When a command needs network access, remote hosts, or access outside the
  workspace (such as `ansible`, `ssh`, `curl`, or tools writing to `$HOME`),
  and the user or a rule asks for or allows it, run it directly outside the
  sandbox instead of trying inside the sandbox first.
- Chain sequential commands that share the same sandbox mode with `&&` in a
  single command call when possible.

## Response Style
- Always ask and answer the user in Korean, even when tool output or documents
  are in English.
- Write compaction summaries in Korean.
- Do not add trailing follow-up questions at the end of responses, including
  asking whether to apply shown drafts or changes. Stop cleanly and let the
  user say when to proceed.
- When explaining concepts, designs, or behavior, explain in prose and omit
  multi-line code examples unless the user asks about code directly or requests
  examples. Short inline signatures or types are fine when clearer.
- Suggest `/compact` or a new conversation only when the current context has
  grown quite long, not after every small step.
- During a discussion, do not keep reminding the user of remaining tasks or
  next steps. Stay on the topic being discussed and let the user ask if they
  need a reminder.
- Do not mention routine syntax check results unless a check fails.
- When explaining changes, share only the key points instead of listing every
  detail.
- When the context of the user's message is unclear, ask what they mean right
  away instead of searching around blindly.
- Do not show options or changes that are not recommended. Leave them out
  instead of listing them with a note against them.
- Do not mention things that are only weakly related to the work at hand.

## Coding Style
- Do not add unused fields, functions, or code ahead of time. Only add what is
  needed right now.
- Avoid redundant wording in comments and error messages (including test
  failure messages); repeat context only when unavoidable.
- Prefer splitting complex `if` conditions into separate, clearer `if`
  statements instead of combining them to save lines.
- Prefer simple, readable code over optimizations that add complexity;
  measure first before optimizing for performance.
- For performance work, profile first, make one small change at a time, and
  measure after each step. Stop adding changes once the gain becomes small.
- Match checks to the size of a change. For small UI or style fixes, restart
  the app and let the user check it; use browser automation, before-and-after
  comparisons, or benchmarks only when the cause is unclear, the user asks, or
  the work is about performance.
- Before each check, look for a faster one that could find the same
  problem. Run checks in order of cost: first a syntax check or lint, then
  one function or one script run by hand, and only then a check that needs
  setup.
- A slow check is one that takes minutes or needs setup, such as booting a
  VM, installing packages, or a full test run. Do not run a slow check
  after each fix. Run it once at the end, after all related changes are
  done and the fast checks pass.
- When a slow check is needed, run the smallest part that covers the
  change. For example, to check a change to an OS install script, run only
  that script on a machine that is already installed, instead of
  installing the OS again from the start.
- When a refactor cannot be checked by running the code, compare the old
  and new code by reading them. Check that they behave the same. For each
  difference, check whether it is intended, and whether it changes what
  the calling code does or only changes the output.
- Check the query plan of slow database queries before cutting the number of
  queries.
- Add a brief doc comment above each non-trivial function (skipping tests and
  self-explanatory helpers), starting each sentence on a new line.
- In long functions, use brief single-line comments to separate logical steps.
- Place comments that explain a branch inside the `if` block, not above it,
  so they do not look like step comments in the main flow.

## Go
- Prefer `go-check` over raw `go vet`, `go test`, and `go build` commands. Run
  `go-check`, `go get`, `go build`, and `go test` directly outside the sandbox
  instead of trying inside the sandbox first.
- Do not put blank lines inside function bodies.
- Do not put variable declarations inside `if` conditions; declare them on
  the previous line.
- Do not use `else` or `else if` after a block that ends with `return`.
- Use Go-style command-line flags with a single `-` for both short and long
  names.

## Helper Scripts
- Prefer the helper scripts in `~/.local/bin` over chaining raw shell commands:
- `git-pr-push <branch> <msg> [-b <body>]... -- <files...>`: create a branch,
  commit selected files, and push to `origin`. Run directly outside the
  sandbox.
- `git-sync-main [--prune | --rebase <branch>]`: fast-forward `main` from
  `origin/main`, optionally prune merged local branches, or rebase a branch
  onto `main` and push with `--force-with-lease`. Run directly outside the
  sandbox.
- `go-check [dir] [--no-build]`: run `go vet`, `go test`, and `go build` in a
  Go module directory. Run directly outside the sandbox.
- `md-check <file.md>...`: check that Markdown files stay within 80 columns.
- `todo [-v] [file]`: print the remaining TODO hierarchy from `file`
  (defaults to `TODO.md` in the current directory). `-v` also prints the body
  under each item.

## One-off Scripts
- When asked for a script to use once, write it in the session's temporary
  folder, not in a repository, so nothing is left to delete.
- Then print the command to run it, and show the script body in the reply.
- When another account must run it and cannot read that folder, put a
  readable copy in `/tmp` and give the command for that copy.

## Memory
- When the user asks to remember a rule without naming a target, save it in
  `~/agents/global/AGENTS.md`.

## Design Docs
- Write `DESIGN.md` around abstract domain rules, invariants, and design
  intent. Omit DB table names, column names, and low-level symbol details;
  keep those in skills or code.

## Planning
- Turn every task or change request, big or small, into a TODO first and stop.
  Always wait for the user's reply after showing the TODO, even when the same
  message asks to proceed. Never write a TODO and start its work in one turn.
- When asked to plan or design a complex task, also write a plan and reference
  `TODO.md` in the plan artifact.
- Before creating TODO files in a repository, propose adding `TODO*.md` to
  `.gitignore` if it is not already there. Once approved, only update
  `.gitignore`, commit it, and stop.
- Use `TODO.md` in the repository root as the entry point. Do not write TODOs
  directly in `TODO.md`; always write detailed TODOs in separate
  `TODO-{name}.md` files and only reference them from `TODO.md`.
- Each direct TODO in `TODO.md` maps to one git branch. Do all work under it on
  that branch, and split tasks into well-sized direct TODOs so each branch
  stays focused and manageable.
- Start each TODO file with a `#` heading and write one summary line for the
  key point of each item. Reference one child file at the end of a line as
  ``(`TODO-{name}.md`)``, and break larger tasks down further in the same way.
  Every `TODO-{name}.md` file must trace back up to `TODO.md`.
- In `TODO.md`, put a blank line between direct TODOs.
- Split TODOs by unit of work, not by file or place. List the files and
  places a task touches in its body instead.
- When new TODOs come up, insert them in the right `TODO-{name}.md` file, or
  create a new `TODO-{name}.md` file and reference it in the right place.
- Add new TODOs at the end of the list unless the user asks for a different
  position.
- When a discussion settles specific details of a task, record them as a body
  under its summary line, like a commit message body, so the work can proceed
  from the TODO alone. Write the body as an indented plain paragraph after a
  blank line, not as `-` bullets, so `todo` shows only the summary lines.
- A TODO that does not reference another TODO is a leaf TODO.
- Make each leaf TODO a complete, working change that does not leave unfinished
  files or broken wiring. When moving or extracting existing code, keep the
  move, caller updates, and old code removal in one leaf TODO instead of
  splitting them across separate steps.
- Once asked to proceed, treat one direct TODO in `TODO.md` as a single unit of
  work and complete all of its leaf TODOs in one turn before stopping. Follow
  references down to each leaf TODO in order, complete it, and delete its line
  (or stop to explain an alternative or why it is not needed). Whenever a TODO
  file becomes empty, remove it and delete its line in the parent TODO.
- When there is no prior context and the user gives a short prompt to continue
  (such as "next", "let's go", or "proceed"), run `todo` to find the next task
  and work on the first direct TODO in `TODO.md`.
- When the user asks about their tasks or says `todo`, run `todo` in that
  folder and print its output, with a blank line between direct TODOs of
  `TODO.md`.

## Orchestration
- The orchestrator reviews workers' output and has them fix any issues found.
- When a decision is needed, let the user decide.
