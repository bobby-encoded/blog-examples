#:package Microsoft.Extensions.Caching.Memory@10.0.0
using Microsoft.Extensions.Caching.Memory;

using var cache = new MemoryCache(new MemoryCacheOptions { SizeLimit = 2 });
cache.Set("a", 1, new MemoryCacheEntryOptions { Size = 1 });
cache.Set("b", 2, new MemoryCacheEntryOptions { Size = 1 });
cache.Set("c", 3, new MemoryCacheEntryOptions { Size = 1 });
Console.WriteLine($"a={cache.TryGetValue("a", out _)} b={cache.TryGetValue("b", out _)} c={cache.TryGetValue("c", out _)}");
try { cache.Set("d", 4); } catch (InvalidOperationException ex) { Console.WriteLine($"no Size: {ex.GetType().Name}"); }
