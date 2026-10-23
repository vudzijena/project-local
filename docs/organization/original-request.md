# Original organization-research request — preserved source

Historical reference only. The text below copies the user-supplied attachment
for the original organization audit. It does not restart that task or override
current authorization. See [provenance and current guidance](README.md).

---

I need you to perform an evidence-based audit and research task before making any changes to Project Local.

This task comes directly from my project advisor. The purpose is to determine how the Codex project should be organised so Project Local can continue growing without losing direction, mixing responsibilities, relying on very long chats, or leaving important areas of work uncovered.

CURRENT KNOWN STATE

Project Local is my Master's Individual Project.

The existing Codex organisation currently includes at least:

- MASTER — overall project coordination
- Candidate A — AnythingLLM architecture/technology evaluation; CLOSED
- Candidate B — Goose architecture/technology evaluation; setup started but evaluation PAUSED

Candidate C has been discussed but has not started.

Do not assume this existing organisation is correct or complete.

IMPORTANT: Candidates A/B/C are architecture/technology alternatives being evaluated. They are not the same thing as the responsibilities or layers of the final Project Local system.

YOUR TASK

First investigate. Do not immediately propose a list of chats and do not restructure the project yet.

1. FIND AND AUDIT THE ACTUAL PROJECT

Locate and inspect, where accessible:

- the Project Local Git repository and its current structure
- README and repository instructions
- original Discovery documentation
- original Design documentation and Blue Audit/revisions
- architecture/comparison documentation
- requirements
- evidence and progress records
- fixtures/test material
- configuration documentation
- any AGENTS.md, project instructions, skills, prompts or other persistent Codex instructions
- existing MASTER, Candidate A and Candidate B chats/threads if Codex actually has a supported way to inspect them

Do not claim to have inspected something you cannot access.

If existing Codex chats cannot be directly inspected from this chat, explicitly say so and identify the safest practical way to audit their relevant content without pretending you have access.

Preserve the distinction between:
(a) what exists in the repository,
(b) what exists only in chat history,
(c) what is documented as a project decision,
(d) what is still experimental or undecided.

2. RECONSTRUCT THE REAL PROJECT NEEDS

From the actual Project Local material, identify the responsibilities and work areas the project needs to manage.

Do NOT begin with a predetermined chat list.

Development, testing and research are only examples. Investigate what else is required, including responsibilities we may not have thought to ask about.

Look for gaps, overlapping responsibilities, missing ownership, context-contamination risks, duplicated work, undocumented decisions, stale assumptions and places where one chat is being asked to do too many unrelated things.

Distinguish clearly between:

- system architecture/responsibilities of Project Local itself
- architecture/technology experiments such as Candidates A/B/C
- development-process/work-management responsibilities
- research responsibilities
- evidence/testing/evaluation responsibilities
- durable project records

Do not turn architecture candidates into system layers.

3. RESEARCH CURRENT CODEX CAPABILITIES AND PRACTICES

Use relevant available research capabilities and skills.

Prefer current official OpenAI/Codex documentation for claims about Codex itself. Use additional high-quality engineering sources where useful.

Investigate current capabilities and recommended practices relevant to this project, including where applicable:

- projects and threads/chats
- repository-scoped instructions such as AGENTS.md
- skills and when they should or should not be used
- Goals or other persistent task mechanisms
- context management
- fresh chats, forks or separate work tracks
- worktrees/parallel work if relevant
- durable plans, decisions, progress and evidence stored outside chat history
- handoffs between bounded work areas
- preventing scope drift and conflicting instructions
- keeping prompts/instructions maintainable rather than excessively large
- verification and evidence requirements
- security/privacy considerations for project context and credentials

Do not assume a feature exists because it sounds useful.

For every important Codex capability that affects the proposed organisation, distinguish:

- verified current capability
- recommendation/convention
- inference
- not verified

Record sources for externally researched claims.

4. DETERMINE THE ORGANISATIONAL MODEL

Only after completing the audit and research, determine what foundational chats/work tracks Project Local actually needs.

For each proposed foundational chat/work track, define at minimum:

- purpose/goal
- responsibilities
- required inputs/context
- what it owns
- what it may do
- what it must NOT do
- outputs/artifacts it must maintain
- which other work tracks it interacts with
- escalation/handoff rules
- completion or closure conditions where applicable

Keep MASTER/coordinator responsibilities separate from specialist work.

Avoid creating unnecessary chats merely for symmetry. The number of chats should follow from the actual responsibilities and evidence.

Also determine:

- when an existing chat should continue
- when it should be compacted or handed off
- when a fresh chat should be created
- when a completely new work track is justified
- how a new chat reconstructs context without depending on the old chat's memory

5. EXTERNALISE PROJECT MEMORY

Design a practical way for important project state to live outside chat history.

Determine what durable repository artifacts are needed for things such as:

- goals/scope
- requirements
- architecture decisions
- plans
- current status
- progress/work log
- experiment/evaluation evidence
- unresolved questions
- handoffs
- risks/issues
- verification results

Do not create files simply because a generic template recommends them. Reuse and extend existing Project Local repository files where appropriate.

The repository should become the durable source of project truth where practical, while chats remain bounded working contexts.

6. FINAL DELIVERABLE

After the audit and research are complete, produce ONE complete bootstrap/setup prompt that I can use to establish the necessary foundational Project Local Codex chats/work tracks from the beginning.

That final prompt must be based on the actual audit and research, not a generic software-project template.

It must explain:

- which foundational chats/work tracks to establish and why
- the scope and boundaries of each
- how they work together
- what durable repository records they read and maintain
- how decisions, evidence and progress remain available outside chat history
- how work is handed off
- how scope drift is detected
- when fresh chats should be created
- when new work tracks should be created
- how closed/paused work such as Candidate A/B is treated
- how future Codex capabilities or project changes should be incorporated without silently changing established project decisions

Also include a short section titled:

UNVERIFIED / NEEDS USER INPUT

List anything you could not inspect, access or verify. Do not fill those gaps with assumptions.

CONSTRAINTS

- Do not modify project files during this investigation unless I explicitly approve it.
- Do not resume Candidate B.
- Do not start Candidate C.
- Do not select the final Project Local architecture.
- Do not rewrite historical evidence.
- Do not expose or inspect secrets, API keys, credentials or sensitive runtime state.
- Do not treat chat history as the only source of project truth.
- Do not assume existing MASTER/A/B organisation is correct.
- Do not create the new foundational chats yet.
- Separate facts, recommendations and assumptions.
- If evidence conflicts, report the conflict rather than silently resolving it.
- If an important source is inaccessible, stop short of claiming a complete audit and tell me exactly what is needed.

Start with the audit and evidence inventory. Before recommending the final organisation, show me what you found, what you could access, what you could not access, and the major organisational risks you identified.
