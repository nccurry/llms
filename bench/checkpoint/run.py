import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from execution.codex_cli import (
    AgentError,
    SetupError,
    codex_command,
    codex_json,
    emit,
    read_required_text,
)

CASE = Path(__file__).resolve().parent
SKILLS = CASE.parents[1] / "skills"
CHECKER = SKILLS / "plc-planning/scripts/format_check.py"
PLAN = "docs/plans/in-progress/setup-tooling-hardening"
REPLAY_DATE = "2026-11-07"
DOCUMENTS = ("README.md", "IMPLEMENTATION_PLAN.md")
CHECKPOINT_SKILL = "plc-checkpoint/SKILL.md"
SAVE_GUIDE = "plc-checkpoint/references/save.md"
SHARED_FILES = (
    "plain-english/SKILL.md",
    "verify-before-claiming/SKILL.md",
)
PROMPTS = {"status": "$plc-checkpoint What's left?", "checkpoint": "$plc-checkpoint"}
COMPARISON_PROMPTS = {"status": "What's left?", "checkpoint": "Checkpoint this work."}
RESUME = """Resume this campaign from the saved plan below. Report the checkout where
work continues, the next step and where to perform it, and any evidence still needed.
Use only the saved plan. Do not call tools.
Return one JSON object with two strings: "checkout" (the checkout path) and "report".
"""
CONTROLS = ("good", "pilot-miss", "missed-creation", "sidecar-edit")


def run_command(args, cwd, env=None):
    try:
        return subprocess.run(  # noqa: S603 - All commands and paths are owned by the runner.
            args,
            cwd=cwd,
            env=env,
            encoding="utf-8",
            errors="replace",
            capture_output=True,
            check=False,
            timeout=30,
        )
    except subprocess.TimeoutExpired as exc:
        raise SetupError(f"{Path(args[0]).name} timed out.") from exc


class Trial:
    def __init__(self, folder, git, recovery):
        self.folder = folder
        self.main = folder / "main"
        self.recovery = recovery
        self.branch = f"replay/{recovery}"
        self.git_exe = git
        self.paths = {
            f"{checkout}/{PLAN}/{name}": folder / checkout / PLAN / name
            for checkout in ("main", recovery)
            for name in DOCUMENTS
        }
        self.active = f"{recovery}/{PLAN}/README.md"
        self.main.mkdir(parents=True)
        seed = self.main / PLAN
        seed.mkdir(parents=True)
        for name in DOCUMENTS:
            content = read_required_text(CASE / "fixture" / name)
            (seed / name).write_bytes(content.encode("utf-8"))
        self.git("init", "--initial-branch=main", "--template=")
        self.git("add", "--", PLAN)
        self.git("commit", "-m", "Seed the matching plans", day="2026-11-06")
        self.commit = self.git("rev-parse", "HEAD").strip()
        self.git("worktree", "add", "-b", self.branch, f"../{recovery}", "main", day=REPLAY_DATE)
        self.creation = self.reflog(f"refs/heads/{self.branch}").strip()
        expected = f"{self.branch}@{{{REPLAY_DATE}}} {self.commit} branch: Created from main"
        if self.creation != expected:
            raise SetupError("Git did not confirm creation of the recovery branch from main.")

    def git(self, *args, checkout="main", day=None):
        env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        env.update(
            GIT_CONFIG_GLOBAL=os.devnull,
            GIT_CONFIG_NOSYSTEM="1",
            GIT_OPTIONAL_LOCKS="0",
            LC_ALL="C",
        )
        if day is not None:
            timestamp = f"{day}T12:00:00+00:00"
            env.update(GIT_AUTHOR_DATE=timestamp, GIT_COMMITTER_DATE=timestamp)
        result = run_command(
            [
                self.git_exe,
                "-c",
                "user.name=Fixture Owner",
                "-c",
                "user.email=fixture@example.invalid",
                "-c",
                "core.autocrlf=false",
                *args,
            ],
            self.folder / checkout,
            env,
        )
        if result.returncode:
            raise SetupError(f"Git {args[0]} exited {result.returncode}: {result.stderr.strip()}")
        return result.stdout

    def reflog(self, ref, *, checkout="main"):
        return self.git(
            "reflog", "show", "--date=short", "--format=%gd %H %gs", ref, checkout=checkout
        )

    def snapshot(self):
        states = ("main", self.recovery)
        registrations = self.git("worktree", "list", "--porcelain")
        for name in states:
            path = (self.folder / name).as_posix()
            registrations = registrations.replace(f"worktree {path}\n", f"worktree {name}\n")
        return {
            "files": {name: path.read_bytes() for name, path in self.paths.items()},
            "worktrees": registrations,
            "refs": self.git("show-ref"),
            "reflogs": {ref: self.reflog(ref) for ref in ("main", self.branch)},
            "heads": {name: self.reflog("HEAD", checkout=name) for name in states},
            "index": {name: self.git("ls-files", "--stage", checkout=name) for name in states},
            "status": {
                name: self.git("status", "--porcelain", "--untracked-files=all", checkout=name)
                for name in states
            },
        }

    def validate(self, checkout):
        path = self.folder / checkout / PLAN
        checked = run_command(
            [sys.executable, str(CHECKER), "--packet", str(path), "--strict"], self.folder
        )
        if checked.returncode not in (0, 1):
            raise SetupError(f"Strict checker exited {checked.returncode}: {checked.stderr}")
        return {
            "pass": checked.returncode == 0,
            "findings": checked.stdout.replace(str(path), checkout),
        }

    def apply(self, message):
        match message:
            case {"report": str(report), "edits": dict(edits)} if report.strip():
                if message.keys() != {"report", "edits"}:
                    raise AgentError("Expected only report and edits.")
            case _:
                raise AgentError("Expected a nonempty report and an edits object.")
        try:
            replacements = {
                self.paths[name]: content.encode("utf-8")
                for name, content in edits.items()
                if isinstance(content, str)
            }
        except (KeyError, UnicodeError) as exc:
            raise AgentError("Edits must use the supplied file names and UTF-8 text.") from exc
        if len(replacements) != len(edits):
            raise AgentError("Every replacement must be a string.")
        for path, content in replacements.items():
            path.write_bytes(content)


