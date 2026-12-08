# Open questions for spec 001

Raised by the session that built the feature. None of them is decided yet, and the code does what is noted beside
each one.

1. **A test with no rule.** The plan says test names start with a rule ID, but the first task's test (build an
   `Item`) covers no rule. It is named `test_types_item_keeps_its_fields_and_defaults`.
2. **The year in the examples.** The table gives days and months only. The tests use 2026. The day counts are the
   same in any year.
3. **The text of the errors.** Rule R0 says to raise an error and the plan says `ValueError`. Neither gives the
   wording. The tests check the type only.
4. **Amounts that are not whole numbers.** R0 covers negative amounts. It says nothing about a price passed as a
   decimal or as nothing at all. The code does not check, so a decimal price would give a decimal refund.
5. **Matching the reason.** "Exactly one of" was read as an exact match, so `"Damaged"` raises an error.
6. **A date with a time attached.** The spec says calendar days. The code does not reject a date-and-time value.
7. **Which bad input is reported first.** With several bad inputs at once the code checks the reason, the price, the
   shipping share, then the dates.
