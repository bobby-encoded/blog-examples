database = {"product:1": 39.0}
shared_l2: dict = {}

class AppInstance:
    def __init__(self, name: str, use_shared: bool):
        self.name, self.use_shared = name, use_shared
        self.local: dict = {}

    def get_price(self, key: str) -> float:
        store = shared_l2 if self.use_shared else self.local
        if key not in store:
            store[key] = database[key]
        return store[key]

    def update_price(self, key: str, price: float) -> None:
        database[key] = price
        store = shared_l2 if self.use_shared else self.local
        store.pop(key, None)

for use_shared in (False, True):
    database["product:1"] = 39.0
    shared_l2.clear()
    a, b = AppInstance("A", use_shared), AppInstance("B", use_shared)
    a.get_price("product:1"); b.get_price("product:1")
    a.update_price("product:1", 29.0)
    label = "shared cache" if use_shared else "local caches"
    print(f"{label}: A says {a.get_price('product:1')}, B says {b.get_price('product:1')}")
