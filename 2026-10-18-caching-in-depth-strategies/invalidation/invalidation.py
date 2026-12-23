db = {"p1": "$10", "p2": "$20", "p3": "$30"}

cache: dict[str, tuple[str, float]] = {}
now = 0.0


def get(key):
    hit = cache.get(key)
    if hit and hit[1] > now:
        return hit[0]
    cache[key] = (db[key], now + 60)
    return db[key]


get("p1")
db["p1"] = "$12"
now = 30; print(f"ttl only        t=30 p1={get('p1')}  (stale)")
now = 61; print(f"ttl only        t=61 p1={get('p1')}  (fresh after expiry)")

db["p1"] = "$13"
cache.pop("p1", None)
print(f"delete on write p1={get('p1')}")

tag_version = {"catalog": 1}
tagged: dict[str, str] = {}
db_reads = 0


def get_tagged(item_id):
    global db_reads
    key = f"catalog:v{tag_version['catalog']}:{item_id}"
    if key not in tagged:
        db_reads += 1
        tagged[key] = db[item_id]
    return tagged[key]


for item_id in ("p1", "p2", "p3"):
    get_tagged(item_id)
db["p2"], db["p3"] = "$22", "$33"
tag_version["catalog"] += 1
print(f"tag bump        p2={get_tagged('p2')} p3={get_tagged('p3')}  db reads={db_reads}  keys held={len(tagged)}")


class Bus:
    def __init__(self):
        self.subscribers = []

    def publish(self, key):
        for handler in self.subscribers:
            handler(key)


class Node:
    def __init__(self, name, bus):
        self.name, self.bus, self.local = name, bus, {}
        bus.subscribers.append(self.on_changed)

    def on_changed(self, key):
        if self.local.pop(key, None) is not None:
            print(f"                node {self.name} dropped {key}")

    def get(self, key):
        return self.local.setdefault(key, db[key])

    def update(self, key, value):
        db[key] = value
        self.bus.publish(key)


bus = Bus()
node_a, node_b = Node("A", bus), Node("B", bus)
node_b.get("p2")
node_a.update("p2", "$25")
print(f"event-driven    node B p2={node_b.get('p2')}")
