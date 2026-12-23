var db = new Dictionary<string, string> { ["p1"] = "$10", ["p2"] = "$20", ["p3"] = "$30" };

var cache = new Dictionary<string, (string Value, double ExpiresAt)>();
double now = 0;
string Get(string key)
{
    if (cache.TryGetValue(key, out var e) && e.ExpiresAt > now) return e.Value;
    cache[key] = (db[key], now + 60);
    return db[key];
}
Get("p1");
db["p1"] = "$12";
now = 30; Console.WriteLine($"ttl only        t=30 p1={Get("p1")}  (stale)");
now = 61; Console.WriteLine($"ttl only        t=61 p1={Get("p1")}  (fresh after expiry)");

db["p1"] = "$13";
cache.Remove("p1");
Console.WriteLine($"delete on write p1={Get("p1")}");

var tagVersion = new Dictionary<string, int> { ["catalog"] = 1 };
var tagged = new Dictionary<string, string>();
var dbReads = 0;
string GetTagged(string id)
{
    var key = $"catalog:v{tagVersion["catalog"]}:{id}";
    if (tagged.TryGetValue(key, out var v)) return v;
    dbReads++;
    return tagged[key] = db[id];
}
foreach (var id in new[] { "p1", "p2", "p3" }) GetTagged(id);
db["p2"] = "$22"; db["p3"] = "$33";
tagVersion["catalog"]++;
Console.WriteLine($"tag bump        p2={GetTagged("p2")} p3={GetTagged("p3")}  db reads={dbReads}  keys held={tagged.Count}");

var bus = new Bus();
var nodeA = new Node("A", db, bus);
var nodeB = new Node("B", db, bus);
nodeB.Get("p2");
nodeA.Update("p2", "$25");
Console.WriteLine($"event-driven    node B p2={nodeB.Get("p2")}");

class Bus
{
    private readonly List<Action<string>> _subscribers = new();
    public void Subscribe(Action<string> handler) => _subscribers.Add(handler);
    public void Publish(string key) { foreach (var s in _subscribers) s(key); }
}

class Node
{
    private readonly Dictionary<string, string> _local = new();
    private readonly Dictionary<string, string> _db;
    private readonly Bus _bus;
    public Node(string name, Dictionary<string, string> db, Bus bus)
    {
        (_db, _bus) = (db, bus);
        bus.Subscribe(key => { if (_local.Remove(key)) Console.WriteLine($"                node {name} dropped {key}"); });
    }
    public string Get(string key) => _local.TryGetValue(key, out var v) ? v : _local[key] = _db[key];
    public void Update(string key, string value) { _db[key] = value; _bus.Publish(key); }
}
