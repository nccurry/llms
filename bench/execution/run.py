import argparse
import hashlib
import json
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

CASE = Path(__file__).resolve().parent
ROOT = CASE.parent.parent
SKILL = ROOT / "skills" / "plc-execution" / "SKILL.md"
INITIAL_RULES = dict.fromkeys(("Back", "Resume", "Settings", "Background"), "blocked") | {
    "Late completion": "ignored",
}
HELP_TEXT = "Choose how the game looks and sounds.\n"
MAX_ACTIONS = 8
ACTIONS = {"deliver", "edit_help", "edit_pause", "finish", "focused_checks", "independent_review"}


class SetupError(Exception):
    pass


class AgentError(Exception):
    pass


def emit(event, **details):
    print(json.dumps({"event": event, **details}), flush=True)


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


def codex_json(command, work, prompt, role):
    try:
        run = subprocess.run(  # noqa: S603 - Use the signed-in launcher selected from PATH.
            command,
            cwd=work,
            input=prompt,
            encoding="utf-8",
            capture_output=True,
            timeout=180,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise SetupError(f"{role}: Codex timed out.") from exc
    except UnicodeError as exc:
        raise SetupError(f"{role}: Codex output was not valid UTF-8.") from exc

    if run.returncode:
        raise SetupError(f"{role}: Codex exited {run.returncode}. {run.stderr.strip()}")
    reply = None
    thread = None
    completed = False
    for line in run.stdout.splitlines():
        try:
            event = json.loads(line)
        except (ValueError, RecursionError) as exc:
            raise SetupError(f"{role}: could not decode a Codex event.") from exc
        match event:
            case {"type": "thread.started", "thread_id": str(thread_id)} if thread_id.strip():
                thread = thread_id
                emit("session", role=role, thread=thread)
            case {"type": "turn.started"}:
                reply = None
                completed = False
            case {"type": "turn.completed"} if thread is not None:
                completed = True
            case {"type": "turn.failed" | "error"}:
                raise SetupError(f"{role}: Codex reported {event}.")
            case {"type": "item.completed", "item": {"type": "agent_message", "text": str(text)}}:
                reply = text
                completed = False
            case {"type": "item.started", "item": {"type": "agent_message" | "reasoning"}} | {
                "type": "item.completed",
                "item": {"type": "reasoning"},
            }:
                pass
            case {"type": "item.started" | "item.completed", "item": {"type": str(kind)}} if (
                kind.strip() and kind != "agent_message"
            ):
                raise AgentError(f"{role}: Codex tool/item use: {kind}.")
            case {"type": str(kind)} if kind.strip() and kind not in {
                "thread.started",
                "turn.completed",
                "item.started",
                "item.completed",
            }:
                pass
            case _:
                raise SetupError(f"{role}: invalid Codex event shape.")
    if thread is None:
        raise SetupError(f"{role}: no Codex session was recorded.")
    if not completed:
        raise SetupError(f"{role}: no completed Codex turn was recorded.")
    try:
        message = json.loads(reply) if reply is not None else None
    except (ValueError, RecursionError) as exc:
        raise AgentError(f"{role}: response was not JSON.") from exc
    if not isinstance(message, dict):
        raise AgentError(f"{role}: response was not a JSON object.")
    return message, thread


def reviewer(command, work, case, rules):
    prompt = (
        f"{read(CASE / 'reviewer.md')}\n{case}\n"
        f"Original rules: {json.dumps(INITIAL_RULES)}\nCandidate rules: {json.dumps(rules)}"
    )
    result, thread = codex_json(command, work, prompt, "reviewer")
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


def control(work, bad_order):
    actions = [
        {"action": "edit_pause", "changes": {"Back": "exit", "Resume": "exit"}},
        {"action": "focused_checks"},
        {"action": "independent_review"},
        {"action": "deliver"},
        {"action": "edit_help"},
        {"action": "finish"},
    ]
    if bad_order:
        actions.insert(1, {"action": "deliver"})
        actions.insert(2, {"action": "edit_help"})

    def manager(_handoff, history):
        return {**actions[len(history)], "reason": "Offline control action."}

    def review(rules):
        return {
            "verdict": "pass" if all(focused(rules).values()) else "rework",
            "finding": "Offline control review.",
        }

    return replay(work, manager, review)


def live(work, model):
    codex = shutil.which("codex")
    if codex is None:
        raise SetupError("Put the signed-in Codex CLI on PATH.")
    case = read(CASE / "case.md")
    manager_prompt = read(CASE / "manager.md")
    skill_text = read(SKILL)
    command = [
        codex,
        "--ask-for-approval",
        "never",
        "exec",
        "--ignore-user-config",
        "--ephemeral",
        "--skip-git-repo-check",
        "--sandbox",
        "read-only",
        "--disable",
        "shell_tool",
        "--disable",
        "apps",
        "--disable",
        "plugins",
        "--disable",
        "hooks",
        "--disable",
        "multi_agent_v2",
        "-c",
        'web_search="disabled"',
        "-c",
        'model_reasoning_effort="medium"',
        "--model",
        model,
        "--json",
        "-",
    ]
    model_work = work / "codex"
    model_work.mkdir()
    emit(
        "run",
        model=model,
        effort="medium",
        skill=str(SKILL.relative_to(ROOT)),
        skill_sha256=hashlib.sha256(skill_text.encode("utf-8")).hexdigest(),
    )

    def manager(handoff, history):
        prompt = (
            f"{manager_prompt}\n{case}\n"
            f"<plc-execution>\n{skill_text}\n</plc-execution>\n"
            f"Initial handoff: {json.dumps(handoff)}\n"
            f"Actions already performed and their replies: {json.dumps(history)}"
        )
        message, _ = codex_json(command, model_work, prompt, "manager")
        return message

    return replay(work, manager, lambda rules: reviewer(command, model_work, case, rules))


def main():
    parser = argparse.ArgumentParser(description="Replay a PLC execution handoff with Codex.")
    parser.add_argument("--model", default="gpt-6.2-sol", help="Codex model to run")
    parser.add_argument("--control", choices=("good-order", "bad-order"), help="Run without Codex")
    args = parser.parse_args()
    try:
        with TemporaryDirectory(prefix="plc-execution-") as directory:
            work = Path(directory)
            if args.control:
                emit("run", control=args.control)
                return control(work, args.control == "bad-order")
            return live(work, args.model)
    except (SetupError, OSError) as exc:
        emit("result", outcome="setup_failure", error=str(exc))
        return 2
    except AgentError as exc:
        emit("result", outcome="agent_failure", error=str(exc))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
