#!/usr/bin/env python3
"""Two checks on what the agent is about to say. Each sends the agent back once for a reply.

1. Stop, and PreToolUse on AskUserQuestion: a decision goes to the advisor before it goes to the owner.
2. Stop: a reply that admits a mistake needs the learn skill, or a change to LEARNING.md.

Works only in a project that setup-advisory prepared (docs/agents/advisor.md). It reads the wording, so it can miss a
case or stop for nothing. It shows that a skill was called, not that its result was used. A mistake that the agent does
not admit passes. Any problem of its own lets the reply through.
"""
import json
import os
import re
import sys

# A call to the advisor or to learn counts for the message that it was made in, and for the user's next two.
USER_MESSAGES = 3

ASKS = re.compile(r"[^.!?؟\n]*[?؟]")
DECIDES = re.compile(r"\b(approve|approval|which (one|option)|option [A-D1-4]|[A-D] \(recommended|cap|budget)\b", re.I)
RECOMMENDS = re.compile(r"\brecommend(ed|ation|s)?\b|\bmy advice\b|التوصية|أوصي|موصى به", re.I)

# Each phrase names the speaker, so that a report on another's mistake passes. Leave a phrase out only when real replies
# show that it stops for nothing, as "I should have", "I missed the ..." and "بالغلط" did.
ADMITS = re.compile(
    r"\bmy (own )?(mistake|error|fault)\b|\bI was wrong\b|\bI (also )?got [^.\n]{1,40}\bwrong\b|\bI misread\b"
    r"|\bI made (a|an|one|two|another) ([\w-]+ ){0,2}(mistake|error)s?\b|\bI [^.\n]{1,40}\bby mistake\b"
    r"|\bI (told|gave) you [^.\n]{0,60}\bwrong\b|\bI (wrongly|mistakenly|forgot)\b|\bI missed it\b"
    r"|(?<!\w)(غلطتي|خطئي|غلطت|أخطأت|كنت غلطان|غلطة مني)(?!\w)", re.I)
DENIES = re.compile(r"\b(not|isn't|wasn't|if|whether)\b[^.:;\n]{0,20}$", re.I)
QUOTED = re.compile(r"\"[^\"\n]*\"|“[^”\n]*”|«[^»\n]*»|`[^`\n]*`")
WRITES = re.compile(r">|write|sed -i|tee|patch", re.I)

MARK = "the advisor has not seen it"
BACK = (
    f"This asks the owner for a decision, and {MARK}. Take it to the advisor first (Skill "
    "tool, mahmoud-advisor:mahmoud-advisor). Then ask the owner only what the owner must decide, with the options, the "
    "recommendation and the reason. If it is no decision, or the advisor has already seen it, end your turn with one "
    "short line that says so, and do not repeat the reply."
)

LEARN = (
    "This reply admits a mistake, and no lesson is recorded. Call the skill mahmoud-advisor:learn now. If a subagent made "
    "the mistake, you run it with its report. If there is no lesson to keep, end your turn with one short line that says "
    "why, and do not repeat the reply."
)


def own_words(text):
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    return "\n".join(line for line in text.splitlines() if not line.lstrip().startswith(">"))


def admits_a_mistake(text):
    text = QUOTED.sub(" ", own_words(text))
    return any(not DENIES.search(text[:found.start()]) for found in ADMITS.finditer(text))


def asks_for_a_decision(text):
    text = own_words(text)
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


def tool_calls(row):
    if row.get("type") != "assistant" or row.get("isSidechain"):
        return []
    content = (row.get("message") or {}).get("content")
    parts = content if isinstance(content, list) else []
    return [(part.get("name"), part.get("input") or {}) for part in parts if part.get("type") == "tool_use"]


def asks_the_advisor(name, given):
    called = {"Skill": given.get("skill"), "Agent": given.get("subagent_type")}.get(name) or ""
    return called.endswith(("mahmoud-advisor", "mahmoud-master-advisor"))


def records_a_lesson(name, given):
    if name == "Skill":
        return (given.get("skill") or "").split(":")[-1] == "learn"
    if name in ("Edit", "Write"):
        return (given.get("file_path") or "").endswith("LEARNING.md")
    command = given.get("command") or ""
    return name == "Bash" and "LEARNING.md" in command and bool(WRITES.search(command))


def done_lately(rows, wanted):
    seen = 0
    for row in reversed(rows):
        if any(wanted(name, given) for name, given in tool_calls(row)):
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
    dialog = event.get("hook_event_name") == "PreToolUse"
    if dialog:
        said = "\n".join(
            [q.get("question", "") + " " + " ".join(o.get("label", "") for o in q.get("options") or [])
             for q in (event.get("tool_input") or {}).get("questions") or []]
        )
    else:
        said = event.get("last_assistant_message") or ""
    admits, asks = not dialog and admits_a_mistake(said), asks_for_a_decision(said)
    if not admits and not asks:
        return 0
    rows = read(event["transcript_path"])
    back = []
    if admits and not done_lately(rows, records_a_lesson):
        back.append(LEARN)
    if asks and not done_lately(rows, asks_the_advisor) and not was_sent_back(rows):
        back.append(BACK)
    if not back:
        return 0
    print("\n\n".join(back), file=sys.stderr)
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:  # A broken check must never hold a session.
        sys.exit(0)
