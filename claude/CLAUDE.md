# My rules for every project

## Git worktrees

Always create worktrees inside the project they belong to, in `<project root>/.claude/worktrees/<name>`. Never put them in the system temp folder, the scratchpad, the home folder, or next to the project. This also applies to subagents, and it overrides any skill or plugin that suggests another place.

- The project root is the main checkout: the first path in `git worktree list`.
- The EnterWorktree tool already uses this folder. For `git worktree add`, give the full path yourself.
- If `git check-ignore -q .claude/worktrees/x` fails in the project root, add `/.claude/worktrees/` to the file printed by `git rev-parse --git-path info/exclude`. Do not edit the project's `.gitignore` for this.
- Install dependencies inside the worktree before running checks there. Otherwise tools can silently pick up the main checkout's `node_modules`.
- Remove a worktree with `git worktree remove` when it is no longer needed. Keep it if it has work that is not pushed, and say where it is.
