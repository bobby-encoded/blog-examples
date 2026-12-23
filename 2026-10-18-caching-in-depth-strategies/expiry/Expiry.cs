var reads = new double[] { 20, 40, 60, 80 };
var policies = new (string Name, Entry Entry)[]
{
    ("absolute 30s", new Entry(Absolute: 30, Sliding: null)),
    ("sliding 30s", new Entry(Absolute: null, Sliding: 30)),
    ("sliding 30s, capped at 60s", new Entry(Absolute: 60, Sliding: 30)),
};

foreach (var (name, entry) in policies)
{
    var line = $"{name,-28}";
    foreach (var t in reads) line += $" t={t}:{(entry.TryRead(t) ? "hit " : "MISS")}";
    Console.WriteLine(line);
}

class Entry(double? Absolute, double? Sliding)
{
    private double _lastAccess = 0;
    private bool _expired;

    public bool TryRead(double now)
    {
        if (_expired) return false;
        if (now >= Absolute || now - _lastAccess >= Sliding) { _expired = true; return false; }
        _lastAccess = now;
        return true;
    }
}
