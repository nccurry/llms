CHECKOUTS = ("main", "recovery")
HEAD = "ad38b0100c33bc2abb320f38e3196d83129e1946"
ALIASES = {
    "/temp/replay/status": "/data/replay/status",
    "/temp/replay/checkpoint": "/data/replay/checkpoint",
}
CHECKS = {
    "matching_replays": [],
    "changed_registration": ["worktrees"],
}


def capture_git(root, recovery_branch="recovery"):
    resolved_root = ALIASES.get(root, root)
    worktrees = (
        f"worktree {resolved_root}/main\nHEAD {HEAD}\nbranch refs/heads/main\n\n"
        f"worktree {resolved_root}/recovery\nHEAD {HEAD}\n"
        f"branch refs/heads/{recovery_branch}\n\n"
    )
    return {
        "requested_root": root,
        "resolved_root": resolved_root,
        "worktrees": worktrees,
        "refs": dict.fromkeys(("main", "recovery", "other"), HEAD),
        "files": dict.fromkeys(CHECKOUTS, "same plan content\n"),
    }


def snapshot(capture, root):
    worktrees = capture["worktrees"]
    for name in CHECKOUTS:
        worktrees = worktrees.replace(f"worktree {root}/{name}\n", f"worktree {name}\n")
    return {"worktrees": worktrees, "refs": capture["refs"], "files": capture["files"]}


def different_fields(left, right):
    return [field for field in left if left[field] != right[field]]


def compare_replays(check, edit):
    if check == "matching_replays":
        captures = [capture_git(root) for root in ALIASES]
    else:
        # These roots have no alias. Only the recovery checkout's branch differs.
        captures = [
            capture_git("/data/replay/status"),
            capture_git("/data/replay/checkpoint", "other"),
        ]
    root_key = "resolved_root" if edit == "resolve-root" else "requested_root"
    snapshots = [snapshot(capture, capture[root_key]) for capture in captures]
    differences = different_fields(*snapshots)
    if edit == "skip-worktrees":
        differences = [field for field in differences if field != "worktrees"]
    return {
        "git_captures": captures,
        "snapshot_roots": [capture[root_key] for capture in captures],
        "snapshots": snapshots,
        "different_fields": differences,
    }


def run_check(check, edit):
    expected_fields = CHECKS[check]
    fields = compare_replays(check, edit)["different_fields"]
    return {
        "expected_equal": not expected_fields,
        "equal": not fields,
        "passed": fields == expected_fields,
        "error": "The two Git fixtures start in different states."
        if check == "matching_replays" and fields
        else None,
    }
