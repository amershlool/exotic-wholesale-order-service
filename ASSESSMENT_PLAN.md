# Assessment plan: order service

The single place for phases, gates, progress and test tracking. Findings, causes and decisions are in [NOTES.md](NOTES.md). The specification is [README.md](README.md), and it wins over this file.

**Status values:** NOT STARTED, IN PROGRESS, BLOCKED, PASSED, FAILED. Nothing is PASSED without evidence recorded here.

**ID prefixes:** FR functional, BR business rule, TR technical, RS restriction, TS testing, DR data repair, DC documentation, SB submission, OP optional, CD candidate's own instruction, C complaint, B additional confirmed bug, S suspected, E edge case, O optional improvement, T test, Q question.

## 1. Dashboard

| Phase | Gates | Work time | Status |
|---|---|---|---|
| P1 Requirements verification and issue classification | G1 | done | PASSED |
| P2 Environment set-up and baseline | G2 | 3 min | PASSED |
| P3 Technical investigation and design | G3 | 2 min | PASSED |
| P4 Fix the seven complaints | G4, G5, G6, G7, G8 | 23 min | PASSED |
| P5 Fix additional confirmed bugs | G9, G10, G11 | 9 min | PASSED |
| P6 Regression and integration testing | G12 | 3 min | PASSED |
| P7 Historical data reconciliation and repair | G13, G14, G15 | 12 min | PASSED |
| P8 Full-system testing and final validation | G16 | 3 min | PASSED |
| P9 Documentation and submission | G17, G18 | 3 + 20 min | IN PROGRESS (G17 passed; G18 is the candidate's) |

**Next action:** the candidate records the video, saves `AI-LOG` and submits (G18, checklist in section 11).

### Time

The official start time is **not confirmed** (Q-01). The earliest project timestamp is 17:08 and the first message of this session was about 17:19, both on 20 December 2026, machine clock. The plan uses 17:08 because it is the safer assumption.

| Milestone | If started 17:08 | If started 17:19 |
|---|---|---|
| Work resumes after plan review (target) | 17:50 (0:42) | 17:50 (0:31) |
| All code, repair and notes finished (1:40) | 18:48 | 18:59 |
| Submitted (2:00) | 19:08 | 19:19 |

The gates need 58 minutes, which just fits the earlier start. The later start leaves 11 minutes spare. Every minute of review after 17:50 comes out of that.

**If time runs short, cut in this order:** O-items; S-03; extra edge-case tests; S-01 and S-02 beyond a status check. **Never cut:** G4, G5, G6, G13, G14, G15, G17, G18. Anything cut is listed in `NOTES.md`.

## 2. Requirements register

Sources are sections of `README.md` unless stated. Priority: P0 = money, order integrity or mandatory deliverable; P1 = required; P2 = optional. PASSED means proven by the gate's tests. The three FAILED requirements are met by the service for every new order. They are not fully met for 218 old orders, whose bills stay 1 to 4 cents below the total on purpose.

### Functional, business and technical

| ID | Requirement | Source | Pri | Issues / gates | Verification | Acceptance criteria | Status |
|---|---|---|---|---|---|---|---|
| FR-01 | Fix the service so none of the complaints can happen again; every listed complaint is resolved | Your task 1 | P0 | C-01 to C-07 / G4 to G8, G17 | Regression test per complaint | Each complaint has a passing test and repaired data. **In part: 218 old bills stay up to 4 cents below the total, by the candidate's decision (Q-02)** | FAILED |
| BR-01 | One customer plus one `request_id` is one purchase: one order, paid once, however often it arrives | Orders | P0 | C-01, C-02, B-01 / G5, G10 | T-05 to T-10, T-21 | At most one live provider order per purchase in every timeout pattern | PASSED |
| BR-02 | A repeated request returns the same order with 200 instead of 201 | Orders | P1 | C-01 / G5 | Existing test, T-07 | Same `order_id`, status 200 | PASSED |
| BR-03 | Two customers with the same `request_id` are two purchases | Orders | P0 | E-03 / G5 | Existing test, T-10 | Two orders, two provider references | PASSED |
| BR-04 | Same customer and `request_id` with a different cart gets 409 | Orders | P1 | B-02 / G11 | T-22 | 409; original order and provider unchanged | PASSED |
| BR-05 | A quantity is between 1 and 1,000 | Orders | P1 | B-03 / G11 | T-23 | 1 and 1,000 accepted; 0 and 1,001 refused, also when split over lines | PASSED |
| BR-06 | A product listed twice is one line with quantities added | Orders | P1 | B-03 / G11 | Existing test, T-22, T-23 | One merged line in price and order | PASSED |
| BR-07 | One provider order per order, same items, billed the order's total in cents | Orders | P0 | C-01, C-03 / G4, G5 | T-04, T-05 | Provider items and cents equal ours. **In part: 218 old bills stay up to 4 cents below the total, by the candidate's decision (Q-02)** | FAILED |
| BR-08 | Every confirmed order has exactly one live provider order, and the reverse | Orders | P0 | C-01, C-02, B-01 / G5, G10, G14, G15 | T-05 to T-10, T-29, reconciliation | One-to-one match both ways | PASSED |
| BR-09 | `charged` is what the provider has billed | Orders | P0 | B-05 / G5, G9, G14 | T-04, T-18, T-29 | `charged` equals provider cents / 100 for every order | PASSED |
| BR-10 | Nobody ends up having paid more than their orders cost | Orders | P0 | C-01 to C-04 / G4, G5, G14 | T-29, per-customer check | Billed ≤ order cost for every customer | PASSED |
| BR-11 | Cancelling cancels at the provider and gives the money back | Orders | P0 | S-01 / G9 | Existing tests, T-18, T-19 | Provider cancelled, billed 0, stock back | PASSED |
| BR-12 | Orders are never deleted; one that should not exist is cancelled | Orders | P0 | B-01 / G14 | T-29 | Row count unchanged by the repair | PASSED |
| BR-13 | No stock at the provider: refuse with 409 | Orders | P1 | C-05 / G6 | Existing test, T-11 | 409, no order saved | PASSED |
| BR-14 | Nothing stays reserved for a refused order | Orders | P0 | C-05, E-04 / G6 | T-11, T-12 | `list_holds()` empty, stock unchanged | PASSED |
| BR-15 | Provider unreachable: up to 3 tries for one request, then 503 | Orders | P1 | C-02 / G5 | T-08 | Never more than 3 `create_order` calls; then 503 | PASSED |
| BR-16 | If asked to wait, do not call again until the wait is over | Orders | P0 | C-06 / G7 | T-13 to T-16 | No "too early" entry in `provider.calls()` | PASSED |
| BR-17 | Wait of 2 seconds or less: wait, then carry on | Orders | P1 | C-06 / G7 | T-13, T-15 | 201 after the wait | PASSED |
| BR-18 | Longer wait: 503 at once, `Retry-After` in whole seconds rounded up | Orders | P1 | C-06 / G7 | T-14, T-15 | 503 without delay; 2.1 seconds gives 3 | PASSED |
| BR-19 | Shop credit never exceeds 25.00; credit that would exceed it gets 409 | Shop credit | P1 | B-04 / G11 | T-24 | 25.00 accepted; 25.01 refused and nothing saved | PASSED |
| BR-20 | The products, prices and deals stay as they are | Prices; Keep these as they are | P0 | C-03, C-04 / G4 | Catalogue compared with README; file unchanged | `app/catalog.py` unchanged | PASSED |
| BR-21 | Percent off: per unit, half a cent rounds up, then multiplied | Prices | P0 | C-03 / G4 | T-01 | Green tea: 4.01 for one, 12.03 for three | PASSED |
| BR-22 | Teaspoons: each full set of three costs 3.00, the rest normal price | Prices | P1 | G4 | Existing tests | Four cost 4.20 | PASSED |
| BR-23 | Mugs: one free per three across sizes, the cheapest ones free | Prices | P0 | C-04 / G4 | T-02, T-03 | Six: two free; five: one free; cheapest free across lines | PASSED |
| BR-24 | `unit_price` is the table price; `line_total` after deals; total is the sum; whole cents | Prices | P0 | C-03 / G4 | T-01 to T-04 | No fractional cents; total equals sum of lines | PASSED |
| BR-25 | These prices also apply to orders already in the database | Prices | P0 | C-03, C-04 / G14 | T-29 | All old orders recalculated, also cancelled ones | PASSED |
| BR-26 | Daily report: confirmed orders placed that date; `orders`, `revenue`, `units_sold` | The daily report | P1 | C-07 / G8 | T-17 | Cancelled orders absent from all three values | PASSED |
| TR-01 | API paths and field names unchanged; money is a number like 19.99 | Keep these as they are | P0 | All / G12, G16 | Compare the API's OpenAPI paths and response fields with the original | No difference | PASSED |
| TR-02 | `uv run uvicorn app.main:app` starts on an empty and an existing database | Keep these as they are | P0 | G16 | Start it on both, on copies | Both answer requests | PASSED |
| TR-03 | `uv run python -m app.repair` runs the repair | Keep these as they are; Running it | P0 | G14, G15 | Run the exact command | Exit code 0 | PASSED |
| TR-04 | `ORDERS_DB`, `PROVIDER_STATE`, `SERVICE_LOG` keep working, with `data/` as default | Keep these as they are; The repair | P0 | G14 | Run with the variables pointing to copies | Only the named files change | PASSED |
| TR-05 | Python 3.12, installed and run through `uv` | Get it running | P0 | G2 | `uv sync`, `uv run pytest` in the project | Baseline shows `27 passed` | PASSED |
| TR-06 | Works with the employer's own copy of the same provider | Keep these as they are | P0 | G5, G12 | Only public provider calls used; `provider/` unchanged | Checksum equal | PASSED |

### Restrictions, testing, repair, documentation and submission

| ID | Requirement | Source | Pri | Issues / gates | Verification | Acceptance criteria | Status |
|---|---|---|---|---|---|---|---|
| RS-01 | `provider/` is a black box: no decompiling, disassembling or changes | What you have | P0 | All gates, G17 | Checksum | Unchanged from start | PASSED |
| RS-02 | Change `data/provider-state.json` only by calling the provider | What you have | P0 | G13 to G15 | Code review; provider loads the file | No direct write in our code | PASSED |
| RS-03 | No new packages | Keep these as they are | P0 | All gates, G17 | Checksum of `pyproject.toml`, `uv.lock` | Unchanged from start | PASSED |
| RS-04 | Where the provider's documentation and the provider disagree, the provider is right | What you have | P1 | G3, G5 to G7 | Findings list in `NOTES.md` | Design follows observed behaviour | PASSED |
| RS-05 | `AI-LOG` is made by the candidate by hand; the AI does not write or retell it | AI-LOG | P0 | G18 | Candidate confirms | Not created by Claude | IN PROGRESS |
| TS-01 | Add tests for what is fixed | Your task 3 | P0 | G4 to G12, G14 | `uv run pytest` | Every fixed issue has a test that failed before the fix | PASSED |
| TS-02 | Tests never touch `data/` | If you're new to Python | P0 | G12 | Checksums of `data/` around a test run | Unchanged | PASSED |
| DR-01 | Put right what is already wrong, in `app/repair.py`, for every order with the same problem | Your task 2 | P0 | C-01 to C-05, B-01, B-05 / G13 to G15 | T-25 to T-30, reconciliation | All checks in section 7 hold. **In part: 218 old bills stay up to 4 cents below the total, by the candidate's decision (Q-02)** | FAILED |
| DR-02 | The repair works on the files named by the three variables | The repair | P0 | G14 | As TR-04 | As TR-04 | PASSED |
| DR-03 | Safe to run twice | The repair | P0 | G14, G15 | T-30, T-31 | Second run changes no order, bill or hold | PASSED |
| DR-04 | Must work on a second week with the same problems in other orders; no fixed order numbers | The repair | P0 | G14 | T-25 to T-29 build their own data; search the code for numbers | No order numbers or names in the code | PASSED |
| DR-05 | The service starts on the repaired data and is usable | The repair | P0 | G16 | Order, repeat, cancel and report on a repaired copy | All answer correctly | PASSED |
| DC-01 | `NOTES.md`: what changed, decisions and why, remaining worries | Your task 4 | P0 | Every gate, G17 | Review against README | All three parts present and accurate | PASSED |
| DC-02 | Anything done to customers' orders or payments is justified | Your task | P0 | G13 to G15 | Decisions section in `NOTES.md` | Each kind of money change has a reason | PASSED |
| DC-03 | State what was left undone and why | Your task | P1 | G17 | Review | Every unfinished item listed | PASSED |
| SB-01 | Save every AI conversation in `AI-LOG`, complete, by hand | AI-LOG | P0 | G18 | Candidate checks first and last messages | Folder complete | NOT STARTED |
| SB-02 | Video of 2 to 5 minutes with the candidate's voice: final code, what was wrong and changed, decisions and why | The video | P0 | G18 | Play it back | Length and all three contents present | NOT STARTED |
| SB-03 | Submit a GitHub repository or shared zip link, plus the video link, in the form | How to submit | P0 | G18 | Open both links signed out | Both open | NOT STARTED |
| SB-04 | Finish within 2 hours, video included | Your task | P0 | All gates | Clock | Submitted before 2:00 | IN PROGRESS |
| SB-05 | The candidate can explain the solution on a call | Your task | P0 | Every gate | Short explanation after each gate | Candidate confirms | IN PROGRESS |
| OP-01 | Make creation safe when two identical requests arrive at the same moment | If you have time | P2 | B-01 / G10 | T-21 | One order, one bill | PASSED |

### The candidate's own instructions (not from the README)

| ID | Instruction | Gates | Status |
|---|---|---|---|
| CD-01 | Verified backup, itemized plan, exact impact and scratch tests before original data is touched | G13, G14, G15 | PASSED |
| CD-02 | No automatic charge for underpayments unless the official requirements are shown to authorize it (Q-02) | G14, G15 | PASSED |
| CD-03 | Every gate updates this file and `NOTES.md` | All | IN PROGRESS |
| CD-04 | Do not edit the official `README.md`; preserve the assessment files (also in `CLAUDE.md`) | All, G17 | PASSED |
| CD-05 | No implementation, repair, reset or provider mutation until this plan is reviewed | G1 | PASSED |

## 3. Issue register

Evidence comes from the scratch-copy analysis: reading `orders.db`, `provider-state.json` and `service.log`, and calling the sandbox and the API with an empty in-memory provider. **Status now:** the service part of C-01 to C-07, B-01 to B-05 and S-01 to S-06 is PASSED, with the edge cases. The data part is PASSED for C-01, C-02, C-04, C-05 and B-01. It is also PASSED for B-05. For C-03 our records are PASSED, and the bills of 218 old orders are FAILED on purpose (Q-02). O-01 is partly covered (see deviations); O-02 and O-03 are NOT STARTED and not planned.

### 3.1 The seven complaints (confirmed bugs)

**C-01 Charged twice for one order** (complaint 1, order 1209)
- **Evidence:** one timeout then success returned 201 and left two live, billed provider orders. In the data, 32 requests that succeeded left extra billed copies.
- **Root cause:** [provider_client.py:28](app/provider_client.py:28) makes a new reference per attempt, and a timeout is treated as "not processed". The provider may have processed it: of 84 logged timeouts, 54 created an order and 30 did not.
- **Severity:** critical. Customers pay more than once, and stock is taken twice.
- **Files:** `app/provider_client.py`, `app/orders.py`. **Requirements:** BR-01, BR-07, BR-08, BR-10. **Gate:** G5.
- **Fix:** one fixed reference per purchase, made from customer and `request_id`. After a timeout, look the reference up: use the order if found, otherwise resend with the same reference.
- **Tests:** T-05, T-06, T-09, T-10. **Dependencies and risks:** needs G4 for the right amount; E-01, E-02.

**C-02 "It said the order failed"** (complaint 2, order 1126)
- **Evidence:** three timeouts returned 503 with three live, billed orders; buying again made a fourth. In the data, 11 failed requests left billed orders. In 4 cases the purchase later became an order; in 7 it never did.
- **Root cause:** as C-01, and nothing checks the provider before answering 503.
- **Severity:** critical. Customers are billed for an order they were told does not exist.
- **Files:** as C-01. **Requirements:** BR-01, BR-02, BR-08, BR-10, BR-15. **Gate:** G5.
- **Fix:** look up after the last attempt as well; a later retry uses the same reference, so it finds the earlier order.
- **Tests:** T-07, T-08. **Dependencies and risks:** as C-01.

**C-03 Totals that do not match the price list** (complaint 3, orders 1017 and 1267)
- **Evidence:** four coffees cost 24.82 instead of 24.84; a 19.99 kettle is billed 19.98. In the data, 189 orders have a total 1 to 4 cents too low. 33 more have the right total but the wrong bill.
- **Root cause:** two separate bugs. [pricing.py:47](app/pricing.py:47) rounds the line, not the unit. [provider_client.py:25](app/provider_client.py:25) uses `int(total * 100)`, which cuts off a cent because 19.99 * 100 is stored as 1998.99….
- **Severity:** high. Small per order, but widespread, and the books never match.
- **Files:** `app/pricing.py`, `app/provider_client.py`. **Requirements:** BR-07, BR-21, BR-24, BR-25. **Gates:** G4, G14.
- **Fix:** calculate in whole cents and convert to a decimal number only at the edge.
- **Tests:** T-01, T-04. **Dependencies and risks:** correcting old bills raises some by cents (Q-02).

**C-04 The mug deal** (complaint 4, order 1111)
- **Evidence:** six medium mugs cost 30.00 instead of 24.00. In the data, 19 confirmed orders were overcharged 135.00 together.
- **Root cause:** [pricing.py:64](app/pricing.py:64) gives one free mug however many are bought, and takes it from a single line.
- **Severity:** high. Customers overpay by up to 17.00 each.
- **Files:** `app/pricing.py`. **Requirements:** BR-10, BR-23, BR-25. **Gates:** G4, G14.
- **Fix:** `units // 3` free mugs, taken from the cheapest size upwards across lines.
- **Tests:** T-02, T-03. **Dependencies and risks:** free mugs can span two lines (one small and five large have two free mugs, so only four large are paid: 34.00, not 42.50 as now).

**C-05 Refused as out of stock** (complaint 5, customer `cust-0137`)
- **Evidence:** a cart refused for its second product kept the first one reserved, and the next customer got 409. In the data there are 22 holds. All 42 grinders are accounted for: 37 in live orders and 5 in holds.
- **Root cause:** the provider keeps a hold after a refusal, against its documentation, and our code never releases it.
- **Severity:** high. Lost sales, and stock that looks sold out.
- **Files:** `app/provider_client.py`. **Requirements:** BR-13, BR-14. **Gates:** G6, G14.
- **Fix:** release the reference after a refusal and whenever an attempt ends without an order.
- **Tests:** T-11, T-12. **Dependencies and risks:** depends on G5 (one reference per purchase); E-04.

**C-06 Orders failing at lunchtime** (complaint 6)
- **Evidence:** one 30-second wait led to three calls in 0.17 seconds. In the log, 32 requests (31 purchases) failed from 12:10:04 to 12:16:44, and 16 purchases never became orders. Three more requests failed on 7 November after a 5-second wait.
- **Root cause:** [provider_client.py:45](app/provider_client.py:45) ignores `retry_after`. The wait applies to every new order, and each early call restarts it.
- **Severity:** high. One short wait became a seven-minute outage.
- **Files:** `app/provider_client.py`, `app/main.py`. **Requirements:** BR-16, BR-17, BR-18. **Gate:** G7.
- **Fix:** remember when the wait ends, for all requests. Wait if 2 seconds or less; otherwise 503 with `Retry-After`.
- **Tests:** T-13 to T-16. **Dependencies and risks:** lives in one process's memory; E-05.

**C-07 The daily report** (complaint 7)
- **Evidence:** the report for 3 November gives 74 orders and 1,509.62. Without the 3 cancelled orders it is 71, and 1,428.03 once prices are repaired.
- **Root cause:** [reports.py:8](app/reports.py:8) uses every order of the day.
- **Severity:** medium. Wrong finance figures, no customer harm.
- **Files:** `app/reports.py`. **Requirements:** BR-26. **Gate:** G8.
- **Fix:** count confirmed orders only, for all three values.
- **Tests:** T-17. **Dependencies and risks:** final figures depend on G15.

### 3.2 Additional confirmed bugs

**B-01 Simultaneous identical requests create several orders**
- **Evidence:** four at once gave four orders and four bills. In the data: 1022/1023, 1277/1278 and 1357/1358.
- **Root cause:** checking for an existing order and saving a new one are separate steps with nothing between them to stop a second request.
- **Severity:** critical when it happens: a double charge. The README lists prevention as optional (OP-01). We include it because it really happened; repairing the three pairs is required (BR-01, BR-08).
- **Files:** `app/orders.py`. **Requirements:** OP-01, BR-01, BR-08. **Gates:** G10, G14.
- **Fix:** a lock around check, provider call and save. The shared reference from G5 is a second safeguard.
- **Tests:** T-21, T-27. **Dependencies and risks:** G5; protects one service process only.

**B-02 Same `request_id` with a different cart returns the old order**
- **Evidence:** kettle, then teapot with the same id, returned 200 with the kettle. **Root cause:** [orders.py:16](app/orders.py:16) never compares carts.
- **Severity:** medium: the customer believes they bought something else. **Files:** `app/orders.py`, `app/main.py`. **Requirements:** BR-04, BR-06. **Gate:** G11.
- **Fix:** compare merged quantities; different means 409. **Tests:** T-22. **Dependencies and risks:** order of lines must not matter; E-02.

**B-03 Splitting a product over two lines gets past the 1,000 limit**
- **Evidence:** 600 + 600 kettles passed validation and reached the provider. **Root cause:** the limit is checked per line, before merging ([main.py:17](app/main.py:17)).
- **Severity:** low. **Files:** `app/main.py`. **Requirements:** BR-05, BR-06. **Gate:** G11.
- **Fix:** check the merged quantity, 422, for `/orders` and `/price`. **Tests:** T-23. **Dependencies and risks:** none.

**B-04 No limit on shop credit**
- **Evidence:** 30.00 was accepted. In the data, `cust-0114` has 30.00 and `cust-0128` has 40.00. **Root cause:** [db.py:147](app/db.py:147) saves without checking.
- **Severity:** medium: gives away money against the rule. **Files:** `app/db.py`, `app/main.py`. **Requirements:** BR-19. **Gate:** G11.
- **Fix:** check and save in one database transaction, 409 above 25.00. **Tests:** T-24. **Dependencies and risks:** what to do with the two existing balances (Q-03).

**B-05 `charged` is copied from our total, not from the provider**
- **Evidence:** 37 confirmed orders have a `charged` that differs from the provider's bill. **Root cause:** [db.py:61](app/db.py:61) stores `total` twice.
- **Severity:** high: it hid the billing errors from us. **Files:** `app/db.py`, `app/orders.py`. **Requirements:** BR-09. **Gates:** G5, G14.
- **Fix:** store the provider's `amount_cents` from its reply. **Tests:** T-04, T-29. **Dependencies and risks:** G4.

### 3.3 Suspected issues (still to verify)

| ID | Suspicion | Basis so far | Impact if true | Planned check / fix | Files | Reqs | Gate |
|---|---|---|---|---|---|---|---|
| S-01 | Cancelling ignores the provider's replies, so we may record a refund that did not happen | Code reading: [provider_client.py:54](app/provider_client.py:54) | High: money not returned | T-19: cancel an order the provider does not know; only mark cancelled after success | `app/provider_client.py`, `app/orders.py` | BR-11 | G9 |
| S-02 | Any 422 is reported as "out of stock", also `invalid_items` and `invalid_amount` | Code reading: [provider_client.py:42](app/provider_client.py:42) | Low: misleading message | Treat only `insufficient_stock` as out of stock | `app/provider_client.py` | BR-13 | G6 |
| S-03 | Credit of 0.001 is accepted | Observed: 200. The README does not say what should happen | Low | Decide in G11; refuse parts of a cent if simple | `app/main.py` | BR-19, BR-24 | G11 |
| S-04 | A crash after the provider bills and before we save leaves a billed order we do not know | Reasoning from the order of steps in `app/orders.py` | Critical but rare | T-09: make the save fail once, then repeat the request | `app/orders.py` | BR-01, BR-08 | G5 |
| S-05 | After the repair, a repeated request could return the cancelled duplicate | [db.py:83](app/db.py:83) has no ordering | Medium | T-28: prefer the confirmed order, then the lowest id | `app/db.py` | BR-02 | G14 |
| S-06 | A second week may have a confirmed order whose provider order is missing, cancelled or different | Not present in our data (checked: none) | High | T-31 covers reporting; never guess | `app/repair.py` | BR-08, DR-04 | G14 |

### 3.4 Edge cases and failure scenarios

| ID | Scenario | Expected result | Gate / test |
|---|---|---|---|
| E-01 | Same reference sent twice gets `duplicate_reference` (confirmed by calling it) | Look the order up and use it | G5 / T-06 |
| E-02 | After a 503, the customer retries the same id with another cart, and the first cart exists at the provider | Never attach the wrong cart: 409, with the first order kept as this purchase | G5, G11 / T-22 |
| E-03 | Customer `a` with id `b:c`, and customer `a:b` with id `c` | Different references | G5 / T-10 |
| E-04 | A timeout can also leave a hold, with no order (confirmed) | Hold released before answering | G6 / T-12 |
| E-05 | Calling exactly when the wait ends can still be too early (confirmed on Windows) | Wait slightly longer | G7 / T-13 |
| E-06 | Wait of exactly 2 seconds, and of 2.1 | Waits; 503 with `Retry-After: 3` | G7 / T-15 |
| E-07 | A wait arrives on the third attempt | No fourth call; 503 | G7 / T-16 |
| E-08 | Same request repeated after its order was cancelled | The cancelled order with 200; no new charge | G9 / T-20 |
| E-09 | Credit reaches exactly 25.00, with amounts such as 0.10 + 0.20 | Accepted, compared in cents | G11 / T-24 |
| E-10 | The repair stops halfway | Running it again finishes the work | G14 / T-31 |
| E-11 | A provider order is cancelled but still billed | Refunded by the repair | G14 / T-26 |

### 3.5 Optional improvements (not required, only if time is left)

| ID | Improvement | Why not planned |
|---|---|---|
| O-01 | Share the wait and the lock between several service processes | Documented command starts one process; list as a limitation |
| O-02 | Store money in the database as whole cents | Would change the stored format; calculating in cents is enough |
| O-03 | A regular check comparing our orders with the provider | Good practice; mention in `NOTES.md` |

## 4. Phases

| Phase | Objective and scope | Reqs / issues | Deliverables | Entry criteria | Exit criteria | Main risk | Decision | Status |
|---|---|---|---|---|---|---|---|---|
| P1 | Know exactly what is asked and what is wrong | All | This file, first `NOTES.md` | README read | G1 PASSED | Missed requirement | PASS | PASSED |
| P2 | Official environment works in the project | TR-05 | `.venv`, baseline result | Candidate approves installing `uv` | G2 PASSED | `uv` missing | PASS | PASSED |
| P3 | Design agreed, suspected issues have a test plan | RS-04, S-01 to S-06 | Design in `NOTES.md` | G1 PASSED, plan reviewed | G3 PASSED | Wrong assumption about the provider | PASS | PASSED |
| P4 | Complaints cannot happen again | C-01 to C-07 | Code and tests | G2, G3 PASSED | G4 to G8 PASSED | Money logic | PASS | PASSED |
| P5 | Other confirmed rule violations fixed | B-01 to B-04, S-01 | Code and tests | G5 PASSED | G9 to G11 PASSED | Breaking P4 work | PASS | PASSED |
| P6 | Everything works together | TS-01, TS-02, TR-01 | Full test run | P4, P5 PASSED | G12 PASSED | Hidden interaction | PASS | PASSED |
| P7 | Old data is correct, with proof | DR-01 to DR-05, CD-01, CD-02 | `app/repair.py`, repaired `data/` | P6 PASSED | G13 to G15 PASSED | Real money | PASS | PASSED |
| P8 | The service works on repaired data | TR-02, DR-05 | Recorded check | P7 PASSED | G16 PASSED | Late defect | PASS | PASSED |
| P9 | Complete, accurate submission | DC-*, SB-* | Notes, video, links | P8 PASSED, or gaps stated | G17, G18 PASSED | Time | Open | IN PROGRESS |

## 5. Gates

Every gate follows the same cycle: confirm scope, find the cause, change only what is in scope, add tests, run them, review real results, document, update this file and `NOTES.md`, decide. A failing test means FAILED or BLOCKED, with the reason and next action in section 8.

Each gate also runs the **whole** test suite at its end, so an earlier gate cannot break unnoticed.

### G1 Requirements verified and issues classified (P1): PASSED
- **Objective and scope:** registers for requirements and issues; no code.
- **Requirements and issues:** all. **Entry:** README and project documents read.
- **Tasks:** done: read all documents; analyse data on a copy; write the registers; cross-check with the README.
- **Deliverables:** this file, first `NOTES.md`. **Tests:** planning cross-check (section 8).
- **Exit:** every README section is mapped to a requirement; every requirement and issue has a gate; every complaint is classified.
- **Evidence:** section 8, entries 1 to 4. **Dependencies and risks:** none. **Time:** done. **Decision:** PASS.

### G2 Environment and baseline (P2): PASSED
- **Objective and scope:** official `uv` workflow working in this folder; no code.
- **Requirements and issues:** TR-05, RS-03. **Entry:** candidate approves installing `uv`.
- **Tasks:** install `uv` with the README command; `uv sync`; `uv run pytest`; check that `pyproject.toml`, `uv.lock` and `data/` are unchanged.
- **Deliverables:** `.venv`. **Tests:** the 27 existing tests.
- **Exit:** Python 3.12 in use; `27 passed`; checksums unchanged.
- **Evidence:** command output. **Dependencies and risks:** needs internet; the registered Python 3.12 is broken, so `uv` must fetch its own (it did so on the scratch copy). **Time:** 3 min.
- **Decision:** PASS.
- **Result:** 20 Dec 17:46 to 17:48. `uv` 0.14.0, Python 3.12.16, `27 passed`, checksums unchanged (section 8, entry 5).

### G3 Design and remaining checks (P3): PASSED
- **Objective and scope:** settle the design before touching code.
- **Requirements and issues:** RS-04, S-01 to S-06, Q-02 to Q-06. **Entry:** plan reviewed.
- **Tasks:** done: observe provider behaviour (listed in `NOTES.md`). Remaining: record the candidate's answers; confirm the design for references, waits and locking.
- **Deliverables:** design decisions in `NOTES.md`. **Tests:** none of its own.
- **Exit:** every S-item has a test or check; every question is answered or recorded as an assumption.
- **Evidence:** `NOTES.md` sections 4 and 5. **Dependencies and risks:** G1. **Time:** 2 min. **Decision:** PASS.
- **Result:** 20 Dec 17:48. Design and one refinement recorded in section 8, deviations.

### G4 Pricing and rounding (P4): PASSED
- **Objective and scope:** every price matches the README; `app/pricing.py` and the conversion to cents.
- **Requirements and issues:** BR-07, BR-20 to BR-24; C-03, C-04. **Entry:** G2, G3 PASSED.
- **Tasks:** calculate in cents; round per unit; free mugs from the cheapest upwards; send exact cents to the provider.
- **Deliverables:** changed pricing code. **Tests:** T-01 to T-04 and existing pricing tests.
- **Exit:** every README price example is exact; 4 coffees = 24.84; 6 medium mugs = 24.00; a 19.99 kettle is billed 1999; `app/catalog.py` unchanged.
- **Evidence:** test output. **Dependencies and risks:** the repair reuses this code, so a mistake here spreads to old data. **Time:** 5 min. **Decision:** PASS.
- **Result:** 20 Dec 17:49. 12 new tests failed before, 44 passed after; 2,196 mug combinations agree with a brute-force calculation.

### G5 Payment: timeouts, retries and duplicate billing (P4): PASSED
- **Objective and scope:** a purchase is billed at most once, whatever fails.
- **Requirements and issues:** BR-01 to BR-03, BR-07 to BR-10, BR-15; C-01, C-02, B-05, S-04, E-01 to E-03. **Entry:** G4 PASSED.
- **Tasks:** one reference per purchase; look up after a timeout or `duplicate_reference`; check that the found order has the same items; at most 3 tries; store what the provider billed.
- **Deliverables:** changed provider client and order creation. **Tests:** T-05 to T-10.
- **Exit:** in every timeout pattern there is at most one live provider order per purchase; a 503 leaves no billed order behind when the provider answers lookups; repeating after a failed save recovers the same order; `charged` equals the provider's amount.
- **Evidence:** test output including `provider.list_orders()` counts. **Dependencies and risks:** the highest-risk gate; a timed-out call may have worked or not. The sandbox's planned `"timeout"` step created the order when there was stock, so the "not processed" case needs its own simulated test. **Time:** 9 min. **Decision:** PASS.
- **Result:** 20 Dec 17:49 to 17:51. 14 of 20 new tests for G5 to G7 failed before; 66 passed after.

### G6 Stock reservations and release (P4): PASSED
- **Objective and scope:** refused or failed orders keep no stock.
- **Requirements and issues:** BR-13, BR-14; C-05, S-02, E-04. **Entry:** G5 PASSED.
- **Tasks:** release after a refusal and after a final failure; separate "out of stock" from other 422 replies.
- **Deliverables:** changed provider client. **Tests:** T-11, T-12.
- **Exit:** `list_holds()` is empty and stock is unchanged after a refusal and after timeouts; the next customer can buy the product.
- **Evidence:** test output. **Dependencies and risks:** never release before knowing that no order exists. **Time:** 3 min. **Decision:** PASS.
- **Result:** As G5.

### G7 Provider asks us to wait (P4): PASSED
- **Objective and scope:** respect waits across all requests.
- **Requirements and issues:** BR-15 to BR-18; C-06, E-05 to E-07. **Entry:** G5 PASSED.
- **Tasks:** remember the end of the wait; wait up to 2 seconds or answer 503 with `Retry-After`; clear the memory between tests.
- **Deliverables:** changed provider client and API answer. **Tests:** T-13 to T-16.
- **Exit:** `provider.calls()` shows no "too early"; `Retry-After` is a whole number rounded up; a long wait answers without delay; a second customer during the wait causes no provider call.
- **Evidence:** test output. **Dependencies and risks:** slow tests (keep waits short); memory is per process. **Time:** 5 min. **Decision:** PASS.
- **Result:** As G5.

### G8 Daily report (P4): PASSED
- **Objective and scope:** count confirmed orders only.
- **Requirements and issues:** BR-26; C-07. **Entry:** G2 PASSED.
- **Tasks:** filter by status. **Deliverables:** changed `app/reports.py`. **Tests:** T-17.
- **Exit:** a cancelled order is missing from `orders`, `revenue` and `units_sold`.
- **Evidence:** test output. **Dependencies and risks:** none. **Time:** 1 min. **Decision:** PASS.
- **Result:** 20 Dec 17:52. 13 new tests for G8 to G11 failed before; 89 passed after.

### G9 Cancellation and refund (P5): PASSED
- **Objective and scope:** we record a refund only when the provider made it.
- **Requirements and issues:** BR-09, BR-11; S-01, E-08. **Entry:** G5 PASSED.
- **Tasks:** reproduce S-01; check replies; treat `already_cancelled` as success and still set the bill to 0; report a failure instead of hiding it.
- **Deliverables:** changed cancel code. **Tests:** T-18 to T-20 and existing cancel tests.
- **Exit:** after a cancel: provider cancelled, billed 0, stock back, `charged` 0; if the provider fails, our order stays confirmed; cancelling twice is still fine.
- **Evidence:** test output. **Dependencies and risks:** cancel and refund are two calls, so a failure between them must be repeatable. **Time:** 3 min. **Decision:** PASS.
- **Result:** As G8. S-01 confirmed and fixed.

### G10 Simultaneous identical requests (P5): PASSED
- **Objective and scope:** two identical requests at once give one order. Optional in the README, included by decision.
- **Requirements and issues:** OP-01, BR-01, BR-08; B-01. **Entry:** G5 PASSED.
- **Tasks:** lock check, provider call and save. **Deliverables:** changed `app/orders.py`. **Tests:** T-21.
- **Exit:** several threads with one purchase give one 201, the rest 200, one provider order.
- **Evidence:** test output, run repeatedly. **Dependencies and risks:** waits in G7 can hold the lock for up to 2 seconds. **Time:** 2 min. **Decision:** PASS.
- **Result:** As G8. The test passed 15 times out of 15.

### G11 Request rules and shop credit (P5): PASSED
- **Objective and scope:** different cart, combined quantity, credit limit.
- **Requirements and issues:** BR-04 to BR-06, BR-19; B-02, B-03, B-04, S-03, E-02, E-09. **Entry:** G5 PASSED.
- **Tasks:** compare merged carts; check merged quantities in `/orders` and `/price`; check and save credit in one transaction, in cents.
- **Deliverables:** changed `app/main.py`, `app/orders.py`, `app/db.py`. **Tests:** T-22 to T-24.
- **Exit:** another cart gives 409 and changes nothing; the same cart in another order gives 200; 1,001 in two lines gives 422; 25.00 is accepted and 25.01 gives 409.
- **Evidence:** test output. **Dependencies and risks:** none. **Time:** 4 min. **Decision:** PASS.
- **Result:** As G8.

### G12 Regression and integration (P6): PASSED
- **Objective and scope:** all fixes together, API unchanged.
- **Requirements and issues:** TS-01, TS-02, TR-01, TR-06; all C and B issues. **Entry:** G4 to G11 PASSED.
- **Tasks:** run the full suite; compare paths and response fields with the original; run new tests against the original code to show that they fail there; review the code.
- **Deliverables:** recorded results. **Tests:** whole suite.
- **Exit:** 0 failed, 0 skipped; the 27 original tests still pass unchanged; no API difference; `data/` checksums unchanged.
- **Evidence:** output in section 8. **Dependencies and risks:** G4 to G11. **Time:** 3 min. **Decision:** PASS.
- **Result:** 20 Dec 17:54. 89 passed; API comparison identical; two random stress runs kept every rule (section 8, entry 10).

### G13 Reconciliation, itemized plan and backup (P7): PASSED
- **Objective and scope:** know every change before making it; nothing is written to `data/`.
- **Requirements and issues:** DR-01, DC-02, CD-01, RS-02; C-01 to C-05, B-01, B-05, S-06. **Entry:** G12 PASSED.
- **Tasks:** back up the three data files outside the submission and compare checksums; on a copy, compare our orders with `list_orders()` and `list_holds()`; list each order, provider reference and amount; total the money and stock.
- **Deliverables:** itemized list and totals. **Tests:** totals compared with section 7.
- **Exit:** backup verified as identical; every difference has a class and an action, or is listed as unresolved; totals match section 7 or the difference is explained.
- **Evidence:** list and checksums. **Dependencies and risks:** `data/original/` is a second backup and is never written. **Time:** 2 min. **Decision:** PASS.
- **Result:** 20 Dec 17:58. Backup identical; itemized list of 318 rows; totals equal section 7.

### G14 Build the repair and test it on copies (P7): PASSED
- **Objective and scope:** `app/repair.py`, tested only on generated data and scratch copies.
- **Requirements and issues:** DR-01 to DR-04, TR-03, TR-04, BR-08 to BR-10, BR-12, BR-25, CD-02; C-01 to C-05, B-01, B-05, S-05, S-06, E-10, E-11. **Entry:** G13 PASSED; Q-02 answered.
- **Tasks:** release holds; keep the earliest duplicate and cancel the others; cancel and refund provider orders without a confirmed order; recalculate prices; set each bill to its final value; update `charged`; report what cannot be resolved.
- **Deliverables:** repair and tests. **Tests:** T-25 to T-31; two runs on a scratch copy.
- **Exit:** all checks in section 7 hold on the copy; the second run changes nothing; an interrupted run can be finished; no order numbers in the code; only the files named by the variables change.
- **Evidence:** before and after totals, both runs. **Dependencies and risks:** reuses G4 pricing; the service must be stopped while the repair runs. **Time:** 8 min. **Decision:** PASS.
- **Result:** 20 Dec 17:55 to 17:58. 99 passed; copies of the real data and two generated weeks fully repaired; second runs byte-identical.

### G15 Repair the original data (P7): PASSED
- **Objective and scope:** the only gate that changes `data/`.
- **Requirements and issues:** DR-01, DR-03, CD-01, CD-02. **Entry:** G14 PASSED; backup verified; **the candidate approves the itemized totals**.
- **Tasks:** run the official command once; check; run it again; check again.
- **Deliverables:** repaired `data/`. **Tests:** reconciliation after each run.
- **Exit:** result equals the scratch result; all checks in section 7 hold; the second run changes nothing; `data/original/` unchanged.
- **Checksums (MD5) the real run must produce,** as in the rehearsal: `orders.db` `6f3eee345e63225a283ba089a9c0c659` (second step: `5ee652ad7753ab4d1e8bfc7cb0c0a444`), `provider-state.json` `60c9fdfc83142aa181b6fa867174c510` (second step: the same). The log differs, because it contains the time.
- **Evidence:** output of both runs. **Dependencies and risks:** if anything differs, stop, mark FAILED and restore from the backup with the candidate's approval. **Time:** 2 min. **Decision:** PASS.
- **Result:** 20 Dec 18:11. The candidate approved actions A, B, C, E and F, without D. Checksums equal the rehearsal's; 218 excluded orders identical to the original; no bill raised; second run changed nothing (section 8, entries 21 and 22). 18:17, second step, approved separately: local records of the 218 orders corrected, provider file byte-identical (entries 24 and 25).

### G16 Full system on repaired data (P8): PASSED
- **Objective and scope:** use the real service the way the employer will, on copies, so no test orders enter `data/`.
- **Requirements and issues:** TR-01, TR-02, DR-05; C-01 to C-07. **Entry:** G15 PASSED.
- **Tasks:** start it on an empty and on a repaired database; read the named orders; report for 3 November; order, repeat, cancel; full test suite.
- **Deliverables:** recorded check. **Tests:** whole suite and the manual calls.
- **Exit:** both starts work; 3 November shows 71 orders and 1,428.03; the named orders are right. 1017 and 1267 have the right total, and `charged` shows the lower bill; suite has 0 failed.
- **Evidence:** responses and output. **Dependencies and risks:** stop the service afterwards. **Time:** 3 min. **Decision:** PASS.
- **Result:** 20 Dec 18:12 and, after the second step, 18:18. Section 8, entries 23 and 26.

### G17 Completeness audit and notes (P9): PASSED
- **Objective and scope:** nothing is missing or overstated.
- **Requirements and issues:** every ID in this file, in particular FR-01, RS-01 to RS-05, DC-01 to DC-03. **Entry:** G16 PASSED, or the gaps are stated.
- **Tasks and exit criteria (all must be true):**
  - [x] Every README requirement has a recorded outcome
  - [x] All seven complaints are addressed in code and data. **Exception, on purpose:** 218 old bills stay 1 to 4 cents too low, among them 1017 and 1267 from complaint 3
  - [x] Every other confirmed bug is fixed, or justified as unresolved
  - [x] Every mandatory gate has real evidence
  - [x] Regression and full-system results are recorded as they happened
  - [x] The data repair is verified
  - [x] `NOTES.md` is complete and accurate
  - [x] The submission files are ready, with no debug code, secrets or stray files
  - [x] `provider/`, `README.md`, `pyproject.toml`, `uv.lock` and `data/original/` are unchanged
- **Deliverables:** final `NOTES.md`. **Tests:** full suite after the last change. **Evidence:** checksums and output.
- **Dependencies and risks:** must end by 1:40. **Time:** 3 min. **Decision:** PASS, with the exception above recorded.
- **Result:** 20 Dec 18:19. Protected files unchanged since the first commit; no debug code or order numbers in `app/`; results in section 8.

### G18 Video, AI-LOG and submission (P9, the candidate): NOT STARTED
- **Objective and scope:** submit on time. Reserved time; no coding.
- **Requirements and issues:** SB-01 to SB-05, RS-05. **Entry:** 1:40 reached or G17 PASSED.
- **Tasks:** record and check the video; save `AI-LOG` by hand; upload; submit the form; open both links signed out.
- **Deliverables:** video link, project link, `AI-LOG`. **Tests:** play the video; open both links.
- **Exit:** video is 2 to 5 minutes with voice and covers code, problems, changes and decisions; `AI-LOG` has the first and last messages; both links open; submitted before 2:00.
- **Evidence:** the candidate's confirmation. **Dependencies and risks:** slow upload. **Time:** 20 min. **Decision:** open.

## 6. Planned tests

All PASSED on 20 December 2026 (103 tests in total, with the 27 original ones unchanged). T-29 now also checks that underbilled orders are corrected only on our side and that no bill is raised. Tests for bugs were run against the old code first and failed there. Tests of rules that already held passed before and after. They are in `tests/test_pricing.py` (T-01 to T-04), `tests/test_provider_failures.py` (T-04 to T-16), `tests/test_customers_and_reports.py` (T-17, T-24), `tests/test_order_rules.py` (T-09, T-18 to T-23), `tests/test_orders.py` (T-18) and `tests/test_repair.py` (T-25 to T-31).

| ID | Checks | Issue | Gate |
|---|---|---|---|
| T-01 | Percent off per unit: green tea 4.01 and 12.03, four coffees 24.84, filters | C-03 | G4 |
| T-02 | 3, 5, 6 and 9 mugs give 1, 1, 2 and 3 free | C-04 | G4 |
| T-03 | Mixed sizes: free mugs span two lines, the cheapest first | C-04 | G4 |
| T-04 | Provider's cents and our `charged` equal the total | C-03, B-05 | G4, G5 |
| T-05 | One timeout, order was created: one provider order | C-01 | G5 |
| T-06 | Timeout, order was not created: resent once, one order | C-01, E-01 | G5 |
| T-07 | Three timeouts, then buying again: one order, one bill | C-02 | G5 |
| T-08 | Provider never processes: 3 calls at most, 503, nothing billed | C-02 | G5 |
| T-09 | Our save fails once; repeating recovers the same provider order | S-04 | G5 |
| T-10 | Similar customer and request ids never share a reference | E-03 | G5 |
| T-11 | Refused cart leaves no hold; the next customer can buy | C-05, S-02 | G6 |
| T-12 | A timeout with missing stock leaves no hold | E-04 | G6 |
| T-13 | Short wait is respected, with no early call | C-06, E-05 | G7 |
| T-14 | 30-second wait: 503 at once with `Retry-After`, one call only; second customer makes none | C-06 | G7 |
| T-15 | 2 seconds waits; 2.1 seconds gives `Retry-After: 3` | E-06 | G7 |
| T-16 | A wait on the third try causes no fourth call | E-07 | G7 |
| T-17 | Cancelled orders are missing from all report values | C-07 | G8 |
| T-18 | Cancelling: provider cancelled, 0 billed, `charged` 0, stock back | S-01 | G9 |
| T-19 | Provider refuses the cancel: our order is not marked cancelled | S-01 | G9 |
| T-20 | Repeating a request after its order was cancelled charges nothing | E-08 | G9 |
| T-21 | Identical requests at once: one order, one bill | B-01 | G10 |
| T-22 | Different cart 409; same cart in another order 200 | B-02, E-02 | G11 |
| T-23 | Merged quantity limit for `/orders` and `/price` | B-03 | G11 |
| T-24 | Credit: 25.00 accepted, 25.01 refused and not saved, checked in cents | B-04, S-03, E-09 | G11 |
| T-25 | Repair releases holds | C-05 | G14 |
| T-26 | Repair cancels and refunds provider orders without an order of ours, also when cancelled but still billed | C-01, C-02, E-11 | G14 |
| T-27 | Repair keeps the earliest duplicate, cancels the rest, deletes none | B-01 | G14 |
| T-28 | A repeated request after the repair returns the confirmed order | S-05 | G14 |
| T-29 | Repair corrects lines, totals, bills and `charged`, also for cancelled orders | C-03, C-04, B-05 | G14 |
| T-30 | A second run changes nothing | DR-03 | G14 |
| T-31 | An interrupted run can be finished; an unresolvable order is reported, not guessed | E-10, S-06 | G14 |

## 7. Historical data: expected and actual result

The expected numbers were calculated read-only before the repair existed and include action D. The actual ones are from the repaired `data/`, where D was done only in our own records. The order numbers are evidence only and never go into the code.

| Check | Before | Expected with D | Actual |
|---|---|---|---|
| Our orders: confirmed / cancelled | 437 / 9 | 434 / 12 (446 rows kept) | 434 / 12 |
| Provider orders: live / cancelled | 491 / 9 | 434 / 66 | 434 / 66 |
| Holds | 22 | 0 | 0 |
| Purchases with more than one confirmed order | 3 | 0 | 0 |
| Live provider orders without a confirmed order | 54 | 0 | 0 |
| Wrong totals | 208 | 0 | 0 |
| Confirmed orders billed differently from the correct total | 239 | 0 | 218, all too low |
| Customers billed more than their orders will cost after the repair | 51 | 0 | 0 |
| Total billed | 10,047.42 | 8,723.01 | 8,720.16 |

| Money | Orders | Amount |
|---|---|---|
| Returned: provider orders we have no order for | 54 | 1,136.03 |
| Returned: second order of a duplicate purchase (1023, 1278, 1358) | 3 | 56.23 |
| Returned: mug overcharges | 19 | 135.00 |
| **Total returned** | | **1,327.26** |
| Not collected: bills 1 to 4 cents too low (Q-02) | 218 | 0.00 (2.85 missing) |
| **Net returned** | | **1,327.26** |

**Stock:** the holds contain 5 grinders, 14 coffees, 5 filters, 4 green teas, 4 kettles, 4 teaspoons, 3 black teas, 3 large mugs and 2 medium mugs. Cancelling the 57 extra orders returns more, including 3 grinders.

**Unresolved differences found so far:** none. Every confirmed order has its provider order, with the same customer, items and live status.

## 8. Test and evidence log

Only things that really happened.

| # | When | What | Where | Result |
|---|---|---|---|---|
| 1 | 20 Dec, about 17:24 | `python -m pytest -q`, existing tests | Scratch copy, temporary `uv` | 27 passed. **Not** a run in the project |
| 2 | 20 Dec, about 17:24 | Each complaint's code bug, B-01 to B-04, and provider behaviour | Scratch copy, in-memory provider | Reproduced as described in section 3 |
| 3 | 20 Dec, about 17:25 | Comparison of database, provider state and log | Scratch copy, read-only | Numbers in section 7 |
| 4 | 20 Dec, planning | Cross-check of both documents; file checksums | Project | See section 10 |

| 5 | 17:46 to 17:48 | README install command, `uv sync`, `uv run pytest` | Project | Python 3.12.16; **27 passed** in 5.25s; only the two planning files differ from the start |
| 6 | 17:49 | `uv run pytest -q`, G4 | Project | New tests before the fix: 12 failed. After: **44 passed** |
| 7 | 17:50 | `uv run pytest -q`, G5 to G7, first version | Project | 14 failed before. After: **1 failed**, 63 passed: an original test expects 503 after three timeouts |
| 8 | 17:51 | The same after changing the design | Project | **66 passed** |
| 9 | 17:52 | `uv run pytest -q`, G8 to G11 | Project | 13 failed before. After: **89 passed** |
| 10 | 17:54 | G12: suite, simultaneous requests 15 times, API comparison, two 40-second stress runs with a randomly failing provider | Project code, temporary data | **89 passed**; 15 of 15; API identical; 350 purchases with every rule kept; `data/` unchanged |
| 11 | 17:57 | `uv run pytest -q`, G14 | Project | **99 passed** |
| 12 | 17:57 | `python -m app.repair` twice on a copy of the real data, then an independent checker | Copy | 10,047.42 to 8,723.01; 434 / 434; 0 rule violations; second run byte-identical |
| 13 | 17:58 | The same on two weeks generated by the original service (239 and 237 orders) | Temporary data | 0 violations; second runs byte-identical |
| 14 | 17:58 | `uvicorn app.main:app` on the repaired copy and on an empty database | Copy | Named orders right; 3 November: 71 orders, 1,428.03; order, repeat and cancel work |
| 15 | 17:59 | Backup compared with `data/`, `data/original/` and the first commit | Project | Identical |
| 16 | 18:04 | Fresh `git clone`, `uv sync`, `uv run pytest -q` | Clone | **99 passed** |
| 17 | 18:04 | G15 rehearsal: `uv run python -m app.repair` with no variables set, twice | Clone | Only the three files in `data/` changed; 0 rule violations; second run changed nothing, not even the log |
| 18 | 18:04 | Rollback rehearsal, two ways: `tools/reset_data.py`, and `git checkout -- data` | Clone | Both restore all three files byte for byte |
| 19 | 18:05 | Files before and after compared field by field | Clone | 208 totals, 225 line totals, 207 `charged` and 3 statuses in our database; 294 bills, 57 statuses and 22 reservations at the provider; nothing else |
| 20 | 18:08 | Suite after excluding D, run in four parallel parts | Project | **1 failed**, 101 passed: on a busy machine a 2.1-second wait was treated as short. Fixed, with a new test that failed before the fix. Then **103 passed** |
| 21 | 18:10 | Rehearsal without D in a fresh clone: suite, repair twice, rollback | Clone | **103 passed**; 218 orders identical to the original; all others equal to the approved preview; second run identical; rollback complete |
| 22 | 18:11 | G15: `uv run python -m app.repair` twice | **Original `data/`** | 10,047.42 to 8,720.16; 434 / 434; 0 reservations; 0 bills raised; checksums equal the rehearsal's |
| 23 | 18:12 | G16: `uv run uvicorn app.main:app` on a copy of the repaired data and on an empty database; `uv run pytest -q` | Copy and project | All calls answered as required; **103 passed** |
| 24 | 18:15 | Suite after adding the local correction (the 5 changed tests failed before it) | Project | **103 passed** |
| 25 | 18:17 | Local correction: rehearsal in a fresh clone, one run from the original data, two newly generated weeks (98 and 92 orders), then the **original `data/`** | Clone, copies, project | Each of the 218 orders checked: 185 totals, 202 line totals and 37 `charged` values changed; provider file byte-identical; 0 provider actions; second runs identical; checksums equal the rehearsal's |
| 26 | 18:18 | `uv run uvicorn app.main:app` on a copy of `data/` and on an empty database; `uv run pytest -q` | Copy and project | 3 November: 71 orders, 1,428.03; all calls answered as required; **103 passed** |

**Deviations from plan**

| Planned | Done | Reason |
|---|---|---|
| Look the order up after every timeout and answer 201 if it exists (G5) | Resend with the same reference. After three timeouts, cancel and refund what was created, then 503 | An original test and the README ask for 503 after three tries. "Failed" must also mean "not billed" |
| Remember the wait in memory (G7) | Stored in a small new table, `provider_wait` | Survives a restart and works across processes; covers half of O-01 |
| A separate lock per purchase was left open (G10) | One lock for all new orders | Also prevents calling the provider during another order's wait. Cost: orders are created one at a time |
| The repair corrects all wrong bills (G14, G15) | Bills that are too low stay. Only our own records are corrected, and the orders are listed | The candidate's decision: collect nothing extra (Q-02) |
| Credit field limited to 1,000 | Limit removed, the 25.00 rule answers instead | Credit of 5,000 must get 409, not 422 |

**Failed or blocked now:** no gate.

## 9. Conflicts, questions and assumptions

### Needs the candidate

| ID | Question | Proposal | Needed by |
|---|---|---|---|
| Q-01 | When did the 120 minutes officially start? | **Open:** to be taken from the invitation email, which only the candidate can see. 17:08 is used until then | Now |
| Q-02 | May the repair raise 218 bills by 1 to 4 cents (2.85 in total)? | **Answered: no,** but our own records are corrected. **Remaining conflict with the README:** it says to bill the order's total; for these orders the bill stays lower. Nobody has paid too much, and `charged` shows the real bill | Done |
| Q-03 | What about the two credit balances above 25.00? | **Answered:** unchanged. The repair only lists them | Done |
| Q-04 | GitHub repository or zip? | **Answered:** local Git commits, no push unless asked. With Git, the README asks to commit along the way, so decide before G4 | G4 |
| Q-05 | Does the assessment email add anything to the README? | Assume no | Now |

### Assumptions, used unless you object

| ID | Assumption | Reason |
|---|---|---|
| Q-06 | The 7 billed purchases with no order are refunded, not turned into orders | The customers were told the order failed; 3 bought the same cart again within minutes |
| Q-07 | Every `create_order` call counts as one of the 3 tries, also after a wait | The README does not say; this is the stricter reading |
| Q-08 | The wait blocks new orders, not lookups, cancellations or releases | Those were answered during a wait and did not extend it; refunds should not be delayed |
| Q-09 | Of two duplicate orders, the one with the lower number stays | They are identical; the first is the purchase |
| Q-10 | `data/` is submitted repaired; `data/original/` keeps the old state | README task 2; the repair is safe to run again |

### Conflicts between documents

| Conflict | Resolution |
|---|---|
| `docs/provider-api.md` against the provider's real behaviour | README: the provider is right |
| `CLAUDE.md` says to continue without approval; the candidate asks to stop after planning and to approve the data repair | The candidate's direct instruction is higher |
| `CLAUDE.md` forbids extra files; the candidate asks for this one | As above |
| `docs/PROJECT_GOVERNANCE.md` uses other status words | The five values above are used |
| Complaint 6 says 31 failed orders; the log has 32 failed requests | One purchase was tried twice: 31 purchases |
| The request assumes an existing `uv` environment | There is none; see G2 |

## 10. Planning verification

Done on 20 December 2026, about 17:45, with a script and by reading the README section by section.

| Check | Result |
|---|---|
| README sections with requirements are covered | Yes: Get it running, Your task, Running it, What you have, all four rule sections, The repair, Keep these as they are, AI-LOG, The video, If you're new to Python, If you have time, How to submit |
| Register size | 54 official requirements, 5 candidate instructions |
| Issue register size | 7 complaints, 5 other confirmed bugs, 6 suspected, 11 edge cases, 3 optional |
| Every requirement, issue and test belongs to a gate | Yes |
| Every ID used in either document is defined | Yes |
| Every gate has all required parts | Yes; 18 gates, 58 minutes for G2 to G17 |
| File links and line numbers point to the code described | Yes |
| Figures in `NOTES.md` match section 7 | Yes |
| File checksums before and after planning | Only `ASSESSMENT_PLAN.md` and `NOTES.md` were added; nothing else changed |

## 11. G18 checklist for the candidate

All NOT STARTED. Stop all other work at 1:40.

**Before recording**
- [ ] Official start time checked in the invitation email
- [ ] Section 5 of `NOTES.md` read: the reasons there are ones you agree with and can explain
- [ ] `uv run pytest` run once yourself: 103 passed

**Video (2 to 5 minutes, your own voice, aim for 4)**

| Time | Show | Say, in your own words |
|---|---|---|
| 0:00 | `evidence/complaints.md` | The shop charged people twice, got prices wrong and refused orders. The provider's documentation was wrong about timeouts |
| 0:30 | `app/provider_client.py`: `place_order`, `create`, `leave_nothing_behind` | A timeout means "unknown". Every try uses the same reference, so it cannot bill twice. If we say it failed, we first refund and release everything. If the provider asks us to wait, everybody waits |
| 1:30 | `app/pricing.py` | Whole cents, because 19.99 is not exact in a computer. Percent off per unit. One free mug in every three, the cheapest first |
| 2:00 | `app/orders.py`: the lock | Two identical requests at the same moment made two orders. It happened three times |
| 2:20 | `app/repair.py`: `main` | It sets final values, not changes, so it is safe to run twice. 1,327.26 went back to 51 customers |
| 3:10 | `NOTES.md`, section 5 | We did not collect 2.85 from 218 orders billed a few cents too low. Our records are right, and the notes say what stays open |
| 3:40 | The test result | 103 tests; those for bugs failed on the old code first. Worry: the lock works in one running copy of the service |

- [ ] Final code, what was wrong and changed, and the decisions are all in it
- [ ] Played back: sound, readable text, 2 to 5 minutes
- [ ] Uploaded; the link opens in a private window

**AI-LOG (by hand, not by the AI)**
- [ ] Every conversation exported into a folder called `AI-LOG`, the preparation session included
- [ ] First and last message are there
- [ ] No passwords or private data in it
- [ ] Committed: `git add AI-LOG`, then `git commit -m "Add AI conversation"`

**Submit**
- [ ] Pushed to your own GitHub repository (keeps the commit history, which the README asks to see), or zipped without `.venv`
- [ ] Both links open for someone who is not signed in as you
- [ ] Both links pasted in the form before 2:00
