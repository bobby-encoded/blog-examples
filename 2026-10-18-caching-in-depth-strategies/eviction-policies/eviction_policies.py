from collections import OrderedDict
from itertools import count


class Fifo:
    def __init__(self, capacity):
        self.capacity, self.items = capacity, OrderedDict()

    def access(self, key):
        if key in self.items:
            return True
        if len(self.items) == self.capacity:
            self.items.popitem(last=False)
        self.items[key] = None
        return False


class Lru(Fifo):
    def access(self, key):
        if key in self.items:
            self.items.move_to_end(key)
            return True
        return super().access(key)


class Lfu:
    def __init__(self, capacity):
        self.capacity, self.items, self.tick = capacity, {}, count()

    def access(self, key):
        added = next(self.tick)
        if key in self.items:
            hits, first = self.items[key]
            self.items[key] = (hits + 1, first)
            return True
        if len(self.items) == self.capacity:
            del self.items[min(self.items, key=self.items.get)]
        self.items[key] = (1, added)
        return False


for name, keys in [("hot A,B then a one-off scan", "ABABCDEAB"),
                   ("old favourites, new hot pair", "AAABBBCDCDCD")]:
    print(f"{name}: {keys}")
    for policy in (Fifo(3), Lru(3), Lfu(3)):
        print(f"  {type(policy).__name__.upper():<4} hits={sum(policy.access(k) for k in keys)}")
