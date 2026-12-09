class InventoryService:
    def __init__(self, stock: dict[str, int]):
        self._stock = stock  # Inventory's own tables

    def try_reserve(self, sku: str, quantity: int) -> bool:
        if self._stock.get(sku, 0) < quantity:
            return False
        self._stock[sku] -= quantity
        return True

    def available(self, sku: str) -> int:
        return self._stock.get(sku, 0)
