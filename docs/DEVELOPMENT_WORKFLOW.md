# Development Workflow

The eight phases are followed in order. Each has a goal, steps, and an exit condition that must be met before the next phase starts.

## Time plan

The assessment lasts exactly 120 minutes, including setup and submission. The final 20 minutes are reserved for recording the video and submitting.

| Phase | Work | Minutes | Elapsed at end | Remaining |
|---|---|---|---|---|
| 1 | Requirements Analysis | 12 | 0:12 | 1:48 |
| 2 | Technical Planning | 8 | 0:20 | 1:40 |
| 3 | Implementation | 45 | 1:05 | 0:55 |
| 4 | Code Review | 12 | 1:17 | 0:43 |
| 5 | Testing and Validation | 15 | 1:32 | 0:28 |
| 6–7 | Optimization and Final Review | 8 | 1:40 | 0:20 |
| 8 | Documentation and Submission (video and upload) | 20 | 2:00 | 0:00 |

Setup (about 10 minutes by the official estimate) runs alongside Phase 1.

This is a planning baseline. Adjust it in Phase 2, once the size of the task is known.

**Protect Phase 8:** its 20 minutes cover making and uploading the 2–5 minute recording, the candidate saving the conversation in `AI-LOG`, and submitting. All code changes and `NOTES.md` must be finished by 1:40.

## Approvals

Move from one phase to the next as soon as the exit condition is met, without waiting for approval. The only approval points are listed in [project governance](PROJECT_GOVERNANCE.md#approval-points).

### Tracking time

- Record the official start time as soon as the assessment begins.
- State elapsed and remaining time at every phase change.
- Use the real clock, not estimates.

### If work falls behind

1. Say so immediately, with the remaining time.
2. Finish the required behaviour first. Drop optional polish and optimization. Leaving out a requirement is a scope change and needs the candidate's approval.
3. Keep time for running the tests and preparing the submission.
4. Record anything incomplete in `NOTES.md`, with the reason.

## Phase 1: Requirements Analysis

**Goal:** understand exactly what is being asked.

1. Start the setup (`uv sync`, then `uv run pytest`) and read all the official instructions while it runs.
2. List the explicit requirements, constraints, inputs, outputs, and acceptance criteria. Number them so they can be traced later.
3. Identify edge cases.
4. List ambiguities. Ask about those that would materially change the solution, and continue with unaffected work meanwhile. Record an assumption for the rest.
5. Compare the instructions with this project's documents and report conflicts.

**Exit condition:** there is a numbered requirements list, and every ambiguity is answered or recorded as an assumption.

## Phase 2: Technical Planning

**Goal:** choose the simplest design that meets the requirements.

1. Propose the structure, main components, and data flow.
2. Choose tools based on the actual requirements. New packages are not allowed.
3. Explain the significant decisions and the alternatives rejected.
4. Outline how each requirement will be tested.
5. Adjust the time plan if needed.

**Exit condition:** the plan and its main decisions are stated clearly enough for the candidate to follow. Implementation then begins without waiting for approval.

## Phase 3: Implementation

**Goal:** build what is required, and nothing more.

1. Start with the core requirement and get it working from end to end.
2. Add the remaining requirements in small steps.
3. Run the code after each step to confirm that it works.
4. Explain significant decisions as they are made, and record them in `NOTES.md`.

**Exit condition:** every in-scope requirement is implemented.

## Phase 4: Code Review

**Goal:** find defects before formal testing.

1. Review the code using the checklist in the [engineering standards](ENGINEERING_STANDARDS.md#code-review-checklist).
2. Look for missed edge cases and failure scenarios.
3. Explain each finding and its correction.

**Exit condition:** defects are corrected, or recorded with a reason.

## Phase 5: Testing and Validation

**Goal:** show that the requirements are met.

1. Write tests from the numbered requirements.
2. Cover normal cases, edge cases, and error handling.
3. Run the tests and report the actual results.
4. Fix failures and run the tests again.

**Exit condition:** the tests have been run. They pass, or the remaining failures are reported openly.

## Phase 6: Performance Optimization

**Goal:** address real performance concerns only.

1. Consider the expected input size and the main operations.
2. Optimize only where it is justified.
3. Run the tests again after any change.

**Exit condition:** concerns are addressed, or it is stated that no optimization is needed.

## Phase 7: Final Review

**Goal:** confirm that the solution is complete.

1. Check every numbered requirement against the final code.
2. Look for incomplete work, regressions, and unintended files.
3. Run the solution using the README instructions.
4. Run the full test suite one last time.
5. Finish `NOTES.md`.
6. Confirm that the candidate can explain every part of the solution.

**Exit condition:** every requirement is confirmed, or listed as a known limitation.

## Phase 8: Documentation and Submission

**Goal:** submit a complete and accurate package.

1. Record and upload the video.
2. The candidate saves every AI conversation in `AI-LOG` by hand.
3. Follow the rest of the [submission guidelines](SUBMISSION_GUIDELINES.md).

**Exit condition:** every item on the submission checklist is verified and the candidate has approved the submission.

## Returning to an earlier phase

If a problem appears, go back to the phase where it belongs, fix it, and repeat the affected checks. For example, a misunderstood requirement goes back to Phase 1, and a code change made in Phase 7 needs the tests to be run again.
