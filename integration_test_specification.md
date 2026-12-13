# Test specification and results

Meal ordering project, Walid Ajbar and Arthur De Leusse

## 1. How the tests work

Our 12 tests go through the HTTP routes with Flask's test client, so each one covers the whole path of an order, from the route to Orders, Pricing and the data access component, and back through both histories. We wrote the expected results down before running anything, which is the main thing we took from Agathe's €8 story.

Every test resets the data before and after it runs, even if it fails, and creates everything else it needs by itself, so it gives the same verdict alone or with the others. At the start dish 101 costs €12.50, dish 102 costs €6.50, dish 103 is unavailable, there are no orders and the promotion is off. Unless we say otherwise, customer 1 orders from restaurant 1, and every test also checks that both histories show exactly the same thing.

Each test method starts with its ID, like test_I01_enregistrement. I01, I02, I06, I10 and I11 are in tests/test_orders.py, I03, I04, I05 and I07 in tests/test_promotion.py, I08 and I09 in tests/test_menu.py, and I12 in tests/test_history.py.

## 2. Test cases

| ID | What it checks | Starting state | Action | Expected result |
| --- | --- | --- | --- | --- |
| I01 | An accepted order is recorded once and shows on both sides (SF-06, SF-08) | Default | Order 2 × 101 and 1 × 102 | 201 with an order number. Both histories hold this one order, 101 at €12.50 and 102 at €6.50, total €31.50. Menu unchanged. |
| I02 | A refused order records nothing (SF-05.7, SF-07) | One earlier order of 1 × 102 | Order 1 × 101 and 1 × 103 | 409 DISH_UNAVAILABLE with a message. Histories still hold only the earlier order, menu unchanged. |
| I03 | The promotion only applies to new orders (SF-06, SF-09) | Default | Place I01's order, switch the promotion on, place it again | First order €31.50 and unchanged. Second one has 101 at €11.25, total €29.00. Menu still shows €12.50. |
| I04 | The discount is rounded per portion, halves up | Promotion on, 101 at €12.45 | Order 2 × 101 | €11.205 rounds to €11.21, total €22.42. Rounding the whole line would give €22.41. |
| I05 | A past order never changes (SF-09.1, SF-09.2) | Promotion on, one order of 1 × 101 at €11.25 | Switch the promotion off, set 101 to €13.00 | Both histories still show €11.25. |
| I06 | Quantities go up to 99 (SF-05.2) | Default | Order 99 × 102, then 100 × 102 | First one accepted at €643.50, second refused with 400 INVALID_REQUEST and not recorded. |
| I07 | Rounding just below the half cent | Promotion on, 101 at €12.46 | Ask Pricing for 2 × 101 without ordering | €11.214 rounds down to €11.21, total €22.42, nothing recorded. |
| I08 | A menu update changes only that dish, and the next order follows it (SF-03, SF-06.1) | Default | Set 102 to €7.00 and unavailable, order it, make it available, order it again | Only 102 changed on the menu. First order refused with 409, second one recorded at €7.00. |
| I09 | A wrong menu update is refused (SF-03.4, SF-03.9, SF-03.10) | Default | Send a price of -1, a price of 12.5, no availability, then dish 999 | 400 for the first three, 404 for the last. Menu unchanged. |
| I10 | Wrong orders are refused (SF-05, SF-07) | Default | Empty order, quantity 0, quantity true, same dish twice, no dishes, a dish from restaurant 2, unknown customer, unknown restaurant | 400 for the first five, 404 for the last three, always with a message. Histories stay empty. |
| I11 | A body we cannot read gets a clear error (HTTP contract) | Default | Send plain text, then broken JSON | 415, then 400. Histories stay empty. |
| I12 | Each side only sees its own orders, newest first (SF-08) | Default | Customer 1 orders twice from restaurant 1, customer 2 once from restaurant 2 | Customer 1 and restaurant 1 see their two orders, newest first. Customer 2 sees one, customer 3 an empty list, and customer 99 gets 404. |

