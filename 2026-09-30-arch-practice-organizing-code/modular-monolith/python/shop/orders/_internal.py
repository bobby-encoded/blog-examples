from shop.inventory import InventoryService  # fine: the public API


class OrderService:
    def __init__(self, inventory: InventoryService):
        self._inventory = inventory
        self._next = 1

    def place_order(self, sku: str, quantity: int) -> str:
        if not self._inventory.try_reserve(sku, quantity):
            return f"rejected: {sku} out of stock"
        order_id, self._next = self._next, self._next + 1
        return f"order {order_id} placed: {quantity} x {sku}"
