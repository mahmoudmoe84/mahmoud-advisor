# Mahmoud advisor

A plugin for Claude Code. An advisor that questions the coding agent before it decides, and three small skills that
keep a project's lessons and rules in order.

| Skill | What it does | Who starts it |
|---|---|---|
| `mahmoud-advisor` | Questions the caller, checks each claim, weighs the options and decides. The caller may argue back with facts. | An agent, or you |
| `learn` | Turns a mistake into a test, a coding standard or a corrected document | An agent, or you |
| `prune` | Takes old and bloated text out of `AGENTS.md`, `LEARNING.md` and the decision records | You say yes first |
| `setup-advisory` | Prepares a project, once | You |

## When an agent asks

The agent works alone by default. It stops and asks before it acts when a choice is expensive to undo, when it adds
something to run or to learn, when two good options are left, when it is stuck after a second failed fix, or when the
request contradicts the spec. It also asks before it brings you a decision, so that you get fewer questions, each with a
tested recommendation. `setup-advisory` writes this list into the repository's `AGENTS.md`.

## What the plugin checks

These run only in a project that has `docs/agents/advisor.md`, which `setup-advisory` writes.

| Check | When | Limit |
|---|---|---|
| A decision question that the advisor has not seen is sent back once | At the end of a reply, and before a question dialog | It reads the wording, so it can miss one or stop for nothing. It does not see if the advice was used. It needs `python3` |
| A reply that admits a mistake is sent back once when `learn` did not run and `LEARNING.md` did not change | At the end of a reply | It reads the agent's own words, so it misses a mistake that the agent does not admit. Fixed bugs are covered only by the rule in `AGENTS.md`. It needs `python3` |
| A folder with older rules than `origin/develop` or the default branch is reported | At the start of a session | It compares with the last fetch |

Lessons stay in the project where they happened, in its own files. The plugin holds only the method, so nothing from one
project reaches another.

The first two checks read English and Arabic. The rules in `AGENTS.md` work in every language. For another language, open
an issue with the words that your agent uses.

At the start of a session, a small check asks if you want to prune when `AGENTS.md`, `CLAUDE.md` or `LEARNING.md` is over
50 lines, or `CODING_STANDARDS.md` over 1,000. It is silent in a project that has no `LEARNING.md`.

## Install

```
claude plugin marketplace add mahmoudmoe84/mahmoud-advisor
claude plugin install mahmoud-advisor@mahmoud
```

On the web or a phone, add this repository at claude.ai, *Customize > Plugins > Add marketplace*. An uploaded copy works too,
and does not update by itself.

Then run `/mahmoud-advisor:setup-advisory` once in each project, and again after an update that adds rules. The advisor runs on the model that
`agents/mahmoud-master-advisor.md` names. Change that line if your account does not have it.

## Beside other skills

It is an advisor, and works alone or beside any other set of skills. It decides if a thing should exist, where its data
lives, what can fail and what it costs. The design of code stays with the skill that you have for it.
