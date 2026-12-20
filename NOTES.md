# Notes

**State of this document: analysis only.** No fix has been written, no repair has been run, and `data/` is as received. Sections marked "planned" describe intentions. They will be replaced by what was actually done, gate by gate. Progress is tracked in [ASSESSMENT_PLAN.md](ASSESSMENT_PLAN.md).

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

**Suspected, not yet reproduced:** cancelling ignores the provider's answer, so we might record a refund that did not happen. A crash after billing and before saving would leave an order we do not know about. The plan lists these as S-01 and S-04, with the other suspicions.

## 4. How the provider really behaves

Learned by calling it with an empty in-memory sandbox.

| The documentation says | What happens |
|---|---|
| A timed-out request was not processed | It may have been. In the log, 54 of 84 timed-out calls created a billed order |
| Use a new reference for every attempt | Sending the same reference again cannot create a second order: the answer is `duplicate_reference`, and `find_order` then returns the order |
| A refused order reserves nothing | Products listed before the missing one stay reserved until `release` is called. A timeout can leave this too |
| The wait applies to that request only | It applies to every new order, and calling early restarts it. Lookups and cancellations are still answered |

Also seen: a reference can be used again after a refusal or a wait; calling exactly at the end of a wait can still be too early.

## 5. Decisions

All are **planned** until their gate has passed.

| Decision | Why | Rejected |
|---|---|---|
| One fixed reference per purchase, and a lookup after every timeout | A timeout means "unknown", so we ask before we act. This also recovers from a crash before saving | A new reference per try, as the documentation advises: it caused the double charges |
| Calculate in whole cents | Exact, with no hidden fractions | Adding rounding to the decimal calculations: easy to get wrong again |
| Remember the provider's wait for all requests | The provider applies it to all of them | Waiting per request: other customers would restart the wait |
| Include the fix for simultaneous requests, although it is optional | It really happened, and it charges twice | Only repairing the old pairs |
| The repair compares both sides with the rules and sets final values | "Set the bill to 24.00" can be repeated safely; "refund 6.00" cannot | Following the log line by line, or using a list of order numbers |
| Cancel and refund provider orders that no confirmed order of ours uses | Customers were told these failed, or have the same order already | Turning them into orders the customers may no longer want |
| Keep the earliest of duplicate orders | They are identical, and the first one is the purchase | Deleting one: not allowed |

**Waiting for the candidate's decision:**

- **218 bills that are 1 to 4 cents too low (2.85 in total).** Proposal: correct them. The README says to bill the order's total and applies the prices to existing orders, and complaint 3 reports exactly such a bill.
- **The two credit balances above 25.00.** Proposal: leave them. Taking back an apology harms the customer, and neither a complaint nor the README clearly asks for it. New credit that would go above 25.00 will be refused.

## 6. Old data: method and expected effect

We rebuilt every request from the log and compared our orders, the provider's orders and the reservations on a scratch copy, without changing any of them. The repair itself is planned to need only our database and the provider, not the log.

| | Now | Expected |
|---|---|---|
| Confirmed orders / live provider orders | 437 / 491 | 434 / 434 |
| Reservations | 22 | 0 |
| Billed in total | 10,047.42 | 8,723.01 |

Expected money returned: 1,136.03 for 54 provider orders we have no order for, 56.23 for 3 duplicates, and 135.00 for mugs. Less the 2.85 above, that is 1,324.41 net.

**Verified outcome:** not available yet; the repair is not written.

## 7. Files changed

None in the application. Added: `ASSESSMENT_PLAN.md`, requested by the candidate for tracking, and this file.

## 8. Tests and results

| Test run | Result |
|---|---|
| The 27 existing tests, on a scratch copy | 27 passed |
| In this folder | Not run yet: `uv` is not installed here |

The existing tests pass despite the bugs because they check too little. For example, the timeout test checks for 201 but never counts the provider's orders.

## 9. Limitations and worries

- The planned lock and remembered wait work inside one running service. Several at once would need a shared place for both.
- 16 purchases from the lunchtime failures never became orders. Nothing was billed, so there is nothing to repair, but those sales were lost.
- If a confirmed order ever has no matching provider order, the repair will report it, not guess. Our data has no such case.

## 10. Changes from the plan

None yet.

## 11. Final validation

Not done yet.
