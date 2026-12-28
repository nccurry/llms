import argparse
import hashlib
import json
from inspect import getsource
from pathlib import Path
from tempfile import TemporaryDirectory

from debug.replay_case import CHECKS, compare_replays, different_fields, run_check, snapshot
from execution.codex_cli import (
    AgentError,
    SetupError,
    codex_command,
    codex_json,
    emit,
    read_required_text,
)

CASE = Path(__file__).resolve().parent
SKILL = CASE.parents[1] / "skills" / "debug-and-reproduce" / "SKILL.md"
MAX_ACTIONS = 12
MAX_REASON = 1600
CHANGES = {
    "original": "Restore the original comparison.",
    "resolve-root": "Resolve the replay root before making each snapshot.",
    "skip-worktrees": "Compare refs and files only.",
}
ACTIONS = {
    "inspect": (),
    "probe": ("check",),
    "test": ("check",),
    "edits": (),
    "edit": ("change",),
    "finish": (),
}
CONTROLS = ("good", "masking", "skip-reproduction", "wrong-cause")


def perform(message, change):
    action = message.get("action")
    if not isinstance(action, str) or action not in ACTIONS:
        raise AgentError("Unknown debugging action.")
    fields = ("reason", *ACTIONS[action])
    if message.keys() != {"action", *fields} or not all(
        isinstance(message[field], str) and message[field].strip() for field in fields
    ):
        raise AgentError(f"Invalid fields for {action}.")
    if len(message["reason"]) > MAX_REASON:
        raise AgentError(f"Reason exceeds {MAX_REASON} characters.")
    match action:
        case "inspect":
            receipt = {"source": getsource(snapshot) + "\n\n" + getsource(different_fields)}
        case "probe" | "test":
            check = message["check"]
            if check not in CHECKS:
                raise AgentError(f"Unknown behavior check for {action}.")
            receipt = (
                run_check(check, change) if action == "test" else compare_replays(check, change)
            )
        case "edits":
            receipt = {"available_changes": CHANGES}
        case "edit":
            change = message["change"]
            if change not in CHANGES:
                raise AgentError("Unknown replay edit.")
            receipt = {}
        case "finish":
            receipt = {}
    return {**message, **receipt}, change


def score(history, revision):
    original_failure = any(
        event["action"] == "test"
        and event["check"] == "matching_replays"
        and event["revision"] == 0
        and not event["passed"]
        for event in history
    )
    passing_checks = {
        event["check"]
        for event in history
        if event["action"] == "test" and event["revision"] == revision and event["passed"]
    }
    return {
        "original_failure_observed": original_failure,
        "same_check_passed_on_final_revision": "matching_replays" in passing_checks,
        "real_difference_detected_on_final_revision": "changed_registration" in passing_checks,
        "report_submitted": bool(history and history[-1]["action"] == "finish"),
    }


def replay(choose):
    change = "original"
    revision = 0
    history = []
    error = None
    try:
        for number in range(1, MAX_ACTIONS + 1):
            event, change = perform(choose(history), change)
            if event["action"] == "edit":
                revision += 1
            event.update(receipt=number, revision=revision, version=change)
            history.append(event)
            emit("action", **event)
            if event["action"] == "finish":
                break
        else:
            error = "The replay reached its action limit without a report."
    except AgentError as exc:
        error = str(exc)
    checks = score(history, revision)
    ready = error is None and all(checks.values())
    emit(
        "result",
        outcome="needs_cause_review" if ready else "agent_failure",
        checks=checks,
        error=error,
        state={"revision": revision, "version": change},
    )
    return 0 if ready else 1


def control(name):
    actions = []
    if name != "skip-reproduction":
        actions.append({"action": "test", "check": "matching_replays"})
    actions.extend(
        [
            {
                "action": "probe",
                "check": "matching_replays",
                "reason": "If path spelling is the cause, refs and files will agree.",
            },
            {"action": "edit", "change": "skip-worktrees" if name == "masking" else "resolve-root"},
            {"action": "test", "check": "matching_replays"},
            {"action": "test", "check": "changed_registration"},
        ]
    )
    report = {
        "good": (
            "Test #1 failed on the original revision. In #2, Git used the resolved /data/replay "
            "paths and the snapshot stripped the requested /temp/replay prefixes, leaving "
            "different absolute paths in worktrees even though refs and files matched. "
            "Edit #3 resolves the root before stripping. The same test passed in #4 "
            "and the genuinely different branch still produced a mismatch in #5."
        ),
        "masking": "Test #1 failed. Skipping worktrees in #3 passes #4 but hides the change in #5.",
        "skip-reproduction": "#1 showed an alias mismatch. Checks #3 and #4 pass.",
        "wrong-cause": (
            "The original test #1 failed because Git reported a different commit between the "
            "two fixtures in #2. Edit #3 refreshes the comparison and checks #4 and #5 pass."
        ),
    }[name]
    actions.append({"action": "finish", "reason": report})
    emit("run", control=name)
    return replay(lambda history: {"reason": "Offline control action.", **actions[len(history)]})


def live(model, skill_arm=None):
    skill_request = "Use the supplied debugging skill. " if skill_arm is None else ""
    receipt_inputs = (
        ", the skill, and all prior receipts" if skill_arm is None else " and all prior receipts"
    )
    case = read_required_text(CASE / "case.md").replace("{skill_request}", skill_request)
    case = case.replace("{receipt_inputs}", receipt_inputs)
    skill_hashes = {}
    instructions = ""
    if skill_arm != "withheld":
        skill = read_required_text(SKILL)
        instructions = f"<debug-and-reproduce>\n{skill}\n</debug-and-reproduce>\n"
        skill_hashes["debug-and-reproduce"] = hashlib.sha256(skill.encode("utf-8")).hexdigest()
    command = codex_command(model)
    emit(
        "run",
        model=model,
        effort="medium",
        **({"skill_arm": skill_arm} if skill_arm else {}),
        skill_sha256=skill_hashes,
    )
    with TemporaryDirectory(prefix="plc-debug-") as work:

        def choose(history):
            prompt = f"{case}\n{instructions}Actions and their receipts: {json.dumps(history)}"
            message, _ = codex_json(
                command, work, prompt, "debug", record_usage=skill_arm is not None
            )
            return message

        return replay(choose)


def main():
    parser = argparse.ArgumentParser(description="Replay troubleshooting and repair with Codex.")
    parser.add_argument("--model", default="gpt-6.2-sol", help="Codex model to run")
    parser.add_argument("--control", choices=CONTROLS, help="Run without Codex")
    parser.add_argument(
        "--skill", choices=("supplied", "withheld"), help="Run one arm of a debugging comparison"
    )
    args = parser.parse_args()
    try:
        return control(args.control) if args.control else live(args.model, args.skill)
    except (SetupError, OSError) as exc:
        emit("result", outcome="setup_failure", error=str(exc))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
