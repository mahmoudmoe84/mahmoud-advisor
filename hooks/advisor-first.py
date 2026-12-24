#!/usr/bin/env python3
"""Stop, and PreToolUse on AskUserQuestion: a decision goes to the advisor before it goes to the owner.

Works only in a project that setup-advisory prepared (docs/agents/advisor.md). It reads the wording, so it can miss a
question or stop for nothing. It shows that the advisor was called, not that its advice was used. It sends the agent
back once for each reply, and any problem of its own lets the reply through.
"""
import json
import os
import re
import sys

# A call to the advisor counts for the message that it was made in, and for the user's next two.
USER_MESSAGES = 3

ASKS = re.compile(r"[^.!?؟\n]*[?؟]")
DECIDES = re.compile(r"\b(approve|approval|which (one|option)|option [A-D1-4]|[A-D] \(recommended|cap|budget)\b", re.I)
RECOMMENDS = re.compile(r"\brecommend(ed|ation|s)?\b|\bmy advice\b|التوصية|أوصي|موصى به", re.I)

MARK = "the advisor has not seen it"
BACK = (
    f"This asks the owner for a decision, and {MARK}. Take it to the advisor first (Skill "
    "tool, mahmoud-advisor:mahmoud-advisor). Then ask the owner only what the owner must decide, with the options, the "
    "recommendation and the reason. If it is no decision, or the advisor has already seen it, end your turn with one "
    "short line that says so, and do not repeat the reply."
)


def asks_for_a_decision(text):
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = "\n".join(line for line in text.splitlines() if not line.lstrip().startswith(">"))
    questions = ASKS.findall(text)
    if not questions:
        return False
    return bool(RECOMMENDS.search(text)) or any(DECIDES.search(q) for q in questions)


def text_of(row):
    content = (row.get("message") or {}).get("content")
    if isinstance(content, str):
        return content
    return "\n".join(part.get("text", "") for part in content or [] if part.get("type") == "text")


def typed_by_the_user(row):
    if row.get("type") != "user" or row.get("isMeta") or row.get("isSidechain") or row.get("isCompactSummary"):
        return False
    origin = row.get("origin")
    return bool(text_of(row).strip()) and (not isinstance(origin, dict) or origin.get("kind") == "human")


def calls_the_advisor(row):
    if row.get("type") != "assistant" or row.get("isSidechain"):
        return False
    content = (row.get("message") or {}).get("content")
    for part in content if isinstance(content, list) else []:
        if part.get("type") != "tool_use":
            continue
        given = part.get("input") or {}
        name = {"Skill": given.get("skill"), "Agent": given.get("subagent_type")}.get(part.get("name")) or ""
        if name.endswith(("mahmoud-advisor", "mahmoud-master-advisor")):
            return True
    return False


def advisor_was_asked(rows):
    seen = 0
    for row in reversed(rows):
        if calls_the_advisor(row):
            return True
        if typed_by_the_user(row):
            seen += 1
            if seen == USER_MESSAGES:
                return False
    return False


def was_sent_back(rows):
    """A question dialog has no `stop_hook_active`, so look for our own words since the user's last message."""
    for row in reversed(rows):
        if typed_by_the_user(row):
            return False
        if row.get("type") == "user" and MARK in json.dumps(row, ensure_ascii=False):
            return True
    return False


def read(path):
    rows = []
    with open(path, encoding="utf-8") as lines:
        for line in lines:
            try:
                rows.append(json.loads(line))
            except ValueError:
                continue
    return rows


def main():
    event = json.load(sys.stdin)
    project = os.environ.get("CLAUDE_PROJECT_DIR") or event.get("cwd") or "."
    if event.get("stop_hook_active") or not os.path.isfile(os.path.join(project, "docs/agents/advisor.md")):
        return 0
    if event.get("hook_event_name") == "PreToolUse":
        asked = "\n".join(
            [q.get("question", "") + " " + " ".join(o.get("label", "") for o in q.get("options") or [])
             for q in (event.get("tool_input") or {}).get("questions") or []]
        )
    else:
        asked = event.get("last_assistant_message") or ""
    if not asks_for_a_decision(asked):
        return 0
    rows = read(event["transcript_path"])
    if advisor_was_asked(rows) or was_sent_back(rows):
        return 0
    print(BACK, file=sys.stderr)
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:  # A broken check must never hold a session.
        sys.exit(0)
