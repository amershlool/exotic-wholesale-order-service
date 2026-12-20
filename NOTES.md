# Notes

**State:** the service is fixed, `data/` is repaired, and 103 tests pass. **One difference remains on purpose:** 218 old orders are billed 1 to 4 cents less than their total (section 5). Progress is tracked in [ASSESSMENT_PLAN.md](ASSESSMENT_PLAN.md).

## 1. What we had to respect

The full list, with IDs, is in the plan. The rules that shaped the analysis most:

- One customer plus one `request_id` is one purchase, paid once.
- Every confirmed order has exactly one live provider order, and the reverse.
- `charged` is what the provider really billed, and nobody pays more than their orders cost.
- Orders are never deleted, only cancelled.
- `provider/` is a black box, and its state file is changed only by calling it.
- No new packages, and no changes to API paths, field names, prices or commands.
- The repair must be safe to run twice and must work on another week of data.

## 2. What was wrong: the seven complaints

| # | Complaint | Root cause | Found in the data |
|---|---|---|---|
| 1 | Charged twice | After a timeout we try again under a new reference. The first try may have worked, so the customer is billed for both | 32 successful requests left extra billed copies |
| 2 | "Failed", but charged four times | The same, with all three tries timing out. We answer 503 without checking the provider | 11 failed requests left billed orders. 4 of those purchases later became an order, 7 never did |
| 3 | Totals do not match | Two bugs: percent off is rounded per line instead of per unit, and the conversion to cents cuts off a cent | 189 totals are 1 to 4 cents too low; 33 more orders have the right total but the wrong bill |
| 4 | Mug deal | Only one mug is ever free, however many are bought | 19 orders overcharged, 135.00 together |
| 5 | Out of stock | When a cart is refused, the provider keeps the products listed before the missing one reserved. We never release them | 22 reservations; all 5 unsold grinders are in them |
| 6 | Lunchtime failures | We were asked to wait 30 seconds and tried again after 0.05. The wait covers all new orders, and every early call restarts it | 32 failed requests for 31 purchases; 16 never became orders |
| 7 | Daily report | Cancelled orders are counted | 3 November: 71 orders instead of 74 |

**Why a cent disappears:** computers store 19.99 as a number very slightly below it. Multiplied by 100 that is 1998.99…, and `int()` drops everything after the point, leaving 1998.

## 3. Other bugs we confirmed

- **Identical requests at the same moment** create several orders, because two requests can both find no existing order. Orders 1022/1023, 1277/1278 and 1357/1358 are such pairs.
- **The same `request_id` with a different cart** returns the old order instead of 409.
- **A product split over two lines** gets past the limit of 1,000.
- **Shop credit has no limit.** `cust-0114` has 30.00 and `cust-0128` has 40.00.
- **`charged` is copied from our own total**, so it did not show what was billed. It is wrong on 37 confirmed orders.

- **Cancelling ignored the provider's answer**, so we could record a refund that did not happen. A test showed it.
- **A crash after billing and before saving** left a billed order we did not know about. A test showed it.

## 4. How the provider really behaves

Learned by calling it with an empty in-memory sandbox.

| The documentation says | What happens |
|---|---|
| A timed-out request was not processed | It may have been. In the log, 54 of 84 timed-out calls created a billed order |
| Use a new reference for every attempt | Sending the same reference again cannot create a second order: the answer is `duplicate_reference`, and `find_order` then returns the order |
| A refused order reserves nothing | Products listed before the missing one stay reserved until `release` is called. A timeout can leave this too |
| The wait applies to that request only | It applies to every new order, and calling early restarts it. Lookups and cancellations are still answered |

Also seen: a reference can be used again after a refusal or a wait, but not after its order was cancelled; calling exactly at the end of a wait can still be too early.

## 5. Decisions

