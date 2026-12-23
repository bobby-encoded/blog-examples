using System.Collections.Concurrent;

var calls = 0;
long Fib(int n) { calls++; return n < 2 ? n : Fib(n - 1) + Fib(n - 2); }
Console.WriteLine($"plain fib(25)    = {Fib(25)}  calls={calls}");

var memo = new ConcurrentDictionary<int, Lazy<long>>();
long FibMemo(int n) => memo.GetOrAdd(n, k => new Lazy<long>(() =>
{
    calls++;
    return k < 2 ? k : FibMemo(k - 1) + FibMemo(k - 2);
})).Value;

calls = 0;
Console.WriteLine($"memoized fib(25) = {FibMemo(25)}  calls={calls}  entries={memo.Count}");

var prices = new Dictionary<string, int> { ["p1"] = 10 };
var priceMemo = new ConcurrentDictionary<string, int>();
int GetPrice(string id) => priceMemo.GetOrAdd(id, k => prices[k]);
GetPrice("p1");
prices["p1"] = 12;
Console.WriteLine($"price after update: {GetPrice("p1")}  (stale forever, nothing ever removes it)");
