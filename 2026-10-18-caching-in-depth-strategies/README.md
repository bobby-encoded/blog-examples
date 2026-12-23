# Caching in depth, part 1: every caching strategy, and when to use which

The code from the post
[Caching in Depth, Part 1](https://www.bobbyencoded.com/blog/2026/10/18/caching-in-depth-strategies), as files you
can run. Each example has a C# version and a Python version, and the output each one printed is saved beside it.

## What you need

- The .NET 10 SDK or later. The C# files are file-based apps: `dotnet run File.cs` builds and runs one file, no
  project needed. `memory-cache/MemoryCache.cs` pulls in one NuGet package through its `#:package` line.
- Python 3.12 or later. Only the standard library is used.

No Docker, no Redis, no API key. The caches, databases and clocks are in-memory stand-ins, so every run prints the
same thing.

## Run it

Each folder is one section of the post. From inside a folder:

```bash
dotnet run ReadStrategies.cs
python3 read_strategies.py
```

| Folder | Section of the post | What it shows |
|---|---|---|
| `read-strategies` | Read strategies: who fills the cache | cache-aside, read-through and refresh-ahead over a fake clock |
| `write-strategies` | Write strategies: when does the database get the write | write-through, write-around and write-behind, with simulated costs of 1 ms for the cache and 20 ms for the database |
| `expiry` | Expiry and eviction | absolute, sliding, and sliding with a cap |
| `lru` | Expiry and eviction | a small LRU cache |
| `eviction-policies` | Expiry and eviction | FIFO, LRU and LFU on two access patterns, one with a one-off scan |
| `memory-cache` | Expiry and eviction | .NET's `MemoryCache` with a size limit (C# only) |
| `invalidation` | Invalidation: the hard one | TTL only, delete on write, tag bumps and event-driven invalidation |
| `stampede` | Failure modes and their fixes | 100 concurrent misses, with and without a single flight |
| `jitter` | Failure modes and their fixes | keys expiring together, with and without TTL jitter |
| `memoization` | Memoization is not data caching | a recursive function, plain and memoized |

## What it prints

Each folder has `expected-csharp.txt` and `expected-python.txt` (only the C# one in `memory-cache`), the output
the files printed. It's the same output the post shows.

The code is the same as in the post.