| Decision | Why | Rejected |
|---|---|---|
| One fixed reference per purchase, used for every try. `duplicate_reference` means an earlier try worked, so we fetch that order | It cannot be billed twice, and it recovers an order after a crash | A new reference per try, as the documentation advises: it caused the double charges |
| When a purchase fails, cancel and refund anything it left at the provider, release its stock, and only then answer 409 or 503 | "It failed" must be true. Seven customers paid for an order they were told had failed and never got | Answering 201 as soon as a lookup finds the order. This was our first version; an original test and the README ask for 503 after three failed tries |
| Calculate in whole cents | Exact, with no hidden fractions | Rounding decimals in more places: easy to get wrong again |
| Store the provider's wait in our database (new table `provider_wait`) | The wait is for all orders. This way a restart or a second copy of the service respects it | Keeping it in memory |
| Create new orders one at a time, with one lock | Two identical requests cannot both find "no order yet", and nobody calls during another order's wait. The README calls this optional, but it charged three customers twice | A lock per purchase: faster, but more complicated than about 60 orders a day needs |
| Every call that creates an order counts as one of the three tries, also after a wait | The stricter reading of "up to 3 times" | |
| The wait blocks new orders, not lookups, releases and cancellations | The provider still answers these, and they do not extend the wait. Refunds should not be delayed | |
| If the provider refuses a cancellation, answer 503 and keep the order confirmed | Never record a refund that did not happen. It can be tried again | |
| Credit above the limit gets 409, however large. Parts of a cent get 422 | The README's rule; the old limit of 1,000 per request would have answered 422 | |
| The repair sets final values and compares both sides | "Set the bill to 24.00" can be repeated safely; "refund 6.00" cannot | Following the log, or a list of order numbers |
| The repair cancels and refunds provider orders that no confirmed order of ours uses | The customers were told these failed, or already have the order. Three of the seven without an order bought the same cart again within minutes | Turning them into orders the customers may not want |
| Of duplicate orders, keep the first | They are identical | Deleting one: not allowed |

**Decisions about customers' money**

- **218 old orders are billed 1 to 4 cents too little (2.85 in total). We do not collect it.** The mistake was ours, and we do not take more money from customers afterwards for a few cents.
  - **What we corrected:** only our own records. The totals and line totals now follow the price list (185 orders), and `charged` shows what was really billed (37 orders). No bill, payment or refund was changed for these orders.
  - **What remains:** the bill is lower than the total by 1 cent on 160 orders, 2 cents on 51, 3 cents on 5 and 4 cents on 2. Order 1017 costs 24.84 and was billed 24.82; order 1267 costs 19.99 and was billed 19.98. So for these old orders, the README's rule that the bill equals the total is not met, and finance will see 2.85 less billed than sold. Nobody has paid too much.
  - **Rejected:** raising the bills, which follows the README to the letter but charges 218 orders again without asking the customers. Also leaving our records wrong: then the price list, the report and `charged` would not be right either.
  - The repair lists these orders each time it runs.
- **Two credit balances above 25.00** (`cust-0114` 30.00, `cust-0128` 40.00) **stay.** Taking back an apology harms the customer, and neither a complaint nor the README clearly asks for it. New credit for them is refused.

## 6. Old data: method and effect

**Method.** The repair reads our database and asks the provider for its orders and reservations. It does not need the log. In this order, it:

1. releases reserved stock that belongs to no order
2. cancels the second order of a duplicate purchase
3. cancels and refunds provider orders that no confirmed order of ours uses
4. finds confirmed orders without a matching live provider order; it lists them and does not touch their bills
5. recalculates the prices of every order, also cancelled ones
6. lowers bills that are too high to the order's total, and sets `charged` to what is billed. It never raises a bill

**Result on the real data** (checked by a separate script with its own price calculation):

| | Before | After |
|---|---|---|
| Confirmed orders / live provider orders | 437 / 491 | 434 / 434 |
| Reservations | 22 | 0 |
| Grinders that can be sold | 0 | 8 |
| Customers who paid more than their orders cost | 51 | 0 |
| Bills that are too high | 19 | 0 |
| Bills that are too low (left on purpose) | 220 | 218 |
| Wrong totals in our records | 208 | 0 |
| Orders where `charged` is not what was billed | 37 | 0 |
| Billed in total | 10,047.42 | 8,720.16 |

| Money returned, to 51 customers | Orders | Amount |
|---|---|---|
| Provider orders we have no order for | 54 | 1,136.03 |
| Second order of a purchase (1023, 1278, 1358) | 3 | 56.23 |
| Mug deal | 19 | 135.00 |
| **Total** | | **1,327.26** |

The two other low bills belonged to duplicates that are now cancelled. The totals of two cancelled orders (1081, 1271) were corrected too, without moving money. The daily report for 3 November now says 71 orders and 1,428.03.

