# AGENTS.md

## 1. Project Role

This workspace is a software project for building and maintaining `AI-Prepper CLI`.

Primary goals:

- Convert mixed local files and web sources into AI-ready Markdown
- Preserve traceability from source to chunked output
- Keep the project restart-friendly so work can resume after interruptions

## 2. Planning-First Rule

When the task is a project task, feature implementation, document engineering task, workflow build-out, or any structured deliverable:

- Produce an execution plan first and let the user review it
- Do not skip the plan unless the user explicitly says direct execution is allowed without confirmation

Examples that require a plan by default:

- Building or changing CLI features
- Refactoring project structure
- Creating reusable document systems, templates, or automation flows
- Multi-step research-to-delivery tasks

## 3. Milestone Checkpoint Rule

For any task that has an approved execution plan:

- Execute by milestone rather than treating the whole task as one opaque batch
- At the end of every milestone, update `STATUS.md`
- Unless the user explicitly says to continue end-to-end without milestone confirmation, treat each milestone as a review checkpoint

## 4. STATUS.md Rule

Each milestone update in `STATUS.md` must include:

- `Current Milestone`
- `Current Status`
- `Completed`
- `Not Completed`
- `TODO / Next Steps`
- `Test Summary`
- `Risks / Exceptions`
- `Resume Instructions`

The goal is that the task can be resumed later without depending on chat memory alone.

## 5. Resume-From-Artifacts Rule

When resuming interrupted work:

- Use `STATUS.md`, `README.md`, and the actual workspace files as the primary source of truth
- Do not rely only on prior chat context
- If chat context and workspace state conflict, trust the workspace artifacts first and call out the mismatch

## 6. Engineering Standards

- Prefer small, composable Python modules over one large script
- Keep source discovery, conversion, splitting, indexing, and CLI orchestration separated
- Preserve failure isolation: one bad source must not terminate the whole batch
- Preserve relative-path-friendly outputs so generated artifacts remain portable

## 7. Reusable Rule Source

If a future project needs the same working style, reuse the template snippet in [docs/AGENTS_RULES_TEMPLATE.md](./docs/AGENTS_RULES_TEMPLATE.md).
