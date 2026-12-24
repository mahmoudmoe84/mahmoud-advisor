"""Run: python3 tests/test_hooks.py"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

HOOKS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "hooks")
ASK = "I recommend A.\n\nDo you choose A or B?"


def user(text, **more):
    return {"type": "user", "message": {"content": text}, **more}


def tool(name, **given):
    return {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": name, "input": given}]}}


ADVISOR = tool("Skill", skill="mahmoud-advisor:mahmoud-advisor")


class AdvisorFirst(unittest.TestCase):
    def run_hook(self, reply=ASK, rows=(), prepared=True, **event):
        with tempfile.TemporaryDirectory() as project:
            if prepared:
                os.makedirs(project + "/docs/agents")
                open(project + "/docs/agents/advisor.md", "w").close()
            with open(project + "/t.jsonl", "w") as out:
                out.write("\n".join(json.dumps(row) for row in rows) + "\nnot json\n")
            given = {"hook_event_name": "Stop", "transcript_path": project + "/t.jsonl",
                     "last_assistant_message": reply, **event}
            return subprocess.run([sys.executable, "-I", HOOKS + "/advisor-first.py"], input=json.dumps(given), text=True,
                                  capture_output=True, env={**os.environ, "CLAUDE_PROJECT_DIR": project})

    def test_a_decision_goes_back_with_the_reason(self):
        result = self.run_hook(rows=[user("go")])
        self.assertEqual(result.returncode, 2)
        self.assertIn("Take it to the advisor first", result.stderr)

    def test_it_passes_after_the_advisor(self):
        self.assertEqual(self.run_hook(rows=[user("go"), ADVISOR]).returncode, 0)

    def test_an_old_advisor_call_does_not_count(self):
        self.assertEqual(self.run_hook(rows=[ADVISOR, user("1"), user("2"), user("3")]).returncode, 2)

    def test_notifications_are_not_user_messages(self):
        note = user("done", origin={"kind": "task-notification"})
        self.assertEqual(self.run_hook(rows=[ADVISOR, user("1"), note, note, note]).returncode, 0)

    def test_reading_about_the_advisor_is_not_asking_it(self):
        self.assertEqual(self.run_hook(rows=[user("go"), tool("Read", file_path="mahmoud-advisor")]).returncode, 2)

    def test_it_sends_back_only_once(self):
        self.assertEqual(self.run_hook(stop_hook_active=True).returncode, 0)

    def test_other_projects_are_left_alone(self):
        self.assertEqual(self.run_hook(prepared=False).returncode, 0)

    def test_a_reply_without_a_decision_passes(self):
        for reply in ("Done.", "I recommend A.", "Which file did you mean?", "> I recommend A?\n\nDone."):
            self.assertEqual(self.run_hook(reply).returncode, 0, reply)

    def test_arabic(self):
        self.assertEqual(self.run_hook("التوصية: أ.\n\nهل نختار أ؟").returncode, 2)

    def test_the_question_dialog(self):
        asked = {"questions": [{"question": "Which one?", "options": [{"label": "A (Recommended)"}, {"label": "B"}]}]}
        self.assertEqual(self.run_hook("", hook_event_name="PreToolUse", tool_input=asked).returncode, 2)

    def test_the_question_dialog_is_sent_back_only_once(self):
        asked = {"questions": [{"question": "Which one?", "options": [{"label": "A (Recommended)"}]}]}
        refused = {"type": "user", "message": {"content": [
            {"type": "tool_result", "content": "This asks the owner for a decision, and the advisor has not seen it."}]}}
        for rows, code in (([user("go"), refused], 0), ([user("go"), refused, user("next")], 2)):
            result = self.run_hook("", rows=rows, hook_event_name="PreToolUse", tool_input=asked)
            self.assertEqual(result.returncode, code)

    def test_a_broken_input_never_holds_a_session(self):
        self.assertEqual(self.run_hook(transcript_path="/nowhere").returncode, 0)


class SteeringBehind(unittest.TestCase):
    def test_only_an_old_folder_is_reported(self):
        with tempfile.TemporaryDirectory() as root:
            def git(*args, at="up"):
                subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "-C", f"{root}/{at}", *args],
                               check=True, capture_output=True)

            def commit(name):
                os.makedirs(f"{root}/up/docs/agents", exist_ok=True)
                with open(f"{root}/up/{name}", "a") as out:
                    out.write("x\n")
                git("add", "."), git("commit", "-m", name)

            def report():
                return subprocess.run([HOOKS + "/steering-behind.sh"], capture_output=True, text=True,
                                      env={**os.environ, "CLAUDE_PROJECT_DIR": root + "/down"}).stdout

            os.mkdir(root + "/up")
            git("init", "-b", "main"), commit("AGENTS.md")
            subprocess.run(["git", "clone", "-q", root + "/up", root + "/down"], check=True)
            commit("AGENTS.md"), git("fetch", at="down")
            self.assertEqual(report(), "", "the project has no advisor")
            commit("docs/agents/advisor.md"), git("fetch", at="down")
            self.assertIn("2 newer commits on origin/HEAD", report())
            git("merge", "--ff-only", "origin/main", at="down")
            commit("code.py"), git("fetch", at="down")
            self.assertEqual(report(), "", "newer code is not newer rules")


if __name__ == "__main__":
    unittest.main()
