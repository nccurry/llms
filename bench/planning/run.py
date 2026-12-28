import argparse
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory


def read_required_text(path: Path) -> str:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise ValueError(f"Could not read required UTF-8 input {path}: {exc}") from exc
    if not text.removeprefix("\ufeff").strip():
        raise ValueError(f"Required input is blank: {path}")
    return text


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the planning benchmark with Codex.")
    parser.add_argument("--model", help="Codex model to run")
    parser.add_argument(
        "--skill", choices=("supplied", "withheld"), help="Run one arm of a planning comparison"
    )
    args = parser.parse_args()

    case = Path(__file__).resolve().parent
    skills = case.parent.parent / "skills"
    codex = shutil.which("codex")
    if codex is None:
        parser.error("Put the signed-in Codex CLI on PATH.")

    sections = [
        ("Discussion", case / "discussion.md"),
        ("Draft PLC", case / "draft.md"),
        ("$review-and-fix-plc", skills / "review-and-fix-plc" / "SKILL.md"),
    ]
    if args.skill != "withheld":
        sections.append(("$plc-planning", skills / "plc-planning" / "SKILL.md"))
    try:
        inputs = ""
        for heading, path in sections:
            inputs += f"\n\n--- Begin {heading} ---\n{read_required_text(path)}\n"
            inputs += f"--- End {heading} ---\n"
        review_template = read_required_text(case / "review-prompt.md")
        planning_template = read_required_text(case / "prompt.md")
    except ValueError as exc:
        parser.error(str(exc))

    review_role = " for $review-and-fix-plc" if args.skill is None else ""
    review_prompt = review_template.replace("{review_role}", review_role) + inputs
    request = "Correct the draft PLC against the discussion below."
    if args.skill is None:
        request = (
            "Use $review-and-fix-plc and $plc-planning to correct the draft PLC against the\n"
            "discussion below. Use the included skill texts."
        )
    planning_prompt = planning_template.replace("{request}", request) + inputs

    cmd = [
        codex,
        "exec",
        "--ignore-user-config",
        "--ephemeral",
        "--skip-git-repo-check",
        "--sandbox",
        "read-only",
        "--json",
    ]
    if args.model:
        cmd.extend(("--model", args.model))

    with TemporaryDirectory(prefix="plc-planning-") as work:
        review_path = Path(work) / "review.md"
        review = subprocess.run(  # noqa: S603 - Run the Codex CLI selected from the user's PATH.
            [*cmd, "--output-last-message", str(review_path), "-"],
            input=review_prompt,
            encoding="utf-8",
            cwd=work,
            check=False,
        )
        if review.returncode:
            return review.returncode
        findings = review_path.read_text(encoding="utf-8") if review_path.is_file() else ""
        if not findings.strip():
            parser.error("The reviewer session did not return findings.")

        planning_prompt += f"\n--- Begin independent review ---\n{findings}\n--- End review ---\n"
        return subprocess.run(  # noqa: S603 - Run the Codex CLI selected from the user's PATH.
            [*cmd, "-"], input=planning_prompt, encoding="utf-8", cwd=work, check=False
        ).returncode


if __name__ == "__main__":
    raise SystemExit(main())
