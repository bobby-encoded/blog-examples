#:sdk Microsoft.NET.Sdk.Web
#:property PublishAot=false
using Microsoft.AspNetCore.OutputCaching;

var builder = WebApplication.CreateBuilder();
builder.Logging.ClearProviders();
builder.Services.AddOutputCache(o =>
{
    o.AddPolicy("Catalog", p => p
        .Expire(TimeSpan.FromMinutes(10))
        .SetVaryByQuery("page")
        .Tag("catalog"));
});
var app = builder.Build();
app.Urls.Add("http://127.0.0.1:0");
app.UseOutputCache();

var handlerRuns = 0;
var price = 39.0m;

app.MapGet("/products", (int page) =>
{
    Interlocked.Increment(ref handlerRuns);
    return Results.Ok(new { page, price });
}).CacheOutput("Catalog");

app.MapPost("/products/1/price/{newPrice}", async (decimal newPrice, IOutputCacheStore store, CancellationToken ct) =>
{
    price = newPrice;
    await store.EvictByTagAsync("catalog", ct);
    return Results.NoContent();
});

await app.StartAsync();
using var http = new HttpClient { BaseAddress = new Uri(app.Urls.First()) };

Console.WriteLine(await http.GetStringAsync("/products?page=1") + $"  handler runs: {handlerRuns}");
Console.WriteLine(await http.GetStringAsync("/products?page=1") + $"  handler runs: {handlerRuns}");
Console.WriteLine(await http.GetStringAsync("/products?page=2") + $"  handler runs: {handlerRuns}");
await http.PostAsync("/products/1/price/29", null);
Console.WriteLine(await http.GetStringAsync("/products?page=1") + $"  handler runs: {handlerRuns}");
await app.StopAsync();
