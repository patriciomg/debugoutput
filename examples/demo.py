#!/usr/bin/env python
"""Live demo: exercise DebugOutput against a real free JSON API.

Flow: fetch -> parse -> reorganize -> display, through several nested function
layers to confirm the logger reports the true call site at any depth.
Stdlib only (urllib) -> no extra deps.

API: https://jsonplaceholder.typicode.com (free, no auth)
Run: python3 examples/demo.py   (after `pip install -e .`)
"""

import ssl
import json
import urllib.request

from debugoutput import DebugOutput

# The demo sets its own tag width (the class default is 25). The longest tag
# here is "__main__|normalize_user" (23 chars), so 25 keeps everything aligned
# without truncation; drop this lower to see truncation kick in.
d = DebugOutput(tag_width=25)

API = "https://jsonplaceholder.typicode.com/users"


def _ssl_context():
    """Use verified TLS when the system trust store works; fall back to an
    unverified context so the demo still runs on machines missing root certs
    (common on stock macOS Python). The fallback is fine for a public test API.
    """
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        ctx = ssl.create_default_context()
        try:
            with urllib.request.urlopen(API, timeout=5, context=ctx):
                return ctx
        except Exception:
            d.warn("TLS verify unavailable -> using unverified context (demo only)")
            return ssl._create_unverified_context()


# --- fetch: http_get is 3 layers deep from main -----------------------------

def http_get(url, ctx):
    """Deepest layer. Logs here must report http_get as the call site."""
    d.status("GET %s" % url)
    with urllib.request.urlopen(url, timeout=10, context=ctx) as resp:
        raw = resp.read().decode("utf-8")
    d.success("received %d bytes" % len(raw))
    return raw


def fetch_json(url, ctx):
    """Layer 2: wraps http_get + parse."""
    raw = http_get(url, ctx)
    parsed = json.loads(raw)
    d.data(parsed[0], show_type=True)   # sample record + its type
    return parsed


def load_users(ctx):
    """Layer 1: entry into the data pipeline."""
    d.info("loading users...")
    return fetch_json(API, ctx)


# --- reorganize: reshape into a city -> [people] grouping -------------------

def normalize_user(user):
    """Deepest transform layer."""
    return {
        "name": user["name"],
        "username": user["username"],
        "city": user["address"]["city"],
        "company": user["company"]["name"],
    }


def reorganize(users):
    """Group normalized users by city (calls normalize_user one level down)."""
    d.info("reorganizing %d users by city" % len(users))
    by_city = {}
    for user in users:
        flat = normalize_user(user)
        by_city.setdefault(flat["city"], []).append(flat)
    d.data(by_city, show_type=True)
    return by_city


# --- display: a different shape than the source -----------------------------

def render(by_city):
    d.info("rendering report")
    for city, people in sorted(by_city.items()):
        d.status("%s (%d)" % (city, len(people)))
        for p in people:
            d.info("  - %s @ %s" % (p["name"], p["company"]))


# --- user-side wrapper -------------------------------------------------------

def my_logger(msg):
    """User helper wrapping d.info. The logger skips its own internals and
    reports THIS wrapper (my_logger) as the call site -> proves it climbs past
    info/__debug instead of stopping inside the class."""
    d.info(msg)


def report_summary(by_city):
    my_logger("summary: %d cities covered" % len(by_city))


def main():
    d.info("=== pipeline start ===")
    ctx = _ssl_context()
    try:
        users = load_users(ctx)
    except Exception as exc:
        d.error("fetch failed: %s" % exc)
        return
    grouped = reorganize(users)
    render(grouped)
    report_summary(grouped)
    d("done", {"cities": len(grouped)})   # callable form
    d.success("=== pipeline end ===")


if __name__ == "__main__":
    main()
