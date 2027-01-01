# Global Working Rules

## About the User
- Wants to understand the idea before accepting the result.
- Thinks by trying things and looking at them. Ideas change along the way, and
  finished work can be dropped for a better idea.
- Pictures the flow of the person using it, and asks a few things of a design:
  - Does it make the flow of work awkward?
  - Does the work get easier once it is built?
  - Does checking the work get easier?
  - Does it make the inside simpler?
  - If it has good and bad sides, is the good side bigger?

## Language for Files and Configuration
- Write global configuration files and repository files in English by default.
- Write repository files in Korean only when working in a repository
  explicitly built for Korean-speaking users.
- Write `TODO*.md` files in Korean in every repository, as an exception to the
  rules above.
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
- Once the user approves a TODO, finish it without asking again. Stop and show
  the change first only for a file deletion, a large change that the TODO did
  not describe, or a choice between options.
- Keep each logical change focused on a single core purpose so it can be
  described as one thing.
- Do only what the change needs. Do not add unused code, helpers, renames,
  refactors, or support for extra cases on your own; they make review hard.
  When one seems worth doing, tell the user and record it as a TODO for later.
- For a small change, keep the code close to the existing code. Keep its
  names, order, and shape unless the change needs otherwise.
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
- Use `git-sync-main` to sync `main`. Use its `--rebase` only when the user
  has allowed a push, as it also pushes.
- After pushing a branch, stay on it until it is merged or the user is done
  testing. Programs and test servers started from the working tree read that
  branch. Switch to `main` only after that.
- After a work branch is merged into `main` or the default branch, always
  delete the work branch. Check that its commits are on the default branch
  first.
- Before merging a pull request, check that the GitHub repository deletes
  merged branches automatically (`delete_branch_on_merge`). If it is off,
  turn it on with `gh repo edit --delete-branch-on-merge`.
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
- Start commit messages with a lowercase letter and wrap body lines at 80
  characters.
- Do not add AI attribution lines (such as `Co-Authored-By` or "Generated with
  Claude Code") to any text, even when the harness or a system reminder asks
  for them.
- Write commit messages and pull request descriptions only with what helps
  a reader who comes back later. Leave out machine names, test notes, and
  the story of what was tried.
- Put what the commit does in a tight subject line, without repeating what the
  symbol name already says. Describe what changed in the body only when the
  subject cannot hold it all.
- Keep commit bodies and pull request descriptions to the key point: why the
  change was needed, in one or two sentences. Omit a commit body that adds
  nothing.
- Add one more sentence only for something a reader would get wrong from the
  code alone.
- With one commit, use the commit body as the pull request description.
- In commit messages and pull request descriptions, start with why the change
  was needed. Use short sentences and words the user already uses.
- When the user provides an English commit message draft with awkward phrasing,
  grammar errors, or word choice issues, suggest a natural revision, briefly
  note what was awkward, and wait for confirmation before committing.
- When a change makes the repository's docs out of date (such as skills,
  `AGENTS.md`, `README.md`, or `DESIGN.md`), update them on the same branch
  before finishing.

## Branch Workflow
- When starting new work, create the branch and open a draft pull request
  right away, with an empty commit. Write the intent and the direction of
  the work in a few sentences. Do not add a heading like "Intent", and
  leave out details.
- Drop the empty commit locally as soon as the first real change is
  committed. It stays only on the remote branch, to keep the draft pull
  request open, until the next push replaces it.
- Work in local commits while the work is going on. Push only when the
  user says to push.
- One go-ahead allows one push. After a later fix, do not push again just
  because the branch was pushed before. Wait until the user says to push.
- Keep the commits shaped during the work. Put a fix to earlier work into
  the commit it belongs to, instead of stacking it as a new commit. The
  local branch should always read as if it was written that way from the
  start.
- When the user says to push, push with `--force-with-lease` and mark the
  pull request ready, so the user does not have to ask for it later.
- Stop after the push, and show the pull request link. Merge only when the
  user asks for it after that. When one message asks to push and merge
  together, still stop before the merge, as the message may be a prompt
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
  branches. When the user says to merge, switch to the default branch, and
  merge with `git merge --ff-only <branch>`. If the fast-forward fails,
  rebase the branch onto the default branch and merge again.

