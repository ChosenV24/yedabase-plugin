#!/usr/bin/env python3
"""Normalise website domains and firm names and hash them (sha256).

Runs on the client's machine. Reads their file, writes a copy with four added
columns: yb_domain, yb_name_slug, yb_domain_hash, yb_name_hash. Nothing leaves
the machine. Standard library only.

Usage:
  python normalize_and_hash.py INPUT.csv OUTPUT.csv --domain-col Website --name-col "Firm name"
"""
import argparse, csv, hashlib, re, sys, unicodedata
from urllib.parse import urlparse

MULTI_TLDS = {"co.uk", "com.au", "co.il", "co.nz", "com.br", "co.za", "com.sg", "com.hk", "co.jp", "com.mx", "org.uk", "ac.uk"}


def root_domain(value: str) -> str:
    """Return the registrable root domain in lowercase, or ''."""
    if not value:
        return ""
    v = value.strip().lower()
    if not v:
        return ""
    if "://" not in v:
        v = "http://" + v
    host = urlparse(v).netloc or ""
    host = host.split("@")[-1].split(":")[0]
    if host.startswith("www."):
        host = host[4:]
    host = host.strip(".")
    if not host or "." not in host:
        return ""
    parts = host.split(".")
    if len(parts) >= 3 and ".".join(parts[-2:]) in MULTI_TLDS:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


STOP = {"the", "llc", "inc", "ltd", "limited", "lp", "llp", "plc", "co", "corp", "corporation",
        "company", "group", "holdings", "capital", "partners", "management", "advisors", "advisers",
        "family", "office", "offices", "investments", "investment", "ventures", "gmbh", "ag", "sa", "bv"}


def name_slug(value: str) -> str:
    """Lowercase ascii slug with legal suffixes and generic words removed."""
    if not value:
        return ""
    v = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    v = re.sub(r"[^a-z0-9 ]+", " ", v.lower())
    words = [w for w in v.split() if w not in STOP]
    return "-".join(words)


def sha(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest() if s else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input"); ap.add_argument("output")
    ap.add_argument("--domain-col", default="Website")
    ap.add_argument("--name-col", default="Name")
    a = ap.parse_args()
    with open(a.input, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        sys.exit("empty input")
    fields = list(rows[0].keys())
    for c in ("yb_domain", "yb_name_slug", "yb_domain_hash", "yb_name_hash"):
        if c not in fields:
            fields.append(c)
    n_dom = 0
    for r in rows:
        d = root_domain(r.get(a.domain_col, ""))
        s = name_slug(r.get(a.name_col, ""))
        r["yb_domain"], r["yb_name_slug"] = d, s
        r["yb_domain_hash"], r["yb_name_hash"] = sha(d), sha(s)
        n_dom += bool(d)
    with open(a.output, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
    print(f"rows={len(rows)} with_domain={n_dom} without_domain={len(rows)-n_dom}")


if __name__ == "__main__":
    main()
