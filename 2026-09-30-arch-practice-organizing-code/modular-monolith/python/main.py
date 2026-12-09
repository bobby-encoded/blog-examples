from shop.inventory import InventoryService
from shop.orders import OrderService

inventory = InventoryService({"SKU-1": 5, "SKU-2": 0})
orders = OrderService(inventory)
print(orders.place_order("SKU-1", 2))
print(orders.place_order("SKU-2", 1))
print("SKU-1 left:", inventory.available("SKU-1"))