It was done in two approved steps: first the refunds and releases, then the local corrections for the 218 orders. During the second step, the provider's file did not change by a single byte. One run from the original data gives the same records. Each step was rehearsed in a fresh copy of the project first; the real run produced exactly the same database and provider file, and a second run changed nothing. The repair also put right four weeks of wrong data that we generated with the original service. No order needed a person to decide. `data/provider-state.json` was changed only through the provider's own calls. `data/service.log` got new lines describing each change.

The provider here is a sandbox, so its refunds exist only in that file. Against the real provider, the same calls would move real money.

**Undoing it.** `uv run python tools/reset_data.py` restores the three files. We rehearsed this in a separate copy of the project, and the result was identical to the originals. With a real provider there is no such undo: a refund could only be charged again. That is why the repair was approved from an itemized list first.

## 7. Files changed

| File | Change |
|---|---|
| `app/pricing.py` | Whole cents, rounding per unit, the full mug deal |
| `app/provider_client.py` | Fixed reference, retries, undoing failures, waits, checked cancellations |
| `app/orders.py` | One order at a time, comparing carts, storing what was billed |
| `app/db.py` | `charged` from the provider, the wait, the credit limit, functions for the repair |
| `app/main.py` | `Retry-After`, 409 for another cart or too much credit, limit on combined quantity |
| `app/reports.py` | Confirmed orders only |
| `app/repair.py` | The repair |
| `app/config.py` | Longest wait, safety margin, credit limit |
| `tests/` | Two files extended, three added; the original tests are unchanged |

`ASSESSMENT_PLAN.md` was added for tracking. Unchanged: `provider/`, `app/catalog.py`, `README.md`, `pyproject.toml`, `uv.lock` and `data/original/`.

## 8. Tests and results

| Check | Result |
|---|---|
| `uv run pytest`, before any change | 27 passed |
| `uv run pytest`, now | 103 passed |
| New tests against the old code | Those for bugs failed, as they should: 12 for prices, 14 for provider failures, 13 for rules, report and credit |
| A 2.1-second wait on a busy machine | Failed once late in the work: we judged the time left, not the wait asked for. Fixed, with a test |
| Simultaneous identical requests, repeated | 15 of 15 passed |
| 350 random purchases with a randomly failing provider | Every rule held |
| API paths and field names compared with the original | Identical |
| Service started on an empty and on a repaired database | Both work. Old and new orders, repeats, refusals and cancelling behave as required |

The original tests passed despite the bugs because they checked too little. For example, the timeout test checked for 201 but never counted the provider's orders.

## 9. Limitations and worries

- **Several copies of the service:** the lock works inside one. Two copies could still save the same purchase twice in our database. The customer would be billed once, because the reference is the same.
- **One order at a time:** while we sit out a short wait, other new orders queue for up to a few seconds.
- **The provider could stop answering while we undo a failure.** The order would stay billed until the customer tries again (which recovers it) or the repair runs. A regular comparison of both sides would catch it.
- **The repair expects the service to be stopped.** Otherwise it could cancel an order that is just being placed.
- **Lost sales:** 16 purchases from the lunchtime failures never became orders. Nothing was billed, so there is nothing to repair.
- **Money is still stored as decimals** in the database. All calculations use whole cents.

## 10. Changes from the plan

The changes, with reasons, are in section 8 of the plan. The two most important: no bill is raised for old orders (only our own records are corrected), and three timeouts now end in a refund and a 503, where the plan had us answer 201 after a lookup.

## 11. Final validation

Done on 20 December 2026, after the last code change: 103 tests passed, the repaired data was checked against every rule, and the service was used on a copy of it.

| Complaint | New orders | Old data |
|---|---|---|
| 1. Charged twice | Fixed | Refunded |
| 2. "Failed", but charged | Fixed | Refunded |
| 3. Wrong totals | Fixed | Our records corrected. 218 bills stay 1 to 4 cents too low, on purpose |
| 4. Mug deal | Fixed | Refunded |
| 5. Out of stock | Fixed | Stock released |
| 6. Lunchtime failures | Fixed | Nothing to repair |
| 7. Daily report | Fixed | Right: 71 orders and 1,428.03 for 3 November |
