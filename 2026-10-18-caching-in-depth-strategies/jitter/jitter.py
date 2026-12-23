import math
import random
from collections import Counter

rng = random.Random(42)


def worst_second(ttl):
    return max(Counter(int(ttl()) for _ in range(1000)).values())


print(f"no jitter:     worst second has {worst_second(lambda: 300)} keys expiring")
print(f"+/-10% jitter: worst second has {worst_second(lambda: 300 * rng.uniform(0.9, 1.1))} keys expiring")


def should_refresh(now, expiry, delta, beta=1.0):
    return now - delta * beta * math.log(1 - rng.random()) >= expiry


for trial in range(1, 6):
    t = next(i / 10 for i in range(601) if should_refresh(i / 10, expiry=60, delta=2))
    print(f"xfetch trial {trial}: the read at t={t:.1f}s refreshes early" + ("" if t < 60 else " (no: plain expiry)"))

db_calls = 0


def load_user(user_id):
    global db_calls
    db_calls += 1
    return "Ada" if user_id == 1 else None


MISSING = object()
cache: dict[int, object] = {}


def get_user(user_id):
    cached = cache.get(user_id, MISSING)
    if cached is not MISSING:
        return cached
    cache[user_id] = load_user(user_id)
    return cache[user_id]


for _ in range(5):
    load_user(999)
print(f"no negative cache:   5 lookups for user 999 -> {db_calls} DB calls")
db_calls = 0
for _ in range(5):
    get_user(999)
print(f"with negative cache: 5 lookups for user 999 -> {db_calls} DB call")