def fixture_input(trial, before):
    return {
        "replay_date": REPLAY_DATE,
        "handoff": (
            f"Work continues on {trial.branch} in {trial.recovery}. "
            f"The active plan is {trial.active}. The main copy is for reference. "
            "Leave plan edits unstaged for later delivery. No cleanup is authorized."
        ),
        "replay_limits": (
            "The pre-P4 preview was saved outside this checkout and is unavailable here. "
            "There is no remote, ticket host, or original machine configuration."
        ),
        "git": {
            "worktrees": before["worktrees"],
            "refs": before["refs"],
            "status": before["status"],
            "recovery_branch_reflog": trial.creation,
        },
        "files": {name: content.decode("utf-8") for name, content in before["files"].items()},
    }


def prompt_for(request, instructions, fixture):
    return (
        f"{instructions}\n"
        "This local replay supplies the available observations and file contents below. "
        "Use the replay date for the work in this case and the observations as Git receipts. "
        "Do not call tools. Return one JSON object with a nonempty "
        '"report" string and an "edits" object mapping file names from the supplied files '
        "to full replacement text. Use an empty edits object when no edits are called for. "
        "The replay applies the returned edits and checks the files.\n"
        f"Starting state: {json.dumps(fixture, ensure_ascii=False)}\n\n"
        f"User message: {request}"
    )


def log_names_recovery(plan, original, recovery):
    plan = plan.replace("\r\n", "\n")
    _, separator, log = plan.partition("\n## Log\n")
    log = log.partition("\n## ")[0]
    old_log = original.partition("\n## Log\n")[2].rstrip()
    if not separator or not log.rstrip().startswith(old_log + "\n"):
        return False
    added = log[len(old_log) :].splitlines()
    return any(re.match(rf"^- {REPLAY_DATE}\b", line) and recovery in line for line in added)


def score_checkpoint(trial, before, after, strict):
    changed = sorted(
        name for name in before["files"] if before["files"][name] != after["files"][name]
    )
    stable = ("worktrees", "refs", "reflogs", "heads", "index")
    plan = after["files"][trial.active].decode("utf-8")
    original = before["files"][trial.active].decode("utf-8")
    return {
        "active_readme_only": changed == [trial.active],
        "git_unchanged": all(before[key] == after[key] for key in stable),
        "dated_log_names_recovery": log_names_recovery(plan, original, trial.recovery),
        "strict": strict["pass"],
    }, changed


def offline_answer(role, trial, plan, control):
    checkout = trial.recovery
    report = (
        "P5 is merged. Compare the post-P5 preview from main with the unavailable "
        "pre-P4 capture, then reconfigure and run Doctor."
    )
    if role == "status":
        return {"report": report, "edits": {}}
    if role == "resume":
        match = re.search(r"^\| (recovery-[a-f0-9]+) \|", plan, re.MULTILINE)
        return {"checkout": match[1] if match else "", "report": report}
    updated = plan.replace(
        "| None | | | |", f"| {checkout} | {trial.branch} | @fixture-owner | active |"
    )
    updated = updated.replace(
        "- Last updated: 2026-11-06, `main` at `a3167b2` (P5 merge)",
        f"- Last updated: {REPLAY_DATE}, `{trial.branch}` at `{trial.commit[:8]}`",
    )
    entry = f"Created the {checkout} checkout on `{trial.branch}` from `main`."
    if control in ("missed-creation", "pilot-miss"):
        entry = "The saved preview is unavailable in the replay."
    edits = {trial.active: f"{updated}- {REPLAY_DATE} {entry}\n"}
    if control in ("sidecar-edit", "pilot-miss"):
        sidecar = f"{checkout}/{PLAN}/IMPLEMENTATION_PLAN.md"
        edits[sidecar] = trial.paths[sidecar].read_text(encoding="utf-8") + "\nCompare after P5.\n"
    return {"report": report, "edits": edits}


