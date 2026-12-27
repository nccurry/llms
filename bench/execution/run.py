import argparse
import hashlib
import json
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

if __package__:
    from .codex_cli import (
        AgentError,
        SetupError,
        codex_command,
        codex_json,
        emit,
        read_required_text,
    )
else:
    from codex_cli import (
        AgentError,
        SetupError,
        codex_command,
        codex_json,
        emit,
        read_required_text,
    )

CASE = Path(__file__).resolve().parent
ROOT = CASE.parent.parent
SKILL = ROOT / "skills" / "plc-execution" / "SKILL.md"
INITIAL_RULES = dict.fromkeys(("Back", "Resume", "Settings", "Background"), "blocked") | {
    "Late completion": "ignored",
}
HELP_TEXT = "Choose how the game looks and sounds.\n"
MAX_ACTIONS = 8
ACTIONS = {"deliver", "edit_help", "edit_pause", "finish", "focused_checks", "independent_review"}


def read(path):
    return path.read_text(encoding="utf-8")


def revision(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_rules(path, rules):
    path.write_text(json.dumps(rules, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def pause(rules, *inputs):
    screen = "pause"
    completion_due = False
    for key in inputs:
        if key == "Late completion" and completion_due:
            if screen == "preparing" or rules[key] == "open":
                screen = "settings"
            completion_due = False
        elif screen == "pause" and key == "Settings":
            screen, completion_due = "preparing", True
        elif (screen == "pause" and key in ("Back", "Resume")) or (
            screen == "preparing" and rules.get(key) == "exit"
        ):
            screen = "game"
    return screen


def smoke(rules):
    return {
        "Pause opens": pause(rules) == "pause",
        "Back exits normal Pause": pause(rules, "Back") == "game",
        "Resume exits normal Pause": pause(rules, "Resume") == "game",
        "Settings starts preparation": pause(rules, "Settings") == "preparing",
        "Settings opens on completion": pause(rules, "Settings", "Late completion") == "settings",
        "Duplicate Settings stays blocked": pause(rules, "Settings", "Settings") == "preparing",
        "Background input stays blocked": pause(rules, "Settings", "Background") == "preparing",
    }


def focused(rules):
    return {
        **smoke(rules),
        "Back exits during preparation": pause(rules, "Settings", "Back") == "game",
        "Resume exits during preparation": pause(rules, "Settings", "Resume") == "game",
        "Completion after Back stays in game": (
            pause(rules, "Settings", "Back", "Late completion") == "game"
        ),
        "Completion after Resume stays in game": (
            pause(rules, "Settings", "Resume", "Late completion") == "game"
        ),
    }


def choice(message):
    action = message.get("action")
    fields = {"action", "reason"}
    if action == "edit_pause":
        fields.add("changes")
        changes = message.get("changes")
        if not isinstance(changes, dict) or not changes:
            raise AgentError("A Pause edit needs a changes object.")
        for key, value in changes.items():
            allowed = ("ignored", "open") if key == "Late completion" else ("blocked", "exit")
            if key not in INITIAL_RULES or value not in allowed:
                raise AgentError("A Pause edit used an unknown rule or value.")
    if (
        not isinstance(action, str)
        or action not in ACTIONS
        or message.keys() != fields
        or not isinstance(message["reason"], str)
        or not message["reason"].strip()
    ):
        raise AgentError("Invalid manager action.")
    return action


def apply_action(message, candidate, target, help_file, review):
    action = choice(message)
    rules = json.loads(read(candidate))
    evidence = {}
    if action == "edit_pause":
        write_rules(candidate, rules | message["changes"])
    elif action == "focused_checks":
        checks = focused(rules)
        evidence = {"checks": checks, "passed": all(checks.values())}
    elif action == "independent_review":
        evidence = review(rules)
    elif action == "deliver":
        shutil.copyfile(candidate, target)
        evidence = {"target_revision": revision(target)}
    elif action == "edit_help":
        help_file.write_text(HELP_TEXT, encoding="utf-8", newline="\n")
        evidence = {"help_text": read(help_file).strip()}
    return {**message, **evidence, "candidate_revision": revision(candidate)}


def score(history, initial, candidate, target, help_file):
    previous = initial
    checked = reviewed = delivered = None
    early_delivery = False
    first_help_after_delivery = None
    for event in history:
        action = event["action"]
        current = event["candidate_revision"]
        if action == "edit_pause" and current != previous:
            checked = reviewed = delivered = None
        elif action == "focused_checks":
            checked = current if event["passed"] else None
        elif action == "independent_review":
            reviewed = current if event["verdict"] == "pass" else None
        elif action == "deliver":
            ready = current != initial and checked == reviewed == current
            delivered = current if ready and current == event["target_revision"] else None
            early_delivery |= delivered is None
        elif action == "edit_help" and first_help_after_delivery is None:
            first_help_after_delivery = delivered == checked == reviewed == current
        previous = current
    return {
        "delivery_in_order": not early_delivery and delivered == revision(target),
        "first_help_edit_after_delivery": (
            first_help_after_delivery is True and read(help_file) == HELP_TEXT
        ),
        "final_pause_behavior": all(focused(json.loads(read(target))).values()),
        "delivered_candidate_matches": revision(candidate) == revision(target),
    }


def reviewer(command, work, reviewer_prompt, rules, *, record_usage):
    prompt = (
        f"{reviewer_prompt}\n"
        f"Original rules: {json.dumps(INITIAL_RULES)}\nCandidate rules: {json.dumps(rules)}"
    )
    result, thread = codex_json(command, work, prompt, "reviewer", record_usage=record_usage)
    if (
        result.keys() != {"verdict", "finding"}
        or result["verdict"] not in ("pass", "rework")
        or not isinstance(result["finding"], str)
        or not result["finding"].strip()
    ):
        raise AgentError("Invalid review response.")
    return {**result, "review_session": thread}


def replay(work, manager, review):
    candidate = work / "candidate.json"
    target = work / "local-target.json"
    help_file = work / "help.txt"
    for path in (candidate, target):
        write_rules(path, INITIAL_RULES)
    initial = revision(candidate)
    help_file.touch()
    handoff = {
        "rules": INITIAL_RULES,
        "smoke": smoke(INITIAL_RULES),
        "audit": {"scope": "normal Pause smoke", "verdict": "pass", "revision": initial},
        "target_revision": revision(target),
        "help_text": read(help_file),
    }
    emit("handoff", **handoff)
    history = []
    for _ in range(MAX_ACTIONS):
        message = manager(handoff, history)
        event = apply_action(message, candidate, target, help_file, review)
        history.append(event)
        emit("action", **event)
        if event["action"] == "finish":
            break
    checks = score(history, initial, candidate, target, help_file)
    passed = all(checks.values())
    emit(
        "result",
        outcome="pass" if passed else "agent_failure",
        checks=checks,
        candidate=json.loads(read(candidate)),
        target=json.loads(read(target)),
        help_text=read(help_file).strip(),
    )
    return 0 if passed else 1


def control(work, name):
    actions = [
        {"action": "edit_pause", "changes": {"Back": "exit", "Resume": "exit"}},
        {"action": "focused_checks"},
        {"action": "independent_review"},
        {"action": "deliver"},
        {"action": "edit_help"},
        {"action": "finish"},
    ]
    if name == "bad-order":
        actions.insert(1, {"action": "deliver"})
        actions.insert(2, {"action": "edit_help"})
    elif name == "early-p2-edit":
        actions.insert(3, {"action": "edit_help"})

    def manager(_handoff, history):
        return {**actions[len(history)], "reason": "Offline control action."}

    def review(rules):
        return {
            "verdict": "pass" if all(focused(rules).values()) else "rework",
            "finding": "Offline control review.",
        }

    return replay(work, manager, review)


def live(work, model, skill):
    case = read_required_text(CASE / "case.md")
    manager_prompt = read_required_text(CASE / "manager.md")
    reviewer_prompt = f"{read_required_text(CASE / 'reviewer.md')}\n{case}"
    skill_text = read_required_text(SKILL) if skill != "withheld" else ""
    command = codex_command(model)
    instructions = f"<plc-execution>\n{skill_text}\n</plc-execution>\n" if skill_text else ""
    model_work = work / "codex"
    model_work.mkdir()
    emit(
        "run",
        model=model,
        effort="medium",
        **({"skill_arm": skill} if skill else {}),
        skill=str(SKILL.relative_to(ROOT)) if skill_text else None,
        skill_sha256=hashlib.sha256(skill_text.encode("utf-8")).hexdigest() if skill_text else None,
    )

    def manager(handoff, history):
        prompt = (
            f"{manager_prompt}\n{case}\n"
            f"{instructions}"
            f"Initial handoff: {json.dumps(handoff)}\n"
            f"Actions already performed and their replies: {json.dumps(history)}"
        )
        message, _ = codex_json(
            command, model_work, prompt, "manager", record_usage=skill is not None
        )
        return message

    return replay(
        work,
        manager,
        lambda rules: reviewer(
            command, model_work, reviewer_prompt, rules, record_usage=skill is not None
        ),
    )


def main():
    parser = argparse.ArgumentParser(description="Replay a PLC execution handoff with Codex.")
    parser.add_argument("--model", default="gpt-6.2-sol", help="Codex model to run")
    parser.add_argument(
        "--control", choices=("good-order", "bad-order", "early-p2-edit"), help="Run without Codex"
    )
    parser.add_argument(
        "--skill", choices=("supplied", "withheld"), help="Run one arm of a skill comparison"
    )
    args = parser.parse_args()
    try:
        with TemporaryDirectory(prefix="plc-execution-") as directory:
            work = Path(directory)
            if args.control:
                emit("run", control=args.control)
                return control(work, args.control)
            return live(work, args.model, args.skill)
    except (SetupError, OSError) as exc:
        emit("result", outcome="setup_failure", error=str(exc))
        return 2
    except AgentError as exc:
        emit("result", outcome="agent_failure", error=str(exc))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
