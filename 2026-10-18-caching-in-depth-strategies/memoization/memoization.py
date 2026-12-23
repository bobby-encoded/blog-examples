from functools import lru_cache

calls = 0


def fib(n):
    global calls
    calls += 1
    return n if n < 2 else fib(n - 1) + fib(n - 2)


print(f"plain fib(25)    = {fib(25)}  calls={calls}")


@lru_cache(maxsize=None)
def fib_memo(n):
    global calls
    calls += 1
    return n if n < 2 else fib_memo(n - 1) + fib_memo(n - 2)


calls = 0
print(f"memoized fib(25) = {fib_memo(25)}  calls={calls}  {fib_memo.cache_info()}")

prices = {"p1": 10}


@lru_cache(maxsize=None)
def get_price(product_id):
    return prices[product_id]


get_price("p1")
prices["p1"] = 12
print(f"price after update: {get_price('p1')}  (stale forever, until cache_clear())")