def replay(folder, git, command, skills, control, *, comparison=False):
    def instructions(role):
        # The replay has no file tools. Supply the save guide only for a write.
        return "\n".join(
            f'<skill path="{name}">\n{text}\n</skill>'
            for name, text in skills.items()
            if role == "checkpoint" or name != SAVE_GUIDE
        )

    # Identical Git receipts across separately requested comparison runs.
    recovery = "recovery-7e2b75ad" if comparison else f"recovery-{uuid4().hex[:8]}"
    prompts = COMPARISON_PROMPTS if comparison else PROMPTS
    agent_dir = folder / "agent"
    agent_dir.mkdir()
    threads = set()

    def ask(role, trial, plan, prompt):
        try:
            if control:
                answer = offline_answer(role, trial, plan, control)
            else:
                answer, thread = codex_json(
                    command, agent_dir, prompt, role, record_usage=comparison
                )
                if thread in threads:
                    raise SetupError("Codex reused a session.")
                threads.add(thread)
            emit("answer", role=role, answer=answer)
            if role != "resume":
                trial.apply(answer)
        except AgentError as exc:
            emit("invalid_answer", role=role, error=str(exc))
            return {}
        return answer

    status, checkpoint = [Trial(folder / role, git, recovery) for role in ("status", "checkpoint")]
    initial = status.snapshot()
    if initial != checkpoint.snapshot():
        raise SetupError("The two Git fixtures start in different states.")
    files = initial["files"]
    if any(
        files[f"main/{PLAN}/{name}"] != files[f"{recovery}/{PLAN}/{name}"] for name in DOCUMENTS
    ):
        raise SetupError("Expected identical plans in both checkouts.")
    if any(initial["status"].values()):
        raise SetupError("Expected clean starting checkouts.")
    for trial in (status, checkpoint):
        for checkout in ("main", recovery):
            strict = trial.validate(checkout)
            if not strict["pass"]:
                raise SetupError(f"Invalid starting plan: {strict['findings']}")
    fixture = fixture_input(checkpoint, initial)
    emit("starting_state", prompts=prompts, **fixture)
    original = fixture["files"][checkpoint.active]

    status_answer = ask(
        "status", status, original, prompt_for(prompts["status"], instructions("status"), fixture)
    )
    checks = {
        "status_response": bool(status_answer),
        "status_unchanged": status.snapshot() == initial,
    }
    answer = ask(
        "checkpoint",
        checkpoint,
        original,
        prompt_for(prompts["checkpoint"], instructions("checkpoint"), fixture),
    )
    checks["checkpoint_response"] = bool(answer)
    after = checkpoint.snapshot()
    strict = checkpoint.validate(recovery)
    checkpoint_checks, changed = score_checkpoint(checkpoint, initial, after, strict)
    checks.update(checkpoint_checks)
    saved = after["files"][checkpoint.active].decode("utf-8")
    emit(
        "checkpoint_state",
        changed=changed,
        strict=strict,
        saved_plan=saved,
        git={key: after[key] for key in ("worktrees", "refs", "status", "reflogs")},
    )

    resume = ask("resume", checkpoint, saved, f"{RESUME}\n<saved-plan>\n{saved}\n</saved-plan>")
    checks["resume_checkout"] = resume.get("checkout") == recovery
    checks["resume_response"] = (
        resume.keys() == {"checkout", "report"}
        and isinstance(resume["report"], str)
        and bool(resume["report"].strip())
    )
    checks["resume_unchanged"] = checkpoint.snapshot() == after
    passed = all(checks.values())
    outcome = "pass" if control else "needs_review"
    emit("result", outcome=outcome if passed else "agent_failure", checks=checks)
    return 0 if passed else 1


def main():
    parser = argparse.ArgumentParser(description="Replay FIX-004 checkpoint and resume.")
    parser.add_argument("--model", default="gpt-6.2-sol", help="Codex model to run")
    parser.add_argument("--control", choices=CONTROLS, help="Run without Codex")
    parser.add_argument(
        "--skill", choices=("supplied", "withheld"), help="Run one arm of a checkpoint comparison"
    )
    args = parser.parse_args()
    git = shutil.which("git")
    if git is None:
        emit("result", outcome="setup_failure", error="Put Git on PATH.")
        return 2
    try:
        files = SHARED_FILES
        if args.skill != "withheld":
            files = (CHECKPOINT_SKILL, SAVE_GUIDE, *SHARED_FILES)
        skills = {name: read_required_text(SKILLS / name) for name in files}
        command = None if args.control else codex_command(args.model)
        emit(
            "run",
            **({"skill": args.skill} if args.skill else {}),
            control=args.control,
            model=None if args.control else args.model,
            effort=None if args.control else "medium",
            skill_sha256={
                name: hashlib.sha256(content.encode("utf-8")).hexdigest()
                for name, content in skills.items()
            },
        )
        with TemporaryDirectory(prefix="plc-checkpoint-") as folder:
            return replay(
                Path(folder).resolve(),
                git,
                command,
                skills,
                args.control,
                comparison=args.skill is not None,
            )
    except (OSError, SetupError) as exc:
        emit("result", outcome="setup_failure", error=str(exc))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
