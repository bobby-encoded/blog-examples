from collections import OrderedDict


class LruCache:
    def __init__(self, capacity):
        self.capacity, self.items = capacity, OrderedDict()

    def get(self, key, default=None):
        if key not in self.items:
            return default
        self.items.move_to_end(key)
        return self.items[key]

    def put(self, key, value):
        if key in self.items:
            self.items.move_to_end(key)
        elif len(self.items) == self.capacity:
            self.items.popitem(last=False)
        self.items[key] = value


lru = LruCache(3)
lru.put("a", 1); lru.put("b", 2); lru.put("c", 3)
lru.get("a")
lru.put("d", 4)
print("keys, most recent first:", ", ".join(reversed(lru.items)))
print("has b?", lru.get("b") is not None)
