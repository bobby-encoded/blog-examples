using System.Collections.Concurrent;

var db = new SlowDb();

var naive = new ConcurrentDictionary<string, string>();
async Task<string> GetNaive(string key)
{
    if (naive.TryGetValue(key, out var v)) return v;
    return naive[key] = await db.Load(key);
}

var inFlight = new ConcurrentDictionary<string, Lazy<Task<string>>>();
var coalesced = new ConcurrentDictionary<string, string>();
async Task<string> GetSingleFlight(string key)
{
    if (coalesced.TryGetValue(key, out var v)) return v;
    var load = inFlight.GetOrAdd(key, k => new Lazy<Task<string>>(() => db.Load(k)));
    try { return coalesced[key] = await load.Value; }
    finally { inFlight.TryRemove(key, out _); }
}

await Task.WhenAll(Enumerable.Range(0, 100).Select(_ => GetNaive("home-page")));
Console.WriteLine($"naive:         100 requests -> {db.Calls} DB calls");

db.Calls = 0;
await Task.WhenAll(Enumerable.Range(0, 100).Select(_ => GetSingleFlight("home-page")));
Console.WriteLine($"single-flight: 100 requests -> {db.Calls} DB call");

class SlowDb
{
    public int Calls;
    public async Task<string> Load(string key)
    {
        Interlocked.Increment(ref Calls);
        await Task.Delay(100);
        return $"<html for {key}>";
    }
}
