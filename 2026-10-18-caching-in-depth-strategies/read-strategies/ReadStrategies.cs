var clock = new FakeClock();
var db = new FakeDb(new() { ["p1"] = "Widget $10" });
const double Ttl = 60;

var asideCache = new Dictionary<string, (string Value, double ExpiresAt)>();
string GetCacheAside(string key)
{
    if (asideCache.TryGetValue(key, out var e) && e.ExpiresAt > clock.Now) return e.Value;
    var value = db.Read(key);
    asideCache[key] = (value, clock.Now + Ttl);
    return value;
}

var readThrough = new ReadThroughCache(db.Read, clock, Ttl);

var refreshAhead = new RefreshAheadCache(db.Read, clock, Ttl, refreshAfter: 0.75);

foreach (var (name, get) in new (string, Func<string, string>)[]
         { ("cache-aside", GetCacheAside), ("read-through", readThrough.Get), ("refresh-ahead", refreshAhead.Get) })
{
    clock.Now = 0; db.Reads = 0;
    Console.WriteLine($"-- {name} (ttl {Ttl}s) --");
    foreach (var t in new double[] { 0, 10, 50, 70 })
    {
        clock.Now = t;
        var before = db.Reads;
        var value = get("p1");
        Console.WriteLine($"t={t,3}s  get p1 -> {value}  {(db.Reads > before ? "MISS" : "hit ")}  db reads={db.Reads}");
        if (name == "refresh-ahead" && refreshAhead.RunBackgroundRefreshes() is var n and > 0)
            Console.WriteLine($"         background refresh ran ({n})  db reads={db.Reads}");
    }
}

class FakeClock { public double Now; }

class FakeDb(Dictionary<string, string> rows)
{
    public int Reads;
    public string Read(string key) { Reads++; return rows[key]; }
}

class ReadThroughCache(Func<string, string> loader, FakeClock clock, double ttl)
{
    private readonly Dictionary<string, (string Value, double ExpiresAt)> _items = new();

    public string Get(string key)
    {
        if (_items.TryGetValue(key, out var e) && e.ExpiresAt > clock.Now) return e.Value;
        var value = loader(key);
        _items[key] = (value, clock.Now + ttl);
        return value;
    }
}

class RefreshAheadCache(Func<string, string> loader, FakeClock clock, double ttl, double refreshAfter)
{
    private readonly Dictionary<string, (string Value, double LoadedAt)> _items = new();
    private readonly Queue<string> _pending = new();
    private readonly HashSet<string> _scheduled = new();

    public string Get(string key)
    {
        if (_items.TryGetValue(key, out var e) && clock.Now - e.LoadedAt < ttl)
        {
            if (clock.Now - e.LoadedAt >= ttl * refreshAfter && _scheduled.Add(key))
                _pending.Enqueue(key);
            return e.Value;
        }
        var value = loader(key);
        _items[key] = (value, clock.Now);
        return value;
    }

    public int RunBackgroundRefreshes()
    {
        var count = 0;
        while (_pending.TryDequeue(out var key))
        {
            _items[key] = (loader(key), clock.Now);
            _scheduled.Remove(key);
            count++;
        }
        return count;
    }
}
