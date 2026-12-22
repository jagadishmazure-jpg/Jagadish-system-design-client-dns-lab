import pytest
from client_dns.core import (
    Client,
    DNSError,
    Record,
    Resolver,
    TicketServer,
    make_demo_client,
)


def test_resolve_chain_hops():
    c=make_demo_client(); assert c.resolver.resolve("tickets.northharvest.example")=="203.0.113.10"
    assert any(h.startswith("root") for h in c.resolver.hops)
    assert any(h.startswith("tld") for h in c.resolver.hops)
    assert any(h.startswith("authoritative") for h in c.resolver.hops)
def test_cache_hit_second_time():
    c=make_demo_client(); c.resolver.resolve("tickets.northharvest.example")
    c.resolver.resolve("tickets.northharvest.example")
    assert c.resolver.hops[-1].startswith("cache hit")
def test_ttl_expiry_reresolves():
    c=make_demo_client(); c.resolver.resolve("tickets.northharvest.example")
    c.resolver.advance(59); c.resolver.resolve("tickets.northharvest.example")
    assert "cache hit" in c.resolver.hops[-1]
    c.resolver.advance(2); c.resolver.resolve("tickets.northharvest.example")
    assert any("expired" in h for h in c.resolver.hops)
def test_unknown_domain_rejected():
    with pytest.raises(DNSError): make_demo_client().resolver.resolve("nope.example")
def test_forged_answer_txid_rejected():
    with pytest.raises(DNSError):
        make_demo_client().resolver.resolve("tickets.northharvest.example",txid=7,answer_txid=99)
def test_client_fetch_events():
    r=make_demo_client().fetch("tickets.northharvest.example","/events")
    assert r["status"]==200 and "River Lights" in r["body"][0]
def test_client_fetch_404():
    assert make_demo_client().fetch("tickets.northharvest.example","/events/zzz")["status"]==404
def test_unreachable_ip_rejected():
    r=Resolver({"a.example":Record("198.51.100.1",30)})
    with pytest.raises(DNSError): Client(r,{}).fetch("a.example","/events")
def test_record_expiry_boundary():
    rec=Record("1.2.3.4",60,stored_at=0); assert not rec.expired(59.9) and rec.expired(60)
def test_server_unknown_path():
    assert TicketServer("x").handle("/admin")[0]==404
