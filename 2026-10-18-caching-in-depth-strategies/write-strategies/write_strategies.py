SIMULATED_CACHE_MS, SIMULATED_DB_MS = 1, 20


class Store:
    def __init__(self):
        self.db: dict[str, str] = {}
        self.cache: dict[str, str] = {}
        self.dirty: set[str] = set()
        self.db_writes = 0

    def write_through(self, key, value):
        self.db[key] = value
        self.db_writes += 1
        self.cache[key] = value
        return SIMULATED_DB_MS + SIMULATED_CACHE_MS

    def write_around(self, key, value):
        self.db[key] = value
        self.db_writes += 1
        self.cache.pop(key, None)
        return SIMULATED_DB_MS + SIMULATED_CACHE_MS

    def write_behind(self, key, value):
        self.cache[key] = value
        self.dirty.add(key)
        return SIMULATED_CACHE_MS

    def flush(self):
        for key in self.dirty:
            self.db[key] = self.cache[key]
            self.db_writes += 1
        flushed = len(self.dirty)
        self.dirty.clear()
        return flushed

    def crash(self):
        self.cache, self.dirty = {}, set()

    def read(self, key):
        if key in self.cache:
            return f"{self.cache[key]} (cache hit, {SIMULATED_CACHE_MS} ms)"
        self.cache[key] = self.db[key]
        return f"{self.db[key]} (cache miss, read DB, {SIMULATED_DB_MS + SIMULATED_CACHE_MS} ms)"


s = Store()
s.db["p1"] = "v1"

print("-- write-through: cache and DB updated together --")
print(f"write p1=v2   caller waited {s.write_through('p1', 'v2')} ms  db writes={s.db_writes}")
print(f"read  p1 -> {s.read('p1')}")

print("-- write-around: DB only, cache entry dropped --")
print(f"write p1=v3   caller waited {s.write_around('p1', 'v3')} ms  db writes={s.db_writes}")
print(f"read  p1 -> {s.read('p1')}")
print(f"read  p1 -> {s.read('p1')}")

print("-- write-behind: cache now, DB later --")
for views in range(1, 4):
    print(f"write views={views}  caller waited {s.write_behind('views:home', str(views))} ms  db writes={s.db_writes}")
print(f"flush: {s.flush()} DB write(s) for 3 cache writes  db writes={s.db_writes}  db views={s.db['views:home']}")
s.write_behind("views:home", "4")
s.crash()
print(f"wrote views=4, then the cache node crashed before the flush. db views={s.db['views:home']}")
