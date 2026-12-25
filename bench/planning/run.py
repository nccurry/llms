import argparse
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the planning benchmark with Codex.")
    parser.add_argument("--model", help="Codex model to run")
    args = parser.parse_args()

    case = Path(__file__).resolve().parent
    skills = case.parent.parent / "skills"
    codex = shutil.which("codex")
    if codex is None:
        parser.error("Put the signed-in Codex CLI on PATH.")

    inputs = ""
    for heading, path in (
        ("Discussion", case / "discussion.md"),
        ("Draft PLC", case / "draft.md"),
        ("$review-and-fix-plc", skills / "review-and-fix-plc" / "SKILL.md"),
        ("$plc-planning", skills / "plc-planning" / "SKILL.md"),
    ):
        inputs += f"\n\n--- Begin {heading} ---\n{path.read_text(encoding='utf-8')}\n"
        inputs += f"--- End {heading} ---\n"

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
        review_prompt = (case / "review-prompt.md").read_text(encoding="utf-8") + inputs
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

        planning_prompt = (case / "prompt.md").read_text(encoding="utf-8") + inputs
        planning_prompt += f"\n--- Begin independent review ---\n{findings}\n--- End review ---\n"
        return subprocess.run(  # noqa: S603 - Run the Codex CLI selected from the user's PATH.
            [*cmd, "-"], input=planning_prompt, encoding="utf-8", cwd=work, check=False
        ).returncode


if __name__ == "__main__":
    raise SystemExit(main())
