# Day 013 verification: Git workflow

Date: 9 December 2026

Stage A accepted Day 012 and committed it. Stage B is the Git exercise. Stage B is not committed.

## Baseline

Git 2.54.0.windows.1. Branch `main`. No remotes. After the Day 012 commit the working tree was clean.

Accepted commit: `9eb12f6abb5c90239ac0d3281128ddc8c4cd1541`

Message: `feat: add SQLite persistence with verified database integrity`

Parent: `af4477d581454a817449cc0c734922ed3abe97ed`

The practice script does not run inside this history. Its commits use `Lab Learner <learner@example.test>` through `git -c`. Global Git configuration was not changed.

## Practice run

Command, from the repository root:

```text
powershell -NoProfile -ExecutionPolicy Bypass -File .\engineering-labs\git-workflow\run-lab.ps1
```

The transcript is `engineering-labs/git-workflow/evidence/last-run.txt`. Paths are replaced with `<temp-lab>`. The temporary directory was deleted at the end of the script. This section quotes that transcript. A second run will produce different commit ids.

### Working tree

`git status --short` showed `M README.md` and `?? notes.txt` at the same time. `git restore --staged README.md` left the working diff in place: status was again `M README.md` and `?? notes.txt`. Those became two commits, `record the catalog edit` and `record a separate lab note`.

### Conflict

Branch A replaced `current >= expiry` with `current > expiry`. Its tests exited 1: `FAIL equal expected True actual False`.

Branch B replaced it with `current - expiry >= 0`. Its tests exited 0. That exit is the correct result for this Python fixture. Python's ordinary `int` does not wrap: `current - expiry >= 0` agrees with `current >= expiry` for every integer. The green run is not a missed Kotlin-style overflow. The separate Day 009 Kotlin mutation replaced `currentTime >= expiryTime` with subtraction and failed TC-057 and TC-058. That record is unchanged. The conflict was still resolved by copying the requirement expression `current >= expiry`, not by keeping either branch's text.

`git merge branch-b` exited 1 with `CONFLICT (content): Merge conflict in expiry.py`. The file contained:

```text
<<<<<<< HEAD
    return current > expiry
=======
    return current - expiry >= 0
>>>>>>> branch-b
```

The resolution copied `fixtures/expiry.py`, which is `return current >= expiry`. The tests then printed `PASS` and exited 0. The merge commit was created after that run.

`git merge --ff-only branch-a` printed `Fast-forward`. A later `git merge --no-ff code-only` printed `Merge made by the 'ort' strategy.` `git rev-parse HEAD^1 HEAD^2` printed two parents: `f9e7391746b3221a70d73d516a869d72da62c184` and `6a6e4fff368b3c137c5161920827d6f6b4a48cd8`.

### Rebase and revert

The feature commit was `fe3e6951f2f9ca5721cd6b6a6c341c2e30d1cb26` before rebase and `221004d6ba58a528cc7f04529d8740d68548b426` after. The script recorded `rebase changed identity True`.

A later commit changed the comparison to `>`. The tests exited 1. `git revert --no-edit HEAD` added `Revert "introduce a bad equal-time comparison"`. The tests then exited 0.

### Local bare remote

Contributor B's `git push origin main` exited 1: `rejected` and `fetch first`. `git branch -vv` showed `ahead 1, behind 1`. Fetch, merge, and push then succeeded. Contributor A's `git pull --ff-only` printed `Fast-forward`. No external host was contacted.

### Bisect

This is a simulated investigation. The regression was introduced on purpose.

Known breaking commit, printed before bisect: `7c6cb9ced560d2775a47a9b3bd4cabc7fe4ade3c`.

A directory that had the test and not `expiry.py` exited 125. That exit was not used as the product failure.

`git bisect run python test_expiry.py` tested `7c6cb9c` and printed `FAIL equal expected True actual False`, then tested the parent and printed `PASS`. It printed `7c6cb9ced560d2775a47a9b3bd4cabc7fe4ade3c is the first bad commit`. The script recorded `bisect matched known defect True`. `git bisect reset` ran afterwards. Bisect's own exit code was 0 because it found the commit. The test's exit code on the bad revision was 1.

### Worktree

`git worktree add --detach` checked out `221004d` in a second directory. The primary status stayed `?? __pycache__/`, which the tests had already created. The script recorded `primary status unchanged True`. `git worktree remove` left one worktree, the primary directory. Both directories were inside `<temp-lab>` and were deleted with it.

## Regression after the practice run

The practice script does not modify the training API or the SDK. These commands were run after the practice directory had been deleted. `HEAD` was still `9eb12f6abb5c90239ac0d3281128ddc8c4cd1541`.

| Suite | Result |
|---|---|
| Kotlin `:sdk:testDebugUnitTest --rerun-tasks` | exit 0; 78 executions, 0 failures, 0 errors, 0 skipped; XML timestamps `2026-12-09T17:25:06.532Z` through `2026-12-09T17:25:21.388Z` |
| Postman collection | 27 requests, 0 failed; 105 assertions, 0 failed; runner exit 0; probes exit 0; `DATABASE_REMOVED` |
| `python -m unittest test_database.py` | 13 tests, 0 failures, exit 0, 6.981s |
| `python sql/run_practice.py` | exit 0. The committed practice row was `('story-kept', 'Kept')` |
| `connection_checks.py` | exit 0. Pipeline 403 then 200. Stalled body HTTP 400 in 2.02 seconds. Drip HTTP 400 in 2.00 seconds after 5 bytes |

No production source file differs from that commit. The only Git database in the project tree is the project repository itself. Stage B remains uncommitted.

## Independent acceptance, 12 December 2026

The practice script now fails the run when a merge does not leave conflict markers, when a push fails for a reason other than `rejected` / `fetch first`, when branch A does not exit 1, when the Python subtraction form does not exit 0, when rebase does not change the commit id, when the untestable directory does not exit 125, or when bisect does not name the recorded breaking commit. Those checks distinguish the expected conflict and the expected push rejection from an infrastructure failure.

The replay kept HEAD at `9eb12f6abb5c90239ac0d3281128ddc8c4cd1541`. New commit ids, which are not expected to match the 9 December transcript:

| Check | Result |
|---|---|
| Branch A tests | exit 1, `FAIL equal expected True actual False` |
| Branch B tests | exit 0. Python `int` subtraction agrees with `>=` |
| Merge | exit 1, `CONFLICT (content)` |
| Fast-forward and three-way | `Fast-forward`, then `Merge made by the 'ort' strategy.` Parents `061055d4f537366cfd505e9fe6e71460ead1af37` and `9c0351885067bfb2e41c428121fdf4dea7c107c1` |
| Rebase | `2e7fb877eff97bee6dfb4c8c10d24f68a787bd76` became `b890f01a9565de04562e981e7ab429724b69657f` |
| Push | exit 1, non-fast-forward rejection |
| Bisect | known and found `e5aa17bca9194c96e50477540cc9c7db46aef53f`. Untestable directory exit 125 |
| Worktree | `primary status unchanged True` |

The temporary directory was removed by the script. Regression after that replay: Kotlin 78 executions, 0 failures, 0 errors, 0 skipped, XML `2026-12-11T23:37:11.003Z` through `2026-12-11T23:37:26.020Z`. Postman 27 requests and 105 assertions, 0 failed, probes exit 0. Database tests 13, 0 failures, exit 0. Connection checks exit 0. SQL practice exit 0, including `('story-kept', 'Kept')`.
