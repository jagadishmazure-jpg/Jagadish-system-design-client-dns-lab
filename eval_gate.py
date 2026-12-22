import pathlib
import sys

sys.path.insert(0,str(pathlib.Path(__file__).parent/"src"))
from client_dns.core import DNSError, make_demo_client

c=make_demo_client()
try:
    c.resolver.resolve("tickets.northharvest.example",txid=1,answer_txid=2); raise SystemExit("FAIL forged answer accepted")
except DNSError: print("PASS forged DNS answer (txid mismatch) rejected")
try:
    c.fetch("evil.example","/events"); raise SystemExit("FAIL unknown domain accepted")
except DNSError: print("PASS unknown domain rejected (NXDOMAIN)")
c.resolver.resolve("tickets.northharvest.example"); c.resolver.advance(3600)
c.resolver.resolve("tickets.northharvest.example")
assert any("expired" in h for h in c.resolver.hops); print("PASS stale cache entry not served after TTL")
print("EVAL GATE: PASS")
