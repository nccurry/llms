import json
import shutil
import subprocess


class SetupError(Exception):
    pass


class AgentError(Exception):
    pass


def emit(event, **details):
    print(json.dumps({"event": event, **details}), flush=True)


def read_required_text(path):
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise SetupError(f"Could not read required UTF-8 input {path}: {exc}") from exc
    if not text.removeprefix("\ufeff").strip():
        raise SetupError(f"Required input is blank: {path}")
    return text


def codex_command(model):
    codex = shutil.which("codex")
    if codex is None:
        raise SetupError("Put the signed-in Codex CLI on PATH.")
    return [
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


def codex_json(command, work, prompt, role, *, record_usage=False):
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
    tool_kind = None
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
                if record_usage:
                    emit("usage", role=role, usage=event.get("usage"))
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
                if not record_usage:
                    raise AgentError(f"{role}: Codex tool/item use: {kind}.")
                tool_kind = tool_kind or kind
            case {"type": str(kind)} if kind.strip() and kind not in {
                "thread.started",
                "turn.completed",
                "item.started",
                "item.completed",
            }:
                pass
            case _:
                raise SetupError(f"{role}: invalid Codex event shape.")
    if tool_kind is not None:
        raise AgentError(f"{role}: Codex tool/item use: {tool_kind}.")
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
