# Caching in Depth, Part 1

Code from the post [Caching in Depth, Part 1](https://www.bobbyencoded.com/blog/2026/10/18/caching-in-depth-strategies).

You need the .NET 10 SDK or later and Python 3.12 or later. Nothing else.

Each folder is one example, in C# and Python. Run it from inside the folder:

```bash
dotnet run ReadStrategies.cs
python3 read_strategies.py
```

`expected-csharp.txt` and `expected-python.txt` show what each one prints.

| Folder | What it shows |
|---|---|
| `read-strategies` | Cache-aside, read-through and refresh-ahead |
| `write-strategies` | Write-through, write-around and write-behind |
| `expiry` | Absolute and sliding expiry |
| `lru` | A small LRU cache |
| `eviction-policies` | FIFO, LRU and LFU compared |
| `memory-cache` | .NET's `MemoryCache` with a size limit (C# only) |
| `invalidation` | TTL, delete on write, tags and events |
| `stampede` | 100 misses at once, with and without single flight |
| `jitter` | Keys expiring together, with and without jitter |
| `memoization` | A recursive function, plain and memoized |
