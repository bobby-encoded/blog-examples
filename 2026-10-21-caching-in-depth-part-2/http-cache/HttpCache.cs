#:sdk Microsoft.NET.Sdk.Web
#:property PublishAot=false
using System.Net.Http.Headers;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;

var builder = WebApplication.CreateBuilder();
builder.Logging.ClearProviders();
var app = builder.Build();
app.Urls.Add("http://127.0.0.1:0");

var products = new List<Product> { new(1, "Desk lamp", 39.0m) };

app.MapGet("/api/products", (HttpContext ctx) =>
{
    var json = JsonSerializer.Serialize(products);
    var etag = $"\"{Convert.ToHexString(SHA256.HashData(Encoding.UTF8.GetBytes(json)))[..16].ToLowerInvariant()}\"";
    ctx.Response.Headers.CacheControl = "no-cache";
    ctx.Response.Headers.ETag = etag;
    if (ctx.Request.Headers.IfNoneMatch == etag)
        return Results.StatusCode(StatusCodes.Status304NotModified);
    return Results.Text(json, "application/json");
});

app.MapGet("/static/app.3f9a1c.js", (HttpContext ctx) =>
{
    ctx.Response.Headers.CacheControl = "public, max-age=31536000, immutable";
    return Results.Text("console.log('hi')", "text/javascript");
});

await app.StartAsync();
using var http = new HttpClient { BaseAddress = new Uri(app.Urls.First()) };

async Task<(int Status, string? ETag, int Bytes, string CacheControl)> Get(string path, string? etag = null)
{
    var req = new HttpRequestMessage(HttpMethod.Get, path);
    if (etag is not null) req.Headers.IfNoneMatch.Add(EntityTagHeaderValue.Parse(etag));
    var res = await http.SendAsync(req);
    var body = await res.Content.ReadAsByteArrayAsync();
    return ((int)res.StatusCode, res.Headers.ETag?.Tag, body.Length, res.Headers.CacheControl?.ToString() ?? "");
}

var first = await Get("/api/products");
Console.WriteLine(first);
Console.WriteLine(await Get("/api/products", first.ETag));
products[0] = products[0] with { Price = 35.0m };
Console.WriteLine(await Get("/api/products", first.ETag));
Console.WriteLine(await Get("/static/app.3f9a1c.js"));
await app.StopAsync();

record Product(int Id, string Name, decimal Price);
