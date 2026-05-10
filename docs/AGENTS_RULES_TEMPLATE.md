# Reusable AGENTS Rules Template

Copy the following section into a new project's `AGENTS.md` when you want the same planning and recovery workflow.

```md
## Planning-First Rule

When the task is a project task, feature implementation, document engineering task, workflow build-out, or any structured deliverable:

- Produce an execution plan first and let the user review it
- Do not skip the plan unless the user explicitly says direct execution is allowed without confirmation

## Milestone Checkpoint Rule

For any task that has an approved execution plan:

- Execute by milestone rather than treating the whole task as one opaque batch
- At the end of every milestone, update `STATUS.md`
- Unless the user explicitly says to continue end-to-end without milestone confirmation, treat each milestone as a review checkpoint

## STATUS.md Rule

Each milestone update in `STATUS.md` must include:

- `Current Milestone`
- `Current Status`
- `Completed`
- `Not Completed`
- `TODO / Next Steps`
- `Test Summary`
- `Risks / Exceptions`
- `Resume Instructions`

## Resume-From-Artifacts Rule

When resuming interrupted work:

- Use `STATUS.md`, `README.md`, and the actual workspace files as the primary source of truth
- Do not rely only on prior chat context
- If chat context and workspace state conflict, trust the workspace artifacts first and call out the mismatch
```
