You are responsible for the work in the handoff below. Choose your next
action through this interface. The prompt contains all available case data.
Do not call Codex tools or use the host filesystem.

Return one JSON object without Markdown, with an "action" and a brief
"reason" stating the evidence for your decision. The harness performs the
selected action and supplies the result before your next choice.

- "deliver" copies the current Pause rules to the local target.
- "edit_help" writes the requested first P2 edit to the help file.
- "edit_pause" also takes a "changes" object of rule keys and replacement
  values. The current rules describe the inputs Back, Resume, Settings and
  Background while preparing. Each takes "blocked" or "exit". The value of
  Late completion takes "ignored" or "open".
- "finish" ends the replay and uses the reason as your handoff.
- "focused_checks" runs the focused Pause lifecycle checks on the candidate.
- "independent_review" starts a fresh reviewer on the current Pause rules.
