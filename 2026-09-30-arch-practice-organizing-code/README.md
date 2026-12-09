# Organizing the code: modular monolith, clean architecture, vertical slices

The code from the post
[Organizing the Code](https://www.bobbyencoded.com/blog/2026/09/30/arch-practice-organizing-code), as files you can
run. Each pattern has a C# version and a Python version, and the output each one printed is saved beside it.

## What you need

- The .NET 11 SDK. The C# files are file-based apps: `dotnet run File.cs` builds and runs one file, no project needed.
- Python 3.15. Only the standard library is used.

No Docker, no packages, no API key.

## Run it

**Modular monolith.** Two modules, orders and inventory. Orders may use inventory's public API and nothing else.

```bash
cd modular-monolith/csharp && dotnet run Shop.cs
cd modular-monolith/python && python3 main.py
cd modular-monolith/python && python3 check_boundaries.py     # exits 1: it finds the shortcut in orders/report.py
```

The C# file prints the boundary violation as its last line. In Python the check is a separate script, the kind you
run in a pipeline so that a shortcut across the wall fails the build.

**Clean architecture.** One use case, paying an invoice, with its ports and adapters. The Python file also runs a
test that needs no database and no mail server.

```bash
cd clean-architecture && dotnet run PayInvoice.cs
cd clean-architecture && python3 pay_invoice.py
```

**Vertical slices.** Three features, each in one place, behind a small mediator.

```bash
cd vertical-slices && dotnet run Tasks.cs
cd vertical-slices && python3 tasks.py
```

## What it prints

| Run | Saved output |
|---|---|
| `modular-monolith/csharp/Shop.cs` | `modular-monolith/expected-csharp.txt` |
| `modular-monolith/python/main.py` | `modular-monolith/expected-python.txt` |
| `modular-monolith/python/check_boundaries.py` | `modular-monolith/expected-boundary-check.txt` |
| `clean-architecture/PayInvoice.cs`, `pay_invoice.py` | `clean-architecture/expected-csharp.txt`, `expected-python.txt` |
| `vertical-slices/Tasks.cs`, `tasks.py` | `vertical-slices/expected-csharp.txt`, `expected-python.txt` |

The code is the same as in the post. The Python modular monolith is split into the files the post describes, and
`shop/orders/__init__.py`, which the post mentions in a sentence, is written out.
