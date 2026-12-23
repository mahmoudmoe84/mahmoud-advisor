---
name: setup-advisor
description: Prepare this project for mahmoud-advisor, learn and prune. Run once per project.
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
5. **Point to them** from the project's agent instructions, one line each. Add this one: "When you fix a bug, a
   review finding or something the user corrected, call the `learn` skill."

Show the user each file before you write it.
