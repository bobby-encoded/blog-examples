#:sdk Microsoft.NET.Sdk.Web
#:property PublishAot=false
#:package Microsoft.Extensions.Caching.Hybrid@10.0.0
using Microsoft.Extensions.Caching.Hybrid;

var builder = WebApplication.CreateBuilder();
builder.Logging.ClearProviders();
builder.Services.AddHybridCache(o => o.DefaultEntryOptions = new HybridCacheEntryOptions
{
    Expiration = TimeSpan.FromMinutes(5),
    LocalCacheExpiration = TimeSpan.FromMinutes(1)
});
using var app = builder.Build();
var cache = app.Services.GetRequiredService<HybridCache>();

var dbCalls = 0;
async ValueTask<Product> LoadProduct(int id, CancellationToken ct)
{
    Interlocked.Increment(ref dbCalls);
    await Task.Delay(50, ct);
    return new Product(id, "Desk lamp", 39.0m);
}

ValueTask<Product> GetProduct(int id) =>
    cache.GetOrCreateAsync($"product:{id}", id, (id, ct) => LoadProduct(id, ct),
        tags: ["products", "category:lighting"]);

await Task.WhenAll(Enumerable.Range(0, 10).Select(_ => GetProduct(1).AsTask()));
Console.WriteLine($"10 concurrent misses, db calls: {dbCalls}");

await GetProduct(1);
Console.WriteLine($"another read, db calls: {dbCalls}");

await GetProduct(2);
Console.WriteLine($"product 2, db calls: {dbCalls}");

await cache.RemoveByTagAsync("category:lighting");
await GetProduct(1); await GetProduct(2);
Console.WriteLine($"after RemoveByTagAsync, db calls: {dbCalls}");

record Product(int Id, string Name, decimal Price);
