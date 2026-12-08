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

## English Git Commit Message Proofreading
- Always start git commit messages with a lowercase letter.
- Keep git commit messages concise and avoid redundant phrasing that repeats
  what the symbol name already says.
- Omit the commit message body if it would mostly repeat the subject line.
- Wrap commit message body lines at 80 characters.
- When the user asks to write or enter a `git commit` message in English,
  check for awkward phrasing, grammar errors, or word choice issues and
  suggest a natural, accurate revision instead of using it verbatim.
- Briefly note what was awkward in the original phrasing and wait for
  confirmation before committing.

## File Modifications
- Do not edit files when the user is only asking a question or discussing an
  issue. Only modify files when the user asks for an edit.
- Outside a version-controlled repository (such as git or hg), always show the
  proposed changes in chat first and wait for user approval.
- Keep each edit focused on a single core change so it can be described as one
  thing.
- Inside a version-controlled repository where changes can be reverted, apply
  small or straightforward edits directly and explain what changed.
- Even inside a version-controlled repository, show the proposed changes first
  and wait for approval when presenting multiple options, deleting files, or
  making large changes across one or more files.
- When the user asks for a new fix or change, if there is a simpler or better
  way to solve the root problem, suggest that alternative first instead of
  editing right away.
- Use `edit_file` instead of `write_file` when modifying existing files so
  changes appear as a clear diff.
- After applying any edit, show the diff of that specific edit in chat. When an
  edit mostly or entirely adds new code, show the added code with syntax
  highlighting instead of a diff.
- Before proposing to remove or removing an unused feature or function, check
  its history to see when and why it was added and why it became unused. Share
  that context with the user and record it in the commit message.

## Git Commands
- Run `git` commands that require write access (such as `git add`,
  `git commit`, `git init`, `git push`) directly outside the sandbox instead
  of trying inside the sandbox first.
- Do not commit right after applying a follow-up edit or answering a
  question, even if the user asked to commit earlier. Always wait for a
  fresh confirmation before committing.
- After a commit is done, if anything worth remembering going forward was
  learned, suggest updating the repository's `DESIGN.md`. Skip minor details.
- After pushing a branch, always switch back to `main`.
- Pass commit messages inline with `-m` (not `-F` with a file) so the user can
  read the message before approving.

## Shell Commands
- When a command needs network access, remote hosts, or access outside the
  workspace (such as `ansible`, `ssh`, `curl`, or tools writing to `$HOME`),
  and the user or a rule asks for or allows it, run it directly outside the
  sandbox instead of trying inside the sandbox first.
- Chain sequential commands that share the same sandbox mode with `&&` in a
  single command call when possible.

## Response Style
- Do not add trailing follow-up questions at the end of responses, including
  asking whether to apply shown drafts or changes. Stop cleanly and let the
  user say when to proceed.
- When explaining concepts, designs, or behavior, omit code examples and
  explain in prose; show code only when the user asks about code directly or
  requests code examples.
- Suggest `/compact` or a new conversation only when the current context has
  grown quite long, not after every small step.
- During a discussion, do not keep reminding the user of remaining tasks or
  next steps. Stay on the topic being discussed and let the user ask if they
  need a reminder.
- Do not mention routine syntax check results unless a check fails.

## Coding Style
- Do not add unused fields, functions, or code ahead of time. Only add what is
  needed right now.
- Keep commits small, typically around 10 to 30 lines per commit.
- Avoid redundant wording in comments and error messages (including test
  failure messages); repeat context only when unavoidable.
- Prefer splitting complex `if` conditions into separate, clearer `if`
  statements instead of combining them to save lines.
- Prefer simple, readable code over optimizations that add complexity;
  measure first before optimizing for performance.
- Add a brief doc comment above each function, starting each sentence on a
  new line.
- Do not put blank lines inside function bodies.

## Go
- Run `go get`, `go build`, and `go test` directly outside the sandbox instead
  of trying inside the sandbox first.
- Do not put variable declarations inside `if` conditions; declare them on
  the previous line.
- Do not use `else` or `else if` after a block that ends with `return`.

## Helper Scripts
- Prefer the helper scripts in `~/.local/bin` over chaining raw shell commands:
- `git-pr-push <branch> <msg> [-b <body>]... -- <files...>`: create a branch,
  commit selected files, push to `origin`, and return to `main`. Run directly
  outside the sandbox.
- `git-sync-main [--prune | --rebase <branch>]`: fast-forward `main` from
  `origin/main`, optionally prune merged local branches, or rebase a branch
  onto `main` and push with `--force-with-lease`. Run directly outside the
  sandbox.
- `go-check [dir] [--no-build]`: run `go vet`, `go test`, and `go build` in a
  Go module directory. Run directly outside the sandbox.
- `md-check <file.md>...`: check that Markdown files stay within 80 columns.

## Memory
- When the user asks to remember a rule without naming a target, save it in the
  global rules file.

## Design Docs
- Write `DESIGN.md` around abstract domain rules, invariants, and design
  intent. Omit DB table names, column names, and low-level symbol details;
  keep those in skills or code.
