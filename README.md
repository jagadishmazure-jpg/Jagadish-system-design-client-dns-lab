# System Design Part 1 - Client, Server and DNS (Concert Ticket App)

By Aventure Cloud

Simulates a NorthHarvest Tickets client resolving tickets.northharvest.example through a root -> TLD -> authoritative DNS chain with a TTL cache, then making a client-server request.

Fictional data only: NorthHarvest Tickets, seat B12, example domains/IPs.
Offline, standard-library-only Python. No API keys, no cloud resources,
nothing deployed. This is a teaching simulation, not production code.

Companion: System Design Part 2 covers related building blocks from a
general platform angle; this lab stays specific to the concert ticket app.

## Run

```bash
PYTHONPATH=src python3 -m client_dns   # demo
python3 eval_gate.py              # eval gate (bypass + reject cases)
python3 -m pytest -q              # 10 tests
```

## Demo output (real run)

```text
{'domain': 'tickets.northharvest.example', 'ip': '203.0.113.10', 'path': '/events', 'status': 200, 'body': ['NorthHarvest Live: River Lights']}
{'domain': 'tickets.northharvest.example', 'ip': '203.0.113.10', 'path': '/events/evt-1', 'status': 200, 'body': 'NorthHarvest Live: River Lights'}
  root: ask who handles .example
  tld .example: ask authoritative for northharvest.example
  authoritative: tickets.northharvest.example -> 203.0.113.10 ttl=60s
  cache hit tickets.northharvest.example -> 203.0.113.10
after 61s status: 200
  cache expired tickets.northharvest.example (ttl=60s), re-resolving
rejected: NXDOMAIN: unknown.example
```

## Eval gate output (real run)

```text
PASS forged DNS answer (txid mismatch) rejected
PASS unknown domain rejected (NXDOMAIN)
PASS stale cache entry not served after TTL
EVAL GATE: PASS
```

## Key ideas

- DNS is a lookup chain: cache, then root, TLD, authoritative.
- TTL bounds how long a cached answer may be reused; expiry forces re-resolution.
- A mismatched transaction id is a forged-answer signal and must be rejected.
- Client-server: client resolves a name to an IP, then sends a request and gets status + body.

## Honest limits

- Simulation only: in-memory state, no network, no database, no deployment.
- Numbers come from the deterministic demo/tests above, not benchmarks.
- 10 self-written regression tests covering the behaviours in
  `tests/test_core.py` and the reject cases in `eval_gate.py`.

## Layout

- `src/client_dns/core.py` - implementation
- `src/client_dns/__main__.py` - demo (`python -m client_dns`)
- `tests/test_core.py` - pytest suite
- `eval_gate.py` - gate script, exits non-zero on any failed check
- `knowledge/notes.md` - study notes
