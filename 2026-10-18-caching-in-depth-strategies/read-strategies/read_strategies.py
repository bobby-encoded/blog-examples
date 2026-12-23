TTL = 60


class FakeClock:
    now = 0.0


class FakeDb:
    def __init__(self, rows):
        self.rows, self.reads = rows, 0

    def read(self, key):
        self.reads += 1
        return self.rows[key]


clock, db = FakeClock(), FakeDb({"p1": "Widget $10"})

aside_cache: dict[str, tuple[str, float]] = {}


def get_cache_aside(key):
    hit = aside_cache.get(key)
    if hit and hit[1] > clock.now:
        return hit[0]
    value = db.read(key)
    aside_cache[key] = (value, clock.now + TTL)
    return value


class ReadThroughCache:
    def __init__(self, loader, ttl):
        self.loader, self.ttl, self.items = loader, ttl, {}

    def get(self, key):
        hit = self.items.get(key)
        if hit and hit[1] > clock.now:
            return hit[0]
        value = self.loader(key)
        self.items[key] = (value, clock.now + self.ttl)
        return value


class RefreshAheadCache:
    def __init__(self, loader, ttl, refresh_after=0.75):
        self.loader, self.ttl, self.refresh_after = loader, ttl, refresh_after
        self.items: dict[str, tuple[str, float]] = {}
        self.pending: list[str] = []

    def get(self, key):
        hit = self.items.get(key)
        if hit and clock.now - hit[1] < self.ttl:
            age = clock.now - hit[1]
            if age >= self.ttl * self.refresh_after and key not in self.pending:
                self.pending.append(key)
            return hit[0]
        value = self.loader(key)
        self.items[key] = (value, clock.now)
        return value

    def run_background_refreshes(self):
        count = len(self.pending)
        for key in self.pending:
            self.items[key] = (self.loader(key), clock.now)
        self.pending.clear()
        return count


read_through = ReadThroughCache(db.read, TTL)
refresh_ahead = RefreshAheadCache(db.read, TTL)

for name, get in [("cache-aside", get_cache_aside),
                  ("read-through", read_through.get),
                  ("refresh-ahead", refresh_ahead.get)]:
    db.reads = 0
    print(f"-- {name} (ttl {TTL}s) --")
    for t in (0, 10, 50, 70):
        clock.now = t
        before = db.reads
        value = get("p1")
        status = "MISS" if db.reads > before else "hit "
        print(f"t={t:>3}s  get p1 -> {value}  {status}  db reads={db.reads}")
        if name == "refresh-ahead" and (n := refresh_ahead.run_background_refreshes()):
            print(f"         background refresh ran ({n})  db reads={db.reads}")
