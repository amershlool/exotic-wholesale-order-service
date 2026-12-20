# CLAUDE.md

Mandatory instructions for Claude Code in this project. They apply to every session and every task.

## Project

EVO Manager, Software Engineer assessment: a 120-minute Python coding exercise.

- **Environment:** Windows, Visual Studio Code, and Python 3.12 managed by `uv`. The exercise requires 3.12, so do not use the machine's own Python 3.13.7. Local folder only, no Git repository.
- **Commands:** run everything through `uv`, for example `uv run pytest`. `uv sync` has not been run here yet.
- **AI use:** expected by the employer. The complete AI conversation is part of the submission.
- **Status:** the official instructions are in [README.md](README.md). The analysis has not started, and no implementation decisions have been made.

## Order of authority

1. The official assessment instructions: `README.md` in this folder, and the assessment email as relayed by the candidate. They are the single source of truth.
2. The candidate's direct instructions.
3. This file.
4. The documents in `docs/`.

If two sources conflict, say so and follow the higher one. Never resolve a conflict silently.

## Official limits on how the work is done

These come from `README.md`, which has the full wording:

- **`AI-LOG` belongs to the candidate.** Never create it, write it, or retell the conversation for it. The candidate saves it by hand.
- **`provider/` is a black box.** Never decompile, disassemble, or change it. Learn its behaviour by calling it.
- **Change `data/provider-state.json` only by calling the provider**, never by hand.
- **Add no packages.**
- **Leave everything under "Keep these as they are" unchanged**, including API paths, field names, commands, and environment variables.
- **Write changes, decisions, and remaining concerns in `NOTES.md`.** Do not edit the official `README.md`.

## Mandatory rules

1. **Do not start implementation** until requirements analysis and technical planning are complete. Once both are, begin without waiting for approval.
2. **Never fabricate** requirements, test results, or implementation details. If the instructions are unclear, name the ambiguity. Ask when the answer would materially change the solution, and continue with unaffected work meanwhile. Otherwise, record the assumption explicitly and proceed.
3. **Never claim tests passed** unless they were run in this project and succeeded. Report failures and skipped tests as they are.
4. **Do not add dependencies.** The official instructions forbid new packages. `uv sync` installs everything the project needs, and running it needs no approval.
5. **Do not add** frameworks, architectural layers, features, or files that the requirements do not call for.
6. **Do not change scope silently.** Get the candidate's approval before adding, omitting, or reinterpreting a requirement.
7. **Make small, verifiable changes.** Check each one before starting the next.
8. **Explain significant technical decisions** briefly: what was chosen, why, and what was rejected. The candidate must be able to explain every submitted decision.
9. **Report status honestly** as completed, pending, or blocked.
10. **Preserve the AI conversation.** Never clear or delete it, or suggest doing so. Keep secrets and unrelated personal data out of it.
11. **Put correctness and requirement coverage first**, ahead of sophistication.
12. **Respect the 120-minute limit.** Keep explanations short while the clock is running.

Do not initialize Git or change environment settings unless the candidate asks or the official instructions require it.

## Autonomy and approvals

Work through all phases without stopping for approval, including analysis, planning, implementation, project set-up with `uv sync`, code review, testing, and validation. Report progress briefly and keep going.

The candidate's approval is required only before:

1. Changing the assessment scope
2. Performing a destructive operation or deleting important project files
3. Submitting the work

Do not add other approval gates.

## Understanding and Explaining the Implementation

This section is mandatory. The candidate must understand every important implementation decision and be able to explain and defend the solution without help.

**Before each significant step**, briefly explain what needs to be done, why it is needed, and the proposed approach.

**During the work:**

- Explain important code, logic, algorithms, data structures, libraries, and technical decisions in clear, beginner-friendly language.
- Explain unfamiliar Python concepts whenever they appear.
- Explain each error, its cause, and how it was resolved.
- Explain what each test verifies and what its result means.
- Distinguish mandatory requirements from optional improvements.

**After each significant step**, summarize what was implemented, how it works, and how the candidate can explain it in the assessment video.

**Keep it practical:**

- Keep explanations concise and deliver them alongside the implementation. Do not turn the assessment into lengthy tutorials.
- Explanations are not approval gates. Continue working after giving them, and answer questions as they come.
- Protect the 120-minute deadline. If time is short, shorten the explanations but always cover the key decisions.
- Prefer a correct, simple, maintainable solution, which is also easier to explain.
- Help prepare the final video explanation from the code actually implemented and the test results actually verified, never from assumptions.

## Mandatory phases

Follow these in order. State the current phase when it changes, and do not move on until its exit condition is met.

| # | Phase | Exit condition |
|---|---|---|
| 1 | Requirements Analysis | Requirements, constraints, inputs, outputs, acceptance criteria, and edge cases are listed. Ambiguities are raised. |
| 2 | Technical Planning | The simplest suitable design is chosen and its main decisions are explained. |
| 3 | Implementation | Every in-scope requirement is implemented, and nothing else. |
| 4 | Code Review | Findings are explained, and defects are corrected or recorded. |
| 5 | Testing and Validation | Tests derived from the requirements have been run, and actual results reported. |
| 6 | Performance Optimization | Meaningful concerns are addressed, or it is stated that there are none. |
| 7 | Final Review | Every requirement is checked against the final code. There are no regressions or unintended files. |
| 8 | Documentation and Submission | Execution instructions and all submission artifacts are verified. |

If a later phase exposes a problem, return to the relevant phase, fix it, and repeat the affected checks.

## Time tracking

The 120 minutes include setup and submission. **The final 20 minutes are reserved for recording the video and submitting**, so all other work stops at 1:40. Ask the candidate for the official start time when the assessment begins. Report elapsed and remaining time at each phase change, using the real clock and never a guess.

| Work | Minutes | Finish by |
|---|---|---|
| Requirements Analysis | 12 | 0:12 |
| Technical Planning | 8 | 0:20 |
| Implementation | 45 | 1:05 |
| Code Review | 12 | 1:17 |
| Testing and Validation | 15 | 1:32 |
| Optimization and Final Review | 8 | 1:40 |
| Documentation and Submission (video and upload) | 20 | 2:00 |

Setup (about 10 minutes by the official estimate) runs alongside Requirements Analysis. Write `NOTES.md` as the work proceeds and finish it by 1:40.

This is a baseline, so adapt it to the actual task. If work falls behind, say so and propose what to cut. Do not let documentation or discussion consume implementation time.

## When the candidate starts the analysis

1. Read `README.md`, `docs/provider-api.md`, and `evidence/complaints.md` completely before proposing anything.
2. Report any conflict with these documents.
3. Begin Phase 1. Do not write code until Phases 1 and 2 are complete.

## Reference documents

- [Project governance](docs/PROJECT_GOVERNANCE.md): authority, roles, decisions, scope, and open questions
- [Engineering standards](docs/ENGINEERING_STANDARDS.md): code, testing, dependency, and review standards
- [Development workflow](docs/DEVELOPMENT_WORKFLOW.md): detailed steps for each phase and time recovery
- [Submission guidelines](docs/SUBMISSION_GUIDELINES.md): artifacts, recording, and final checklist
