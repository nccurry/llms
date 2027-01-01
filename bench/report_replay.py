import argparse
import hashlib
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

BENCH = Path(__file__).resolve().parent
CASE_SKILLS = {
    "coordination": "coordinate-workstreams",
    "wrapup": "plc-wrapup",
    "efficiency": "review-agent-session",
    "rendering": "design-for-change",
    "exceptions": "resolve-review-comments",
    "triage": "audit-codebase",
    "upgrade": "audit-tests",
    "handoff": "plc-execution",
}
RESPONSE_FORMAT = (
    "Use only the information below. Do not call tools. "
    'Return one JSON object with a nonempty "report" string and no other fields.\n\n'
)


def main():
    parser = argparse.ArgumentParser(description="Replay a workflow decision with Codex.")
    parser.add_argument("case", choices=CASE_SKILLS)
    parser.add_argument("--model", default="gpt-6.2-sol", help="Codex model to run")
    parser.add_argument("--skill", choices=("supplied", "withheld"), default="supplied")
    args = parser.parse_args()

    try:
        request = RESPONSE_FORMAT + read_required_text(BENCH / args.case / "case.md")
        request_hash = hashlib.sha256(request.encode("utf-8")).hexdigest()
        skill = CASE_SKILLS[args.case]
        instructions = ""
        skill_hashes = {}
        if args.skill == "supplied":
            text = read_required_text(BENCH.parent / "skills" / skill / "SKILL.md")
            instructions = f"<{skill}>\n{text}\n</{skill}>\n\n"
            skill_hashes[skill] = hashlib.sha256(text.encode("utf-8")).hexdigest()
        emit(
            "run",
            case=args.case,
            skill_arm=args.skill,
            model=args.model,
            effort="medium",
            request_sha256=request_hash,
            skill_sha256=skill_hashes,
        )
        command = codex_command(args.model)
        with TemporaryDirectory(prefix=f"workflow-{args.case}-") as work:
            answer, _ = codex_json(
                command, work, instructions + request, args.case, record_usage=True
            )
    except (OSError, SetupError) as exc:
        emit("result", outcome="setup_failure", error=str(exc))
        return 2
    except AgentError as exc:
        emit("result", outcome="agent_failure", error=str(exc))
        return 1

    report = answer.get("report")
    if answer.keys() != {"report"} or not isinstance(report, str) or not report.strip():
        emit(
            "result",
            outcome="agent_failure",
            error='Expected a nonempty "report" and no other fields.',
        )
        return 1
    emit("result", outcome="needs_review", report=report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
