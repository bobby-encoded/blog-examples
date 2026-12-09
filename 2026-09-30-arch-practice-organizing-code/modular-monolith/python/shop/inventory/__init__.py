# The module's public API. Other modules import from here, never from _internal.
from shop.inventory._internal import InventoryService

__all__ = ["InventoryService"]
