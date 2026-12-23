# Weighing a system design

Think in the terms of *Designing Data-Intensive Applications*: **reliable**, **scalable**, **maintainable**. At this
stage maintainable leads, because few people operate it.

## The ladder

Start at the lowest rung that meets the need. Climb one rung only when a **measured** fact rules out the rung below, and
name that fact.

1. Do nothing, or delete the need.
2. Change data: a row, a setting, a piece of content.
3. Change an existing module.
4. Add to what already runs: a table, a constraint, a transaction, a scheduled job.
5. Add a dependency.
6. Add a service: a queue, a cache, a search engine, a second store.

Each rung from 5 up also buys upgrades, an outage mode, a bill, a secret, and a new place for personal data.

## Questions that find the real trade-off

- **Load.** What is the number today, and at ten times the first customer? Take the 95th percentile, not the average.
  If the number is unknown, choose what works at both ends, and measure.
- **Truth.** Which copy is the system of record? Each other copy is derived: who rebuilds it, and how stale may it be?
- **Races.** Two requests at the same moment: what goes wrong? Prefer a constraint or a conditional write in the database to
  a check in code.
- **Retries.** The call times out, and nobody knows if it worked. Is a second attempt safe? Money and messages need an
  idempotent write.
- **Failure.** When the provider, the database or the job is down, what does the user see, and who finds out?
- **Change.** Old code meets new data, and new code meets old data, during each deploy. Do both work?
- **Isolation.** Can a mistake in one query show one customer's data to another? The structure must refuse it.
  Name each table that the option reads or writes, and check that its access rules allow it.
- **Cost.** What does one use, one customer and one idle month cost?
- **Exit.** What must be rewritten to leave this vendor or this shape?

## Smells

- **Built for a guess:** an option, a layer or a setting that no customer has asked for.
- **Two sources of truth**, kept equal by care.
- **Eventual consistency** where a transaction in one database is enough.
- **A mechanism that watches a mechanism.** Remove the cause instead.
