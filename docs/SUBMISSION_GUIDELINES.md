# Submission Guidelines

What must be submitted and how to prepare it, based on the official [README](../README.md). The final 20 minutes of the assessment are reserved for the recording and submission.

**How to submit:** push the work to your own GitHub repository, or zip the folder and share a link to it. Paste that link and the video link in the submit form. Check that both links open for someone who is not signed in as you.

## Required artifacts

| Artifact | Status |
|---|---|
| Fixed service in `app/` | Pending |
| Data repair in `app/repair.py` | Pending |
| Tests for what was fixed | Pending |
| `NOTES.md`: changes, decisions and reasons, remaining concerns | Pending |
| `AI-LOG` folder, saved by the candidate by hand | Pending |
| Screen recording, 2–5 minutes, with the candidate's voice | Pending |

## AI conversation

The employer requires every conversation, saved in a folder called `AI-LOG`.

- **The candidate does this by hand.** Claude Code must not create the folder, write the log, or retell the conversation.
- Use the tool's own export, share, or download button, or select the conversation and paste it into a text file.
- Do not clear or delete any session used for this project.
- Keep a list of sessions if more than one is used, and include them all, including the preparation session.
- Do not edit the conversation to hide mistakes or corrections.
- Never paste passwords, keys, or unrelated personal information into the conversation, because it will be shared.
- Before the assessment starts, choose an export method and test it.
- After exporting, open the file and confirm that it includes both the first and last messages.

The final export can only be made when work has finished, so allow time for it.

## Screen recording

The length must be between 2 and 5 minutes. Aim for about 4 minutes to leave a margin.

The recording must demonstrate the candidate's actual understanding of the solution. It must show the final code and cover all of the following:

| Section | Approximate time |
|---|---|
| The problem and requirements, including what was wrong | 0:30 |
| The solution design and overall approach | 0:45 |
| The key implementation decisions and how the solution works, with a short demonstration | 1:30 |
| Testing performed and its actual results | 0:45 |
| The final outcome, including known limitations | 0:30 |

**Reminder:** use clear, simple English that you can comfortably explain. Short sentences in your own words are better than a memorized script. If you cannot explain a part simply, review it before recording.

Preparation:

- Base the explanation on the code actually implemented and the test results actually verified, not on assumptions.
- Use the step summaries from the AI conversation as speaking notes.
- Test the screen recorder and microphone before the assessment starts.
- Close unrelated windows and turn off notifications.
- Increase the editor's font size so the code is readable.
- Explain the reasons for decisions, not only what the code does.
- Show only results that were actually produced.
- Play the recording back to check the sound, picture, and length.

## Final checklist

**Solution**
- [ ] Every official requirement is met or listed as a known limitation
- [ ] The service, the repair, and the tests run with the README commands
- [ ] The repair is safe to run twice
- [ ] The full test suite was run after the last code change, and the results are reported accurately
- [ ] There is no debug code, secret, or unintended file

**Documentation**
- [ ] `NOTES.md` covers the changes, decisions and reasons, remaining concerns, and anything left out
- [ ] The official README is unchanged, and no packages were added

**Artifacts**
- [ ] The candidate has saved every AI conversation in `AI-LOG` and checked it
- [ ] The recording is 2–5 minutes long and has been played back
- [ ] Both links open for someone who is not signed in as the candidate

**Submission**
- [ ] The candidate can explain every implementation decision
- [ ] The package was opened and checked before sending
- [ ] The candidate has approved the submission
- [ ] The work was submitted within the 120-minute limit, and receipt was confirmed if possible
