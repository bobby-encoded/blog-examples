import functools, threading, time

def ttl_cache(seconds: float, maxsize: int = 1024):
    """Per-process cache with expiry. Like cachetools.TTLCache, stdlib only."""
    def decorator(fn):
        store: dict = {}
        lock = threading.Lock()

        @functools.wraps(fn)
        def wrapper(*args):
            now = time.monotonic()
            with lock:
                hit = store.get(args)
                if hit and hit[0] > now:
                    return hit[1]
            value = fn(*args)
            with lock:
                if len(store) >= maxsize:
                    store.pop(next(iter(store)))
                store[args] = (now + seconds, value)
            return value

        wrapper.cache_clear = lambda: store.clear()
        wrapper.invalidate = lambda *args: store.pop(args, None)
        return wrapper
    return decorator

db_calls = 0

@ttl_cache(seconds=0.2)
def get_product(product_id: int) -> dict:
    global db_calls
    db_calls += 1
    return {"id": product_id, "price": 39.0}

get_product(1); get_product(1); get_product(1)
print("3 reads, db calls:", db_calls)
time.sleep(0.25)
get_product(1)
print("after TTL, db calls:", db_calls)
get_product.invalidate(1)
get_product(1)
print("after invalidate, db calls:", db_calls)

@functools.lru_cache(maxsize=256)
def tax_rate(country: str) -> float:
    return {"CA": 0.13, "US": 0.07}.get(country, 0.0)

tax_rate("CA"); tax_rate("CA"); tax_rate("US")
print(tax_rate.cache_info())
