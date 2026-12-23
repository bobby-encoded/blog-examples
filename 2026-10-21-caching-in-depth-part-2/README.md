# Caching in Depth, Part 2

Code from the post Caching in Depth, Part 2, in the [Caching in Depth series](https://www.bobbyencoded.com/series/caching-in-depth).

You need the .NET 10 SDK or later, Python 3.12 or later, and Node 26 or later for the TypeScript example. Nothing else.

Each folder is one example. Run it from inside the folder:

```bash
dotnet run HttpCache.cs
python3 http_cache.py
node query-cache.mts
```

The `expected-*.txt` files show what each one prints.

| Folder | What it shows |
|---|---|
| `http-cache` | ETags: a 200, then a 304, then a 200 after a change |
| `query-cache` | A small client cache with stale-while-revalidate (TypeScript only) |
| `in-process-cache` | Three reads, one database call |
| `hybrid-cache` | .NET's `HybridCache` and tags (C# only) |
| `two-servers` | Local caches disagree; a shared cache doesn't |
| `output-cache` | Whole responses cached and cleared by tag |

The post's short snippets (Next.js, the service worker, the Redis setup) only make sense inside a real app, so they stay in the post.
