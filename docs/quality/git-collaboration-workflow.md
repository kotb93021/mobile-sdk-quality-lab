# Git collaboration workflow

Date: 9 December 2026

This note describes how this lab uses Git locally. It does not describe a GitHub pull request that was opened. No pull request was opened, and no branch protection rule was exercised.

## Local history

Work is committed on `main` only when that day's acceptance says to commit. The commit message names the behavior that was verified. A later exercise stays uncommitted so it can be reviewed against the accepted commit.

`git restore --staged` removes a file from the index and leaves the working copy in place. `git reset --hard` and `git clean` are not used on this project. A disposable practice directory may be deleted because the practice script created it for that purpose.

## Branches

A branch is a name for a commit. Two branches that edit the same lines can conflict. The conflict markers show both sides. The resolution has to come from the requirement. Picking "ours" or "theirs" because the merge command printed a conflict is not a review.

A fast-forward moves the branch pointer forward. It does not create a merge commit. A three-way merge creates a commit with two parents when both sides have commits the other does not have. A merge that applies cleanly does not prove the result meets the requirement. In the practice conflict, one side was `current > expiry` and the other was `current - expiry >= 0`. The resolution kept `current >= expiry` from the requirement. Python `int` does not wrap, so the subtraction form is not a Kotlin `Long` overflow. That overflow was observed only in the Day 009 Kotlin mutation.

## Rebase, revert, and identity

Rebase copies commits onto a new base. The new commits have new ids even when the patch looks the same. The old ids are not updated on any other clone. Rebase is not used on the accepted history of this project.

Revert adds a commit that undoes an earlier commit. The bad commit remains in the history. That is the operation this project would use to undo a pushed mistake. Resetting the branch to hide the commit is not.

## A local stand-in for a remote

The practice script creates a bare repository on disk and two clones. `git push` to that path transfers objects to a directory. It does not open a network connection and it is not GitHub. A rejected push with the message `fetch first` means the remote has commits the local branch does not have. Fetch, then merge, then push. That sequence was executed in the practice directory.

`origin/main` is a remote-tracking name in the clone. It is updated by fetch. It is not the other person's working copy.

## Bisect

`git bisect run` checks out revisions and runs a command. Exit 0 means the behavior under test is acceptable. Exit 1 means the targeted regression is present. Exit 125 means this revision cannot be tested, so bisect should skip it. An environment failure must not be reported as exit 1, or bisect will treat a broken setup as the product defect.

The practice bisect is a simulated investigation. The bad comparison was committed on purpose. It is not a production incident.

## Worktrees

`git worktree add` checks out another commit in a second directory. The primary directory stays on its branch. The practice script removes only the worktree it added.

## What this project does not do in this phase

It does not push to an external host. It does not rewrite `main`. It does not change global Git configuration. It does not treat the practice transcript as a change to the Android SDK or the training API.
