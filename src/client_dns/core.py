"""Client-server request and DNS resolver chain simulation."""
from dataclasses import dataclass, field


class DNSError(Exception): pass
@dataclass
class Record:
    ip: str; ttl: float; stored_at: float = 0.0
    def expired(self, now): return now - self.stored_at >= self.ttl
@dataclass
class Resolver:
    zones: dict
    clock: object = field(default_factory=lambda: [0.0])
    cache: dict = field(default_factory=dict)
    hops: list = field(default_factory=list)
    def now(self): return self.clock[0]
    def advance(self, seconds): self.clock[0] += seconds
    def resolve(self, domain, txid=1, answer_txid=None):
        if answer_txid is not None and answer_txid != txid:
            raise DNSError("transaction id mismatch: answer rejected")
        rec = self.cache.get(domain)
        if rec and not rec.expired(self.now()):
            self.hops.append(f"cache hit {domain} -> {rec.ip}"); return rec.ip
        if rec:
            self.hops.append(f"cache expired {domain} (ttl={rec.ttl}s), re-resolving")
            del self.cache[domain]
        parts = domain.split(".")
        if len(parts) < 2 or domain not in self.zones:
            raise DNSError(f"NXDOMAIN: {domain}")
        self.hops.append(f"root: ask who handles .{parts[-1]}")
        self.hops.append(f"tld .{parts[-1]}: ask authoritative for {parts[-2]}.{parts[-1]}")
        ans = self.zones[domain]
        self.hops.append(f"authoritative: {domain} -> {ans.ip} ttl={ans.ttl}s")
        self.cache[domain] = Record(ans.ip, ans.ttl, self.now())
        return ans.ip
@dataclass
class TicketServer:
    ip: str
    events: dict = field(default_factory=lambda: {"evt-1": "NorthHarvest Live: River Lights"})
    def handle(self, path):
        if path == "/events": return 200, list(self.events.values())
        if path.startswith("/events/"):
            eid = path.split("/")[2]
            return (200, self.events[eid]) if eid in self.events else (404, "event not found")
        return 404, "not found"
@dataclass
class Client:
    resolver: Resolver; servers: dict
    def fetch(self, domain, path):
        ip = self.resolver.resolve(domain)
        server = self.servers.get(ip)
        if server is None: raise DNSError(f"no server reachable at {ip}")
        status, body = server.handle(path)
        return {"domain": domain, "ip": ip, "path": path, "status": status, "body": body}
def make_demo_client():
    zones = {"tickets.northharvest.example": Record("203.0.113.10", ttl=60)}
    return Client(Resolver(zones), {"203.0.113.10": TicketServer("203.0.113.10")})
