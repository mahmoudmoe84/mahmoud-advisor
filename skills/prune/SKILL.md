---
name: prune
description: Prune the files that steer agents (AGENTS.md, CODING_STANDARDS.md, decision records, LEARNING.md). Use when the user says yes to a pruning session or asks to clean these files up.
---

A steering file rots: it fills with text that is old, bloated or no help, and every session pays for it. To prune is to
take that out, and to give what is left its right size and place.

## 1. Look

Read `AGENTS.md`, `CLAUDE.md` and `LEARNING.md` whole, and `CODING_STANDARDS.md` for what is old. Take the decision
records added since the `Pruned:` line of `LEARNING.md`, with the ones that they replace.

The size is a signal to look, not a target: about 50 lines, and up to 1,000 for the coding standards, because only a
reviewer reads them. Beyond that, move parts to documents of their own, each with one line that says when to read it.

List the fixes merged since then (`git log`). A fix that left no check and no lesson goes to the `learn` skill.

## 2. Judge

Ask of each passage: **would the next agent do worse without it?** If not, it goes. Look for what is no longer true,
what another file or skill already says, what an agent does anyway, what a check now enforces, and what is only history.
Check a passage against the code before you call it false. A rule that helps stays, in fewer words or in a better place.

Two decision records that disagree go to the user. One that a later record replaced goes to the archive.

## 3. Agree

Show what goes, what moves and what gets shorter, with the evidence. Change nothing before the user says yes, and name
each rule that they gave in their own words.

## 4. Cut

Make the change in one pull request and run the project's checks. Write the date and the count of the decision records
on the `Pruned:` line (`docs/adr/=213`), and there too the size of a file that the user accepts as it is
(`AGENTS.md=62`). Report the lines before and after, and where each moved rule stands now.
