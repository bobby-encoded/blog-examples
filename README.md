# Blog examples

Runnable code for posts on [bobbyencoded.com](https://www.bobbyencoded.com). One folder for each post that has an
example. A folder is named with the post's date and its slug, so the two are easy to match:

```
<post date>-<post slug>/        the example for /blog/<yyyy>/<mm>/<dd>/<post slug>
```

| Folder | Post | What it is |
|---|---|---|
| [`2026-09-30-arch-practice-organizing-code`](2026-09-30-arch-practice-organizing-code/) | Organizing the Code: Modular Monolith, Clean Architecture and Vertical Slices | The post's three patterns as files, in C# and Python, with the output each one prints |
| [`2026-10-18-caching-in-depth-strategies`](2026-10-18-caching-in-depth-strategies/) | Caching in Depth, Part 1: Every Caching Strategy, and When to Use Which | Read and write strategies, expiry, eviction, invalidation, stampedes and memoization, in C# and Python, with the output each one prints |
| [`2026-10-21-caching-in-depth-part-2`](2026-10-21-caching-in-depth-part-2/) | Caching in Depth, Part 2 | The post's runnable examples: HTTP caching, a client cache, in-process, hybrid, distributed and output caching |
| [`2026-12-08-spec-driven-development`](2026-12-08-spec-driven-development/) | Spec-driven development, tried on one small feature | A spec, a plan and a task list, the code a fresh agent session built from them, and the checks it was held to |

Each folder has its own README with what you need and how to run it. Nothing here needs a cloud account or an API
key unless a folder's README says so.
