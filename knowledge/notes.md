# Notes - System Design Part 1 - Client, Server and DNS (Concert Ticket App)

By Aventure Cloud

- DNS is a lookup chain: cache, then root, TLD, authoritative.
- TTL bounds how long a cached answer may be reused; expiry forces re-resolution.
- A mismatched transaction id is a forged-answer signal and must be rejected.
- Client-server: client resolves a name to an IP, then sends a request and gets status + body.
