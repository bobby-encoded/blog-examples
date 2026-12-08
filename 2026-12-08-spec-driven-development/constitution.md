# Project principles

These hold for every feature. A plan or a change that breaks one of them is wrong, however good it looks.

1. Money is a whole number of cents. No floating point anywhere near an amount.
2. Dates are passed in. No function reads the clock.
3. Every rule in a spec has at least one test that names it by its ID.
4. Standard library only. No new dependency without asking.
5. Small functions with clear names, and no comments in code.
6. If the spec doesn't say, stop and ask. Don't guess, and don't add behaviour nobody asked for.
