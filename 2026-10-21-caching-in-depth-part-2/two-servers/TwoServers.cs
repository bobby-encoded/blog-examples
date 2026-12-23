var database = new Dictionary<string, decimal> { ["product:1"] = 39.0m };
var sharedL2 = new Dictionary<string, decimal>();

foreach (var useShared in new[] { false, true })
{
    database["product:1"] = 39.0m;
    sharedL2.Clear();
    var a = new AppInstance(database, sharedL2, useShared);
    var b = new AppInstance(database, sharedL2, useShared);
    a.GetPrice("product:1"); b.GetPrice("product:1");
    a.UpdatePrice("product:1", 29.0m);
    Console.WriteLine($"{(useShared ? "shared cache" : "local caches")}: A says {a.GetPrice("product:1")}, B says {b.GetPrice("product:1")}");
}

class AppInstance(Dictionary<string, decimal> db, Dictionary<string, decimal> shared, bool useShared)
{
    private readonly Dictionary<string, decimal> _local = new();
    private Dictionary<string, decimal> Store => useShared ? shared : _local;

    public decimal GetPrice(string key)
    {
        if (!Store.TryGetValue(key, out var price))
            Store[key] = price = db[key];
        return price;
    }

    public void UpdatePrice(string key, decimal price)
    {
        db[key] = price;
        Store.Remove(key);
    }
}
