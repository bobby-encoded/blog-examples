# The module's public API. Other modules import from here, never from _internal.
from shop.orders._internal import OrderService

__all__ = ["OrderService"]
