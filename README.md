# Mahmoud advisor

A plugin for Claude Code. An advisor that questions the coding agent before it decides, and three small skills that
keep a project's lessons and rules in order.

| Skill | What it does | Who starts it |
|---|---|---|
| `mahmoud-advisor` | Questions the caller, checks each claim, weighs the options and decides. The caller may argue back with facts. | An agent, or you |
| `learn` | Turns a mistake into a test, a coding standard or a corrected document | An agent, or you |
| `prune` | Takes old and bloated text out of `AGENTS.md`, `LEARNING.md` and the decision records | You say yes first |
| `setup-advisor` | Prepares a project, once | You |

At the start of a session, a small check asks if you want to prune when `AGENTS.md`, `CLAUDE.md` or `LEARNING.md` is over
50 lines, or `CODING_STANDARDS.md` over 1,000. It is silent in a project that has no `LEARNING.md`.

## Install

```
claude plugin marketplace add mahmoudmoe84/mahmoud-advisor
claude plugin install mahmoud-advisor@mahmoud
```

On the web or a phone, add this repository at claude.ai, *Customize > Plugins > Add marketplace*. An uploaded copy works too,
and does not update by itself.

Then run `/mahmoud-advisor:setup-advisor` once in each project. The advisor runs on the model that
`agents/mahmoud-master-advisor.md` names. Change that line if your account does not have it.

## Beside other skills

It is an advisor, and works alone or beside any other set of skills. It decides if a thing should exist, where its data
lives, what can fail and what it costs. The design of code stays with the skill that you have for it.
