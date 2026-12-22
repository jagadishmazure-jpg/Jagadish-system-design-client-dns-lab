from .core import DNSError, make_demo_client


def main():
    c = make_demo_client()
    print(c.fetch("tickets.northharvest.example", "/events"))
    print(c.fetch("tickets.northharvest.example", "/events/evt-1"))
    for h in c.resolver.hops: print(" ", h)
    c.resolver.advance(61)
    print("after 61s status:", c.fetch("tickets.northharvest.example", "/events")["status"])
    print(" ", next(h for h in c.resolver.hops if "expired" in h))
    try: c.fetch("unknown.example", "/events")
    except DNSError as e: print("rejected:", e)
if __name__ == "__main__": main()
