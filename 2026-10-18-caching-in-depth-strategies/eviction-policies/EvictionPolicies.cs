var patterns = new (string Name, string Keys)[]
{
    ("hot A,B then a one-off scan", "ABABCDEAB"),
    ("old favourites, new hot pair", "AAABBBCDCDCD"),
};

foreach (var (name, keys) in patterns)
{
    Console.WriteLine($"{name}: {keys}");
    foreach (var policy in new IPolicy[] { new Fifo(3), new Lru(3), new Lfu(3) })
        Console.WriteLine($"  {policy.GetType().Name.ToUpper(),-4} hits={keys.Count(k => policy.Access(k))}");
}

interface IPolicy { bool Access(char key); }

class Fifo(int capacity) : IPolicy
{
    private readonly Queue<char> _queue = new();
    public bool Access(char key)
    {
        if (_queue.Contains(key)) return true;
        if (_queue.Count == capacity) _queue.Dequeue();
        _queue.Enqueue(key);
        return false;
    }
}

class Lru(int capacity) : IPolicy
{
    private readonly LinkedList<char> _order = new();
    public bool Access(char key)
    {
        var hit = _order.Remove(key);
        if (!hit && _order.Count == capacity) _order.RemoveLast();
        _order.AddFirst(key);
        return hit;
    }
}

class Lfu(int capacity) : IPolicy
{
    private readonly Dictionary<char, (int Count, int Added)> _items = new();
    private int _tick;
    public bool Access(char key)
    {
        _tick++;
        if (_items.TryGetValue(key, out var e)) { _items[key] = (e.Count + 1, e.Added); return true; }
        if (_items.Count == capacity)
            _items.Remove(_items.MinBy(kv => (kv.Value.Count, kv.Value.Added)).Key);
        _items[key] = (1, _tick);
        return false;
    }
}
