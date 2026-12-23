#:package Microsoft.Extensions.Caching.Memory@10.0.0
using Microsoft.Extensions.Caching.Memory;

var cache = new MemoryCache(new MemoryCacheOptions { SizeLimit = 1_000 });
var dbCalls = 0;

async Task<Product> GetProduct(int id) =>
    (await cache.GetOrCreateAsync($"product:{id}", async entry =>
    {
        entry.AbsoluteExpirationRelativeToNow = TimeSpan.FromMilliseconds(200);
        entry.Size = 1;
        Interlocked.Increment(ref dbCalls);
        await Task.Delay(10);
        return new Product(id, 39.0m);
    }))!;

await GetProduct(1); await GetProduct(1); await GetProduct(1);
Console.WriteLine($"3 reads, db calls: {dbCalls}");
await Task.Delay(250);
await GetProduct(1);
Console.WriteLine($"after expiry, db calls: {dbCalls}");
cache.Remove("product:1");
await GetProduct(1);
Console.WriteLine($"after Remove, db calls: {dbCalls}");

dbCalls = 0;
cache.Remove("product:1");
await Task.WhenAll(Enumerable.Range(0, 10).Select(_ => GetProduct(1)));
Console.WriteLine($"10 concurrent misses, db calls: {dbCalls}");

record Product(int Id, decimal Price);
