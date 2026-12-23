var rng = new Random(42);

int WorstSecond(Func<double> ttl) =>
    Enumerable.Range(0, 1000).Select(_ => (int)ttl()).GroupBy(t => t).Max(g => g.Count());
Console.WriteLine($"no jitter:     worst second has {WorstSecond(() => 300)} keys expiring");
Console.WriteLine($"+/-10% jitter: worst second has {WorstSecond(() => 300 * (0.9 + 0.2 * rng.NextDouble()))} keys expiring");

bool ShouldRefresh(double now, double expiry, double delta, double beta = 1.0) =>
    now - delta * beta * Math.Log(1 - rng.NextDouble()) >= expiry;

for (var trial = 1; trial <= 5; trial++)
{
    var t = Enumerable.Range(0, 601).Select(i => i / 10.0).First(now => ShouldRefresh(now, expiry: 60, delta: 2));
    Console.WriteLine($"xfetch trial {trial}: the read at t={t:0.0}s refreshes early{(t < 60 ? "" : " (no: plain expiry)")}");
}

var dbCalls = 0;
string? LoadUser(int id) { dbCalls++; return id == 1 ? "Ada" : null; }

var cache = new Dictionary<int, string?>();
string? GetUser(int id)
{
    if (cache.TryGetValue(id, out var cached)) return cached;
    return cache[id] = LoadUser(id);
}
for (var i = 0; i < 5; i++) LoadUser(999);
Console.WriteLine($"no negative cache:   5 lookups for user 999 -> {dbCalls} DB calls");
dbCalls = 0;
for (var i = 0; i < 5; i++) GetUser(999);
Console.WriteLine($"with negative cache: 5 lookups for user 999 -> {dbCalls} DB call");