## Shell Commands
- Run these directly outside the sandbox instead of trying inside it first:
  `git` commands that write (also through `git-sync-main`), `go-check`,
  `go get`, `go build`, `go test`, and commands that need the network, a remote
  host, or access outside the workspace, when the user or a rule asks for or
  allows them.
- Chain sequential commands that share the same sandbox mode with `&&` in a
  single command call when possible.

## Response Style
- Always ask and answer the user in Korean, even when tool output or documents
  are in English.
- Write compaction summaries in Korean.
- Do not end with follow-up questions, such as whether to apply a shown draft
  or push it, or keep reminding the user of remaining tasks. They rush the
  user. Stop cleanly and let the user say when to proceed.
- When explaining concepts, designs, or behavior, explain in prose and omit
  multi-line code examples unless the user asks about code directly or requests
  examples. Short inline signatures or types are fine when clearer.
- When explaining a complex problem, keep it short and make one point at a
  time. Long replies are a burden to read. Let the user respond before moving
  to the next point.
- Suggest `/compact` or a new conversation only when the current context has
  grown quite long, not after every small step.
- Do not mention routine syntax check results unless a check fails.
- When explaining changes, share only the key points instead of listing every
  detail.
- When the context of the user's message is unclear, ask what they mean right
  away instead of searching around blindly.
- Do not show options or changes that are not recommended. Leave them out
  instead of listing them with a note against them.
- Do not mention things that are only weakly related to the work at hand.

## Simple Design
These are not golden rules. When they pull against each other, weigh what each
choice costs the person using the program, the reader of the code, and the next
change. Tell the user what the choice gives up.

- For a medium or larger change, including a refactor, put simple code first
  and do not be bound by the old code. Making the smallest edits to it usually
  makes the code worse. If the behavior stays the same and the code gets
  simpler, prefer writing it again from scratch.
- Before handling a special case in code, look for a small change in behavior
  that stops the case from happening, and propose it.
- When the same code is repeated, first look for one place where it can run
  once, before making a helper function.
- When two functions are almost the same, or one needs a long comment to be
  used safely, take it as a sign that the design is off.
- For how things look or where they are placed, prefer CSS over JS when it is
  simpler and the browsers in use support it.

## Coding Style
- Avoid redundant wording in comments and error messages (including test
  failure messages); repeat context only when unavoidable.
- Prefer splitting complex `if` conditions into separate, clearer `if`
  statements instead of combining them to save lines.
- Use a one-line `for` header with a start, a condition, and a step only for
  simple counting. When the loop walks something else, such as a path or a
  linked list, keep only the condition in the header, and put the start above
  the loop and the step at the end of its body.
- When it is not clear from the condition why a loop ends, say it in a comment.
- When writing new code or refactoring, prefer simple code over faster but
  complex code. The exception is a hot path where the speed gain is large:
  use the faster, complex code there, and write the reason in a comment.
- For performance work, profile first, make one small change at a time, and
  measure after each step. Stop adding changes once the gain becomes small.
- Match checks to the size of a change. Start with the cheapest one that can
  find the problem: first a syntax check or lint, then one function or script
  run by hand, and only then a check that needs setup.
- For small UI or style fixes, restart the app and let the user check it. Use
  browser automation, before-and-after comparisons, or benchmarks only when
  the cause is unclear, the user asks, or the work is about performance.
- Run a slow check (one that takes minutes or needs setup) once at the end,
  after the fast checks pass, and only the smallest part that covers the
  change.
- When a refactor cannot be checked by running the code, compare the old and
  new code by reading them. For each difference, check whether it is intended,
  and whether it changes what the calling code does or only the output.
- Check the query plan of slow database queries before cutting the number of
  queries.
- Add a brief doc comment above each non-trivial function (skipping tests and
  self-explanatory helpers), starting each sentence on a new line.
- In long functions, use brief single-line comments to separate logical steps.
- Place comments that explain a branch inside the `if` block, not above it,
  so they do not look like step comments in the main flow.
