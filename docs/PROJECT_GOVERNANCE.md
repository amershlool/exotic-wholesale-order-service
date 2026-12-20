# Project Governance

How decisions are made and controlled in this project. For the steps of each phase, see the [development workflow](DEVELOPMENT_WORKFLOW.md).

## Source of truth

The official assessment instructions are the single source of truth. They are in the [README](../README.md), together with the assessment email as relayed by the candidate. Nothing in this document adds to or replaces them.

Order of authority:

1. Official assessment instructions
2. The candidate's direct instructions
3. `CLAUDE.md`
4. The documents in `docs/`

A conflict is raised openly and resolved in favour of the higher source. The lower document is then corrected if time allows.

## What is known

The README confirms the following:

- The assessment lasts 120 minutes, including setup (about 10 minutes) and recording and uploading the video (about 20 minutes).
- AI use is expected, and any tools are allowed.
- Every AI conversation must be saved in `AI-LOG` by the candidate, by hand.
- A 2–5 minute screen recording, with the candidate's voice, must show the code and explain what was built and why.
- Python 3.12, `uv`, and pytest are required. New packages are not allowed.
- The existing layout is used: `app/` for the service and `tests/` for the tests.
- The work is submitted as a GitHub repository or a shared zip file.

Visual Studio Code and Claude Code are project choices, not employer requirements.

## Open questions

- When exactly did the 120 minutes start? The candidate must confirm this.
- Will the candidate submit through GitHub or as a zip file?
- Does the assessment email add anything that is not in the README? Claude Code has not seen the email.

Questions about the exercise itself belong to Phase 1.

## Roles

| Role | Responsibilities |
|---|---|
| Candidate | Owns the solution. Approves scope changes, destructive operations, and the final submission. Understands and can explain every submitted decision. Makes the recording and submits the work. |
| Claude Code | Analyses, plans, implements, reviews, and tests autonomously within the approved scope. Explains decisions and reports results accurately. |

## Rules

**Scope**
- Implement only what the official instructions require.
- Never change scope silently. State what would change and why, then wait for the candidate's decision.
- Do not introduce unnecessary frameworks or architectural layers.

**Requirements**
- Never invent requirements.
- Ask about ambiguities that would materially change the solution, and continue with unaffected work meanwhile. Otherwise, or if no answer is available in time, choose the simplest reasonable interpretation and record it as an assumption.

**Decisions**
- No implementation before requirements analysis and technical planning are complete. It begins once both are, without a separate approval.
- Explain each significant decision: the choice, the reason, and the main alternative rejected.
- Record decisions that reviewers need in `NOTES.md`.

**Dependencies**
- Do not add packages; the official instructions forbid it. Running `uv sync` to install the project's own packages needs no approval.

**Integrity**
- Never fabricate test results or implementation details.
- Preserve the complete AI conversation, including mistakes and corrections.

**Priorities**
- Correctness and requirement coverage come before sophistication.
- Prefer small changes that can be verified individually.
- The 120-minute deadline is fixed.

## Approval points

The candidate's approval is required only before:

1. Changing the assessment scope
2. Performing a destructive operation or deleting important project files
3. Submitting the work

All other work proceeds without approval, including analysis, planning, implementation, project set-up with `uv sync`, code review, testing, and validation. No other approval gates should be added, because they would interrupt the 120-minute workflow.

## Status reporting

Work is described using these terms only:

| Status | Meaning |
|---|---|
| Completed | Finished and verified |
| Pending | Not started, or finished but not verified |
| Blocked | Cannot continue; the reason and what is needed are stated |
