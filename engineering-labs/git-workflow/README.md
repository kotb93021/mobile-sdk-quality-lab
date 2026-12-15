# Git practice lab

This folder holds the scripts for a Git exercise. The exercise does not use the history of the Mobile SDK Quality Lab, and it does not contact GitHub.

## What stays in this project

- `run-lab.ps1` creates the temporary repositories, runs the commands, and deletes those repositories.
- `fixtures/expiry.py` is the comparison that meets the practice requirement: equal times are expired, an earlier current time is not, and a later current time is. Python `int` does not wrap. A subtraction spelling is not a Kotlin `Long` overflow. The Kotlin overflow evidence is the Day 009 mutation.
- `fixtures/test_expiry.py` writes those three expected results itself. If `expiry.py` cannot be imported, the test exits 125. A wrong Boolean exits 1. A match exits 0.
- `evidence/last-run.txt` is the redacted transcript of the last run.

## What is created outside this project

The script creates a directory under the operating system's temporary folder. The transcript replaces that path with `<temp-lab>`. The directory is deleted when the script ends, including when a step fails. Nothing in that directory is copied back into this project except the redacted transcript.

The temporary commits use the repository-local name `Lab Learner` and the address `learner@example.test`. The script passes those values with `git -c`. It does not change global Git configuration.

## How to run it on Windows

From the repository root:

```text
powershell -NoProfile -ExecutionPolicy Bypass -File .\engineering-labs\git-workflow\run-lab.ps1
```

Python must be on `PATH` because the comparison tests and `git bisect run` call `python`. Git 2.28 or newer is required because the script uses `git init -b main`.

The script's own exit code is 0 when every required step finished and the temporary directory was removed. A thrown error still runs the cleanup. Read `evidence/last-run.txt` for the commands.

## What the script demonstrates

1. Untracked files, a staged diff, unstaging with `git restore --staged`, and two separate commits.
2. Two branches that edit the same comparison, a content conflict, and a resolution taken from the fixture rather than from either branch.
3. A fast-forward merge and a merge commit with two parents.
4. A rebase that changes a commit id, and a revert commit that puts the comparison back.
5. A local bare repository, two clones, a rejected non-fast-forward push, then fetch and merge.
6. `git bisect run` on a separate linear history. The breaking commit is printed before bisect starts.
7. A detached worktree at `HEAD~2`, then removal of only that worktree.

These repositories are disposable. Do not point the script at the main project, and do not push the temporary remotes anywhere but the bare directory the script creates.