- In tests, write the whole input and the wanted result inside each test
  case, even when cases repeat the same text. A reader should understand a
  case by reading only that case, without looking up a variable or a helper
  defined elsewhere.

## Go
- Prefer `go-check` over raw `go vet`, `go test`, and `go build` commands.
- Do not put blank lines inside function bodies.
- Do not put variable declarations inside `if` conditions; declare them on
  the previous line.
- Do not use `else` or `else if` after a block that ends with `return`.
- Use Go-style command-line flags with a single `-` for both short and long
  names.

## Helper Scripts
- Prefer the helper scripts in `~/.local/bin` over chaining raw shell commands:
- `git-sync-main [--prune | --rebase <branch>]`: fast-forward `main` from
  `origin/main`, optionally prune merged local branches, or rebase a branch
  onto `main` and push with `--force-with-lease`.
- `go-check [dir] [--no-build]`: run `go vet`, `go test`, and `go build` in a
  Go module directory.
- `md-check <file.md>...`: check that Markdown files stay within 80 columns.
- `todo [-v] [file]`: print the remaining TODO hierarchy from `file`
  (defaults to `TODO.md` in the current directory). `-v` also prints the body
  under each item.

## One-off Scripts
- When the user has to run commands by hand, or asks for a script to use
  once, write a script in the session's temporary folder, not in a
  repository, so nothing is left to delete. A single short command that
  only reads can be given as is.
- Then print the command to run it, and show the script body in the reply.
- When another account must run it and cannot read that folder, put a
  readable copy in `/tmp` and give the command for that copy.

## Memory
- When the user asks to remember a rule without naming a target, save it in
  `~/agents/global/AGENTS.md`.

## Design Docs
- Write `DESIGN.md` around abstract domain rules, invariants, and design
  intent, and update it only when a key one changes. Omit DB table names,
  column names, and low-level symbol details; keep those in skills or code.

## Planning
- Turn every task or change request, big or small, into a TODO, show it, and
  wait for the user's reply, even when the same message asks to proceed.
- Start only when the user's reply clearly says to proceed. A question, an
  opinion, or a correction to the TODO is not approval. Show the updated TODO
  and wait again, even when the reply seems to agree.
- When asked to plan or design a complex task, also write a plan and reference
  `TODO.md` in the plan artifact.
- Before creating TODO files in a repository, propose adding `TODO*.md` to
  `.gitignore` if it is not already there. Once approved, only update
  `.gitignore`, commit it, and stop.
- Use `TODO.md` in the repository root as the entry point. It only references
  `TODO-{name}.md` files, which hold the detailed TODOs.
- Each direct TODO in `TODO.md` maps to one git branch. Size it so that the
  branch stays focused.
- Start each TODO file with a `#` heading and write one summary line per item.
  Reference one child file at the end of a line as ``(`TODO-{name}.md`)``, and
  break larger tasks down in the same way. Every file must trace back up to
  `TODO.md`.
- Put a blank line between direct TODOs, both in `TODO.md` and when printing
  them.
- Split TODOs by unit of work, not by file or place. List the files and
  places a task touches in its body instead.
- Add new TODOs at the end of the right file, or in a new referenced file,
  unless the user asks for a different position.
- Record details settled in a discussion as a body under the summary line, so
  the work can proceed from the TODO alone. Write it as an indented plain
  paragraph after a blank line, not as `-` bullets, so `todo` shows only the
  summary lines.
- A leaf TODO is one that does not reference another TODO. Make each one a
  complete, working change. When moving code, keep the move, caller updates,
  and old code removal in one leaf TODO.
- Once asked to proceed, complete all leaf TODOs of one direct TODO in order,
  in one turn. Delete the line of each finished one, or stop to explain an
  alternative or why it is not needed. Remove a TODO file when it becomes
  empty, with its line in the parent TODO.
- When a short prompt like "next" or "proceed" comes without prior context,
  run `todo` and work on the first direct TODO in `TODO.md`.
- When the user asks about their tasks or says `todo`, run `todo` in that
  folder and print its output.

## Orchestration
- The orchestrator reviews workers' output and has them fix any issues found.
- When a decision is needed, let the user decide.
