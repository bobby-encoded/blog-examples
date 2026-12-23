type Entry<T> = {
  data?: T;
  fetchedAt: number;
  inFlight?: Promise<T>;
  gcTimer?: ReturnType<typeof setTimeout>;
};

class QueryCache {
  private entries = new Map<string, Entry<unknown>>();
  private staleTimeMs: number;
  private gcTimeMs: number;
  constructor(staleTimeMs: number, gcTimeMs: number) {
    this.staleTimeMs = staleTimeMs;
    this.gcTimeMs = gcTimeMs;
  }

  async get<T>(key: string, fetcher: () => Promise<T>): Promise<T> {
    const e = (this.entries.get(key) ?? { fetchedAt: 0 }) as Entry<T>;
    this.entries.set(key, e);
    this.scheduleGc(key, e);

    const fresh = e.data !== undefined && Date.now() - e.fetchedAt < this.staleTimeMs;
    if (fresh) return e.data as T;

    const refresh = this.fetch(key, e, fetcher);
    if (e.data !== undefined) {
      refresh.catch(() => {});
      return e.data;
    }
    return refresh;
  }

  invalidate(prefix: string): void {
    for (const [key, e] of this.entries) if (key.startsWith(prefix)) e.fetchedAt = 0;
  }

  private fetch<T>(key: string, e: Entry<T>, fetcher: () => Promise<T>): Promise<T> {
    e.inFlight ??= fetcher()
      .then((data) => { e.data = data; e.fetchedAt = Date.now(); return data; })
      .finally(() => { e.inFlight = undefined; });
    return e.inFlight;
  }

  private scheduleGc(key: string, e: Entry<unknown>): void {
    clearTimeout(e.gcTimer);
    e.gcTimer = setTimeout(() => this.entries.delete(key), this.gcTimeMs);
  }

  get size() { return this.entries.size; }
}

let serverCalls = 0;
let price = 39;
const fetchProduct = async () => {
  serverCalls++;
  await new Promise((r) => setTimeout(r, 20));
  return { id: 1, price };
};
const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));
const cache = new QueryCache(100, 300);

const [a, b, c] = await Promise.all([1, 2, 3].map(() => cache.get("product:1", fetchProduct)));
console.log("3 components, same time:", a.price, b.price, c.price, "server calls:", serverCalls);

console.log("fresh read:", (await cache.get("product:1", fetchProduct)).price, "server calls:", serverCalls);

price = 35;
await sleep(120);
console.log("stale read (served at once):", (await cache.get("product:1", fetchProduct)).price);
await sleep(30);
console.log("next read:", (await cache.get("product:1", fetchProduct)).price, "server calls:", serverCalls);

price = 29;
cache.invalidate("product:");
await cache.get("product:1", fetchProduct);
await sleep(30);
console.log("after mutation + invalidate:", (await cache.get("product:1", fetchProduct)).price, "server calls:", serverCalls);

await sleep(350);
console.log("entries after gcTime with no readers:", cache.size);
