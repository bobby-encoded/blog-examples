// Composition root (the outermost ring): the only place that knows every concrete type.
var repo = new InMemoryInvoiceRepository();
repo.Save(new Invoice("INV-1", 120m));
var payInvoice = new PayInvoice(repo, new ConsoleReceiptSender());

Console.WriteLine(payInvoice.Handle("INV-1", 100m));
Console.WriteLine(payInvoice.Handle("INV-1", 50m));
Console.WriteLine(payInvoice.Handle("INV-1", 20m));
Console.WriteLine(payInvoice.Handle("INV-9", 10m));

// ---- Domain: business rules, no framework, no I/O ----
sealed class Invoice(string id, decimal total)
{
    public string Id { get; } = id;
    public decimal Total { get; } = total;
    public decimal Paid { get; private set; }
    public bool IsSettled => Paid == Total;

    public void Pay(decimal amount)
    {
        if (amount <= 0) throw new InvalidOperationException("amount must be positive");
        if (Paid + amount > Total) throw new InvalidOperationException($"overpayment: {Total - Paid} outstanding");
        Paid += amount;
    }
}

// ---- Application: use cases + the ports they need (interfaces owned by the inner ring) ----
interface IInvoiceRepository { Invoice? Find(string id); void Save(Invoice invoice); }
interface IReceiptSender { void Send(Invoice invoice); }

sealed class PayInvoice(IInvoiceRepository invoices, IReceiptSender receipts)
{
    public string Handle(string invoiceId, decimal amount)
    {
        var invoice = invoices.Find(invoiceId);
        if (invoice is null) return $"{invoiceId}: not found";
        try { invoice.Pay(amount); }
        catch (InvalidOperationException e) { return $"{invoiceId}: rejected, {e.Message}"; }
        invoices.Save(invoice);
        if (invoice.IsSettled) receipts.Send(invoice);
        return $"{invoiceId}: paid {amount}, {invoice.Total - invoice.Paid} left";
    }
}

// ---- Infrastructure: adapters that implement the ports (swap for SQL, email, etc.) ----
sealed class InMemoryInvoiceRepository : IInvoiceRepository
{
    private readonly Dictionary<string, Invoice> _rows = [];
    public Invoice? Find(string id) => _rows.GetValueOrDefault(id);
    public void Save(Invoice invoice) => _rows[invoice.Id] = invoice;
}

sealed class ConsoleReceiptSender : IReceiptSender
{
    public void Send(Invoice invoice) => Console.WriteLine($"  [receipt] {invoice.Id} settled");
}
