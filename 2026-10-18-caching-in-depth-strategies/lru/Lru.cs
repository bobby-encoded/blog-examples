var lru = new LruCache<string, int>(capacity: 3);
lru.Put("a", 1); lru.Put("b", 2); lru.Put("c", 3);
lru.TryGet("a", out _);
lru.Put("d", 4);
Console.WriteLine($"keys, most recent first: {string.Join(", ", lru.Keys)}");
Console.WriteLine($"has b? {lru.TryGet("b", out _)}");

class LruCache<TKey, TValue>(int capacity) where TKey : notnull
{
    private readonly Dictionary<TKey, LinkedListNode<(TKey Key, TValue Value)>> _map = new();
    private readonly LinkedList<(TKey Key, TValue Value)> _order = new();

    public IEnumerable<TKey> Keys => _order.Select(n => n.Key);

    public bool TryGet(TKey key, out TValue value)
    {
        if (_map.TryGetValue(key, out var node))
        {
            _order.Remove(node);
            _order.AddFirst(node);
            value = node.Value.Value;
            return true;
        }
        value = default!;
        return false;
    }

    public void Put(TKey key, TValue value)
    {
        if (_map.TryGetValue(key, out var existing)) _order.Remove(existing);
        else if (_map.Count == capacity)
        {
            _map.Remove(_order.Last!.Value.Key);
            _order.RemoveLast();
        }
        _map[key] = _order.AddFirst((key, value));
    }
}