## 3. Why these cases

I01 to I04 come from Workshop 2, I05 to I07 are the ones we added in cycle 2 for past orders and for values on either side of a limit, and I08 to I12 cover the menu update and the refusals nothing tested yet. We always check the error code as well as the status, because an order can be refused for the wrong reason. For example an empty order sent by mistake in I02 would also be refused, but with INVALID_REQUEST, so the test would fail.

If the discount calculation changes, we would rerun I03, I04 and I07, which use it directly, and I05, which would show if past orders started being recalculated. Then with the promotion off, I01 checks that a normal order is still charged the list price, and I02 that a refusal still leaves nothing behind. To be honest the whole suite takes less than a second, so in practice we just run all of it.

These tests do not open a browser, so we checked the pages by hand (section 5). They also do not cover two orders sent at the same time, which the project leaves out, and since dish 101 only exists at restaurant 1, nothing proves the promotion would ignore a dish 101 somewhere else.

## 4. Test runs

Runs 1 to 8 were done on 12 December 2026 and run 9 on 13 December, with Python 3.12.7 and Flask 3.1.3. In v1 Pricing always charges the menu price, v2 adds the promotion, and v3 is the version we are submitting, the same code as v2 split into folders.

| Run | Version | Cases | Verdict | What we observed | Next action |
| --- | --- | --- | --- | --- | --- |
| 1 | v1 | I01, then I02, each alone | Pass | Order recorded at €31.50 on both sides, the refused one left nothing. | Run everything. |
| 2 | v1 | All 12 | 8 pass, 4 fail | I03, I04, I05 and I07 fail because nothing reads the promotion yet, so I03's second order is still €31.50 instead of €29.00. The other 8 are our baseline. | Check that I01 can catch a wrong total. |
| 3 | v1 with a mistake added on purpose | I01 | Fail | Counting each price once whatever the quantity gives €19.00 instead of €31.50, on both sides. | Remove the mistake. |
| 4 | v1 | I01, I02 | Pass | Same as run 1. | Add the promotion to Pricing. |
| 5 | v2 | All 12 | Pass | I03's second order is now €29.00 and the first one has not moved. | Check that I04 can catch a wrong rounding. |
| 6 | v2 using Python's round() | I04 | Fail | €11.20 a portion instead of €11.21, because round() sends halves to the nearest even number. | Put our rounding back. |
| 7 | v2 rounding the whole line | I04 | Fail | €22.41 instead of €22.42. | Put our rounding back. |
| 8 | v2 | All 12, then each alone | Pass | Same verdicts both ways, so no test depends on another. | Split the code and tests into folders. |
| 9 | v3 | All 12, each alone, each file | Pass | Same verdicts as run 8. | None. |

Run 3 is the one we find the most interesting. Both histories agreed on €19.00, so a test that only compared the two sides would have passed, which is exactly what happened to Agathe's colleague. Run 9 follows the preparatory refactoring idea from the lecture, since the same tests passing before and after the move tells us the behaviour did not change.

## 5. Checks in the browser

On v2 we placed an order of 2 Vegetable bowls and 1 Soup and saw €31.50 on both pages. Making the Soup unavailable while it was in a cart gave the message 'Soup is unavailable.' and kept the cart (SF-07.5). Changing the bowl to €13.00 showed on the customer page while order 1 kept €12.50, changing customer emptied the cart (SF-04.5), and with the promotion on the same order came to €29.00 on both sides. On v3 we placed the first order again to check the pages still worked after the move.

## 6. What is left

All tests pass on the version we submit and we have no open discrepancy. There is one thing a customer could find strange though. With the promotion on, the cart still shows the total at list price, €31.50 in our example, and the customer only sees €29.00 once the order is placed. This follows what Agathe asked for, since the menu keeps its list prices and the cart total is only indicative (SF-04.6), and the pages were not ours to change. We still think customers should be told about the discount before they order.
