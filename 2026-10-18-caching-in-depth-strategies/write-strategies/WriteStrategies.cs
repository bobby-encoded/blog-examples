var s = new Store();
s.Db["p1"] = "v1";

Console.WriteLine("-- write-through: cache and DB updated together --");
Console.WriteLine($"write p1=v2   caller waited {s.WriteThrough("p1", "v2")} ms  db writes={s.DbWrites}");
Console.WriteLine($"read  p1 -> {s.Read("p1")}");

Console.WriteLine("-- write-around: DB only, cache entry dropped --");
Console.WriteLine($"write p1=v3   caller waited {s.WriteAround("p1", "v3")} ms  db writes={s.DbWrites}");
Console.WriteLine($"read  p1 -> {s.Read("p1")}");
Console.WriteLine($"read  p1 -> {s.Read("p1")}");

Console.WriteLine("-- write-behind: cache now, DB later --");
for (var views = 1; views <= 3; views++)
    Console.WriteLine($"write views={views}  caller waited {s.WriteBehind("views:home", $"{views}")} ms  db writes={s.DbWrites}");
Console.WriteLine($"flush: {s.Flush()} DB write(s) for 3 cache writes  db writes={s.DbWrites}  db views={s.Db["views:home"]}");
s.WriteBehind("views:home", "4");
s.Crash();
Console.WriteLine($"wrote views=4, then the cache node crashed before the flush. db views={s.Db["views:home"]}");

class Store
{
    public readonly Dictionary<string, string> Db = new();
    private Dictionary<string, string> _cache = new();
    private readonly HashSet<string> _dirty = new();
    public int DbWrites;
    const int SimulatedCacheMs = 1, SimulatedDbMs = 20;

    public int WriteThrough(string key, string value)
    {
        Db[key] = value; DbWrites++;
        _cache[key] = value;
        return SimulatedDbMs + SimulatedCacheMs;
    }

    public int WriteAround(string key, string value)
    {
        Db[key] = value; DbWrites++;
        _cache.Remove(key);
        return SimulatedDbMs + SimulatedCacheMs;
    }

    public int WriteBehind(string key, string value)
    {
        _cache[key] = value;
        _dirty.Add(key);
        return SimulatedCacheMs;
    }

    public int Flush()
    {
        foreach (var key in _dirty) { Db[key] = _cache[key]; DbWrites++; }
        var flushed = _dirty.Count;
        _dirty.Clear();
        return flushed;
    }

    public void Crash() { _cache = new(); _dirty.Clear(); }

    public string Read(string key)
    {
        if (_cache.TryGetValue(key, out var v)) return $"{v} (cache hit, {SimulatedCacheMs} ms)";
        _cache[key] = Db[key];
        return $"{Db[key]} (cache miss, read DB, {SimulatedDbMs + SimulatedCacheMs} ms)";
    }
}
