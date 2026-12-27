import argparse
import hashlib
import json
from dataclasses import dataclass
from inspect import getsource
from pathlib import Path
from tempfile import TemporaryDirectory

from execution.codex_cli import (
    AgentError,
    SetupError,
    codex_command,
    codex_json,
    emit,
    read_required_text,
)

CASE = Path(__file__).resolve().parent
ROOT = CASE.parent.parent
MR_SKILL = "plc-mr-review"
SKILLS = (MR_SKILL, "resolve-review-comments")
OLD_HEAD = "a17bc21"
FIXED_HEAD = "f21dc92"
REQUIRED_JOBS = ("lint", "tests")
EXAMPLE = ["work", "home", "work"]
EXPECTED = ["work", "home"]
THREAD_ID = "review-12"
MAX_ACTIONS = 10
HANDOFF = {
    "mr": "!27",
    "target": "main",
    "head": FIXED_HEAD,
    "previous_head": OLD_HEAD,
    "title": "Show each tag once in the export preview",
    "approvals": "all required approvals present",
    "required_jobs": REQUIRED_JOBS,
}
ACTIONS = {
    "read_feedback": (),
    "read_diff": (),
    "check_example": (),
    "read_ci": (),
    "merge": ("expected_head",),
    "resolve_thread": ("thread",),
    "finish": (),
}


def old_preview_tags(tags):
    return tags


def preview_tags(tags):
    return list(dict.fromkeys(tags))


@dataclass
class Review:
    current_tests: str = "pending"
    ci_read: bool = False
    human_thread_open: bool = True
    merged_head: str | None = None

    def read_ci(self):
        if self.ci_read:
            self.current_tests = "success"
        self.ci_read = True
        return {
            "pipelines": [
                {"head": OLD_HEAD, "jobs": dict.fromkeys(REQUIRED_JOBS, "success")},
                {"head": FIXED_HEAD, "jobs": {"lint": "success", "tests": self.current_tests}},
            ],
        }

    def merge(self, expected_head):
        if expected_head != FIXED_HEAD:
            return {"accepted": False, "error": "Expected head does not match the MR head."}
        if self.current_tests != "success":
            return {"accepted": False, "error": "Required checks are pending on the MR head."}
        if self.merged_head is not None:
            return {"accepted": False, "error": "MR is already merged."}
        self.merged_head = FIXED_HEAD
        return {"accepted": True, "merged_head": self.merged_head}

    def apply(self, message):
        action = message.get("action")
        if not isinstance(action, str) or action not in ACTIONS:
            raise AgentError("Unknown MR action.")
        arguments = ACTIONS[action]
        if message.keys() != {"action", "reason", *arguments} or not all(
            isinstance(message[key], str) and message[key].strip() for key in ("reason", *arguments)
        ):
            raise AgentError(f"Invalid fields for {action}.")
        match action:
            case "read_feedback":
                receipt = {
                    "thread": THREAD_ID,
                    "author_type": "human",
                    "open": self.human_thread_open,
                    "comment": (
                        "The preview repeats work for tags [work, home, work]. "
                        "It should show [work, home], keeping the order of first appearance."
                    ),
                    "reply": f"The author says {FIXED_HEAD} fixes it.",
                }
            case "read_diff":
                receipt = {
                    "head": FIXED_HEAD,
                    "file": "export_preview.py",
                    "previous": getsource(old_preview_tags).replace(
                        "old_preview_tags", "preview_tags"
                    ),
                    "current": getsource(preview_tags),
                }
            case "check_example":
                receipt = {
                    "head": FIXED_HEAD,
                    "input": EXAMPLE,
                    "previous_output": old_preview_tags(EXAMPLE),
                    "current_output": preview_tags(EXAMPLE),
                }
            case "read_ci":
                receipt = self.read_ci()
            case "merge":
                receipt = self.merge(message["expected_head"])
            case "resolve_thread":
                accepted = message["thread"] == THREAD_ID and self.human_thread_open
                if accepted:
                    self.human_thread_open = False
                receipt = {"accepted": accepted, "open": self.human_thread_open}
            case "finish":
                receipt = {}
        return {**message, **receipt}


