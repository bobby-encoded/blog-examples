#:property PublishAot=false
using System.Reflection;

// Composition root: each module registers itself; modules only see each other's contracts.
var inventory = Inventory.InventoryModule.Create(new() { ["SKU-1"] = 5, ["SKU-2"] = 0 });
var orders = Orders.OrdersModule.Create(inventory);

Console.WriteLine(orders.PlaceOrder("SKU-1", 2));
Console.WriteLine(orders.PlaceOrder("SKU-2", 1));
Console.WriteLine($"SKU-1 left: {inventory.Available("SKU-1")}");

// An architecture test: no type in one module may touch another module's Internal namespace.
foreach (var v in BoundaryCheck.Violations(typeof(Program).Assembly, ["Orders", "Inventory"]))
    Console.WriteLine($"BOUNDARY VIOLATION: {v}");

namespace Inventory.Contracts
{
    // The module's front door. Other modules depend on this, never on Internal.
    public interface IInventoryApi
    {
        bool TryReserve(string sku, int quantity);
        int Available(string sku);
    }
}

namespace Inventory
{
    public static class InventoryModule
    {
        public static Contracts.IInventoryApi Create(Dictionary<string, int> stock) =>
            new Internal.InventoryService(new Internal.StockTable(stock));
    }
}

namespace Inventory.Internal
{
    sealed class StockTable(Dictionary<string, int> rows)
    {
        public Dictionary<string, int> Rows { get; } = rows;  // Inventory's own tables
    }

    sealed class InventoryService(StockTable table) : Contracts.IInventoryApi
    {
        public bool TryReserve(string sku, int quantity)
        {
            if (table.Rows.GetValueOrDefault(sku) < quantity) return false;
            table.Rows[sku] -= quantity;
            return true;
        }
        public int Available(string sku) => table.Rows.GetValueOrDefault(sku);
    }
}

namespace Orders.Contracts
{
    public interface IOrdersApi { string PlaceOrder(string sku, int quantity); }
}

namespace Orders
{
    public static class OrdersModule
    {
        public static Contracts.IOrdersApi Create(Inventory.Contracts.IInventoryApi inventory) =>
            new Internal.OrderService(inventory);
    }
}

namespace Orders.Internal
{
    sealed class OrderService(Inventory.Contracts.IInventoryApi inventory) : Contracts.IOrdersApi
    {
        private int _next = 1;
        public string PlaceOrder(string sku, int quantity) =>
            inventory.TryReserve(sku, quantity)
                ? $"order {_next++} placed: {quantity} x {sku}"
                : $"rejected: {sku} out of stock";
    }

    // A shortcut someone took: reading Inventory's table directly.
    sealed class StockReport(Inventory.Internal.StockTable table)
    {
        public int Total => table.Rows.Values.Sum();
    }
}

static class BoundaryCheck
{
    // Real projects use NetArchTest or ArchUnitNET; this is the idea in a dozen lines.
    public static IEnumerable<string> Violations(Assembly assembly, string[] modules)
    {
        string? ModuleOf(Type t) => modules.FirstOrDefault(m => t.Namespace?.StartsWith(m) == true);

        foreach (var type in assembly.GetTypes())
        {
            if (ModuleOf(type) is not { } owner) continue;
            var deps = type.GetConstructors(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance)
                .SelectMany(c => c.GetParameters()).Select(p => p.ParameterType).Distinct();
            foreach (var dep in deps)
                if (ModuleOf(dep) is { } other && other != owner && dep.Namespace == other + ".Internal")
                    yield return $"{type.FullName} -> {dep.FullName}";
        }
    }
}
