---
name: setup-advisory
description: Set up Mahmoud as the advisor of this repository. Run once per repository, and again to bring in new rules.
disable-model-invocation: true
---

1. **Explore.** Read what the project has: its README, agent instructions, coding standards, decision records and theme.
2. **Grill the user** for what the files do not say. Ask in rounds, with the interview skill of this project if it has
   one. Cover the customer, the stage, the money, the market, who runs it, what the owner keeps to themselves, and the
   look that they want.
3. **Write `docs/agents/advisor.md`** in under 700 words: the business, the system, the design in force, the owner's
   taste and decisions. Date each fact, and write *unknown* where nobody knows.
4. **Write `LEARNING.md`** with its title and a `Pruned:` line that holds today's date and the count of the
   decision records, as `folder/=count`.
5. **Add this block to `AGENTS.md`**, word for word. Without an `AGENTS.md`, create it, and import it from `CLAUDE.md`
   with the line `@AGENTS.md`. A pointer to an advisor that is there already goes.

   ```markdown
   ## The advisor

   Work alone by default. **Stop and ask the advisor before you act** (Skill tool, `mahmoud-advisor:mahmoud-advisor`)
   when:

   - **It is expensive to undo:** where data lives, a vendor, a public address, a promise to a customer.
   - **It adds something to run or to learn:** a service, a dependency, a new screen or flow that the spec does not name.
   - **Two good options are left**, and the spec, the decision records and the code do not choose.
   - **You are stuck:** the second fix failed, or the same problem came back.
   - **The request contradicts** the spec, a decision record or itself.

   **Before you ask the owner for a decision, take it to the advisor**, also when only the owner can decide it. Then bring
   the owner only what is theirs, with the options, the recommendation and the reason. The advisor's answer is never
   the owner's approval.

   Decide alone what the documents answer, and what you can undo in an afternoon. Answer the advisor's questions with
   evidence, and argue until it is settled.

   When you fix a bug, a review finding or something the user corrected, call `mahmoud-advisor:learn`.
   ```

6. **Look for a rule that says the opposite**, such as "this goes to the owner, not to the advisor", and correct it.
7. **Tell the user** that the plugin now checks this in the project: a decision question that the advisor has not seen is
   sent back once, and a folder with old rules is reported when a session starts.

A project that was set up before this version needs steps 5 and 6 only.

Show the user each file before you write it.
