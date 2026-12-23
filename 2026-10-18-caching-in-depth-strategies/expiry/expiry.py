import math


class Entry:
    """Created at t=0. absolute = max lifetime. sliding = max idle time since the last read."""

    def __init__(self, absolute=math.inf, sliding=math.inf):
        self.absolute, self.sliding = absolute, sliding
        self.last_access, self.expired = 0.0, False

    def try_read(self, now):
        if self.expired:
            return False
        if now >= self.absolute or now - self.last_access >= self.sliding:
            self.expired = True
            return False
        self.last_access = now
        return True


policies = [
    ("absolute 30s", Entry(absolute=30)),
    ("sliding 30s", Entry(sliding=30)),
    ("sliding 30s, capped at 60s", Entry(absolute=60, sliding=30)),
]
for name, entry in policies:
    cells = " ".join(f"t={t}:{'hit ' if entry.try_read(t) else 'MISS'}" for t in (20, 40, 60, 80))
    print(f"{name:<28} {cells}")
