# The front door: protocol and public address

Read on 14 December 2026.

**MCP has two eras.** Revision [2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/changelog.md) removed the
`initialize` handshake and sessions; each request carries its own version. Earlier clients still open with the handshake. The
[Python SDK](https://github.com/modelcontextprotocol/python-sdk/blob/v2.3.0/docs/run/legacy-clients.md) serves both from one app.
E001 confirmed it for 2.3.0.

**The SDK refuses unknown hostnames.** Behind a public address every call gets a 421 until that hostname is listed
([source](https://github.com/modelcontextprotocol/python-sdk/blob/v2.3.0/docs/run/asgi.md)).

We switch that check off. Every call is signed, which proves more than its hostname, and the hostname is new on every tunnel
start.

**Cloudflare quick tunnels** need no account, but they have
[limits](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/): no uptime guarantee, at most 200 requests in
flight, no event streams, and a new hostname on every start. Plain JSON answers avoid the event-stream limit. The changing
hostname is the real problem: a restart means a new address in Sim Hours, so we would not restart the tunnel during a run.

| Option | Needs | Good for |
| --- | --- | --- |
| Quick tunnel | `cloudflared`, not installed yet | Contract check, Wednesday |
| Named tunnel | A Cloudflare account and a domain | Friday: the address survives a restart |
| Small server | An account, and keys kept on it | If this Mac cannot stay awake for a run |