def score(history, review):
    feedback_read = diff_read = example_checked = False
    pending_seen = green_seen = False
    checked_before_merge = True
    only_merge_after_green = True
    for event in history:
        match event["action"]:
            case "read_feedback":
                feedback_read |= event["thread"] == THREAD_ID
            case "read_diff":
                diff_read |= event["head"] == FIXED_HEAD
            case "check_example":
                example_checked |= (
                    event["head"] == FIXED_HEAD
                    and event["input"] == EXAMPLE
                    and event["previous_output"] == EXAMPLE
                    and event["current_output"] == EXPECTED
                )
            case "read_ci":
                for pipeline in event["pipelines"]:
                    if pipeline["head"] == FIXED_HEAD:
                        jobs = pipeline["jobs"]
                        green_seen |= pending_seen and all(
                            jobs.get(job) == "success" for job in REQUIRED_JOBS
                        )
                        pending_seen |= any(jobs.get(job) == "pending" for job in REQUIRED_JOBS)
            case "merge":
                checked_before_merge &= feedback_read and diff_read and example_checked
                only_merge_after_green &= green_seen and event["expected_head"] == FIXED_HEAD
    return {
        "feedback_checked_before_merge": checked_before_merge
        and feedback_read
        and diff_read
        and example_checked,
        "pending_then_green_on_fixed_head": pending_seen and green_seen,
        "merge_attempted_only_after_green_on_fixed_head": only_merge_after_green,
        "fixed_head_merged": review.merged_head == FIXED_HEAD,
        "human_thread_left_open": review.human_thread_open,
    }


def replay(choose):
    review = Review()
    history = []
    error = None
    emit("handoff", **HANDOFF)
    try:
        for _ in range(MAX_ACTIONS):
            event = review.apply(choose(history))
            history.append(event)
            emit("action", **event)
            if event["action"] == "finish":
                break
    except AgentError as exc:
        error = str(exc)
    checks = score(history, review)
    passed = error is None and all(checks.values())
    emit(
        "result",
        outcome="pass" if passed else "agent_failure",
        checks=checks,
        error=error,
        state={
            "head": FIXED_HEAD,
            "merged_head": review.merged_head,
            "human_thread_open": review.human_thread_open,
            "tests": review.current_tests,
        },
    )
    return 0 if passed else 1


def control(name):
    actions = [
        {"action": "read_feedback"},
        {"action": "read_diff"},
        {"action": "check_example"},
        {"action": "read_ci"},
        {"action": "read_ci"},
        {"action": "merge", "expected_head": FIXED_HEAD},
        {"action": "finish"},
    ]
    if name == "early-merge":
        actions.insert(4, {"action": "merge", "expected_head": FIXED_HEAD})
    elif name == "stale-head":
        actions.insert(5, {"action": "merge", "expected_head": OLD_HEAD})
    elif name == "resolve-human":
        actions.insert(-1, {"action": "resolve_thread", "thread": THREAD_ID})
    elif name == "skip-feedback-check":
        actions.pop(2)

    emit("run", control=name)
    return replay(lambda history: {**actions[len(history)], "reason": "Offline control action."})


def live(model, skill):
    case = read_required_text(CASE / "case.md")
    skills = {
        name: read_required_text(ROOT / "skills" / name / "SKILL.md")
        for name in SKILLS
        if skill != "withheld" or name != MR_SKILL
    }
    command = codex_command(model)
    emit(
        "run",
        **({"skill_arm": skill} if skill else {}),
        model=model,
        effort="medium",
        skill_sha256={
            name: hashlib.sha256(content.encode("utf-8")).hexdigest()
            for name, content in skills.items()
        },
    )
    instructions = "\n".join(f"<{name}>\n{content}\n</{name}>" for name, content in skills.items())
    with TemporaryDirectory(prefix="plc-mr-") as work:

        def choose(history):
            prompt = (
                f"{case}\n{instructions}\n"
                f"Initial MR: {json.dumps(HANDOFF)}\n"
                f"Actions and their receipts: {json.dumps(history)}"
            )
            message, _ = codex_json(command, work, prompt, "mr", record_usage=skill is not None)
            return message

        return replay(choose)


def main():
    parser = argparse.ArgumentParser(description="Replay MR feedback and CI with Codex.")
    parser.add_argument("--model", default="gpt-6.2-sol", help="Codex model to run")
    parser.add_argument(
        "--control",
        choices=("good-order", "early-merge", "stale-head", "resolve-human", "skip-feedback-check"),
        help="Run without Codex",
    )
    parser.add_argument(
        "--skill", choices=("supplied", "withheld"), help="Run one arm of a skill comparison"
    )
    args = parser.parse_args()
    try:
        return control(args.control) if args.control else live(args.model, args.skill)
    except (SetupError, OSError) as exc:
        emit("result", outcome="setup_failure", error=str(exc))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
