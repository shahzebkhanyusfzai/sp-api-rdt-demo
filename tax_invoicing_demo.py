#!/usr/bin/env python3
"""
tax_invoicing_demo.py
=====================
On-camera demo of pulling REAL PII (buyer name + shipping address) from
Amazon SP-API via a Restricted Data Token, authorised under the
"Tax Invoicing" restricted role.

Mold of: /Users/shahzeb/Desktop/projects/sven/custom_orders.py
Goal:    short enough to fit on one VS Code screen, clear enough to
         narrate, and prints exactly the PII fields the YouTube script
         calls out (Buyer Name, Address Line, City, Postal, Country).

Prereqs (already in place for the demo):
  • pip install python-amazon-sp-api
  • config.py with `creds = SellingApiCreds(...)` — refresh token, LWA
    client id, LWA client secret, region.
  • Application has the "Tax Invoicing" restricted role attached, and
    the refresh token was generated AFTER that role was attached.

Reference (gotcha): per Amazon Developer Support case #19534791361,
dataElements must NOT be specified for these per-order PII endpoints
(/address, /buyerInfo, /orderItems/buyerInfo). Omit it and the RDT is
still fully scoped. Adding it returns a token with no scopes.
"""

import time
from datetime import datetime, timedelta, timezone

from sp_api.api import Orders, Tokens
from sp_api.base import Marketplaces
from sp_api.base.exceptions import SellingApiException

from config import creds

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
MARKETPLACE  = Marketplaces.DE     # Germany — invoicing-heavy market
DAYS_BACK    = 90                  # how far back to look for orders
RPS_SLEEP    = 1.1                 # Orders API: 1 req/sec
TOKENS_SLEEP = 0.15                # Tokens API: 1 req/sec, burst 10
DEMO_LIMIT   = 3                   # only print PII for first N shipped orders


# ---------------------------------------------------------------------------
# Tiny helpers
# ---------------------------------------------------------------------------
def utc_iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def created_after(days: int) -> str:
    return utc_iso(datetime.now(timezone.utc) - timedelta(days=days))


def banner(text: str, char: str = "=") -> None:
    print(char * 70)
    print(text)
    print(char * 70)


# ---------------------------------------------------------------------------
# Step 1 — mint an RDT for the per-order PII endpoints
# ---------------------------------------------------------------------------
def mint_rdt_for_order(order_id: str) -> str | None:
    """
    Mints an RDT scoped to this order's address + buyerInfo endpoints.

    NOTE: Do NOT pass `dataElements` here. The /address, /buyerInfo, and
    /orderItems/buyerInfo endpoints are scoped purely by path. Adding
    dataElements yields an empty-scope token (Amazon support case
    #19534791361).
    """
    t = Tokens(marketplace=MARKETPLACE, credentials=creds)
    try:
        resp = t.create_restricted_data_token(
            restrictedResources=[
                {"method": "GET", "path": f"/orders/v0/orders/{order_id}/address"},
                {"method": "GET", "path": f"/orders/v0/orders/{order_id}/buyerInfo"},
                {"method": "GET", "path": f"/orders/v0/orders/{order_id}/orderItems/buyerInfo"},
            ]
        )
        time.sleep(TOKENS_SLEEP)
        return resp.payload.get("restrictedDataToken")
    except SellingApiException as e:
        print(f"  [RDT] FAILED for {order_id}: {e}")
        return None


# ---------------------------------------------------------------------------
# Step 2 — fetch a recent shipped order list (no PII yet, no RDT yet)
# ---------------------------------------------------------------------------
def fetch_shipped_orders(limit: int) -> list[dict]:
    plain = Orders(marketplace=MARKETPLACE, credentials=creds)
    try:
        resp = plain.get_orders(
            MarketplaceIds=[MARKETPLACE.marketplace_id],
            CreatedAfter=created_after(DAYS_BACK),
            OrderStatuses=["Shipped"],
        )
    except SellingApiException as e:
        print(f"[get_orders] ERROR: {e}")
        return []
    orders = (resp.payload or {}).get("Orders", []) or []
    return orders[:limit]


# ---------------------------------------------------------------------------
# Step 3 — pull PII for one order using an RDT-backed Orders client
# ---------------------------------------------------------------------------
def pull_pii(order_id: str) -> None:
    print(f"\n— Order {order_id} ——————————————————————————")

    rdt = mint_rdt_for_order(order_id)
    if not rdt:
        print("  [!] no RDT — skipping")
        return
    print(f"  RDT minted: {rdt[:42]}...   (1-hour TTL)")

    pii = Orders(marketplace=MARKETPLACE, credentials=creds,
                 restricted_data_token=rdt)

    # --- Shipping address (PII) ---
    try:
        addr_resp = pii.get_order_address(order_id)
        addr = (addr_resp.payload or {}).get("ShippingAddress") or {}
        time.sleep(RPS_SLEEP)
    except Exception as e:
        addr = {}
        print(f"  [get_order_address] ERROR: {e}")

    # --- Buyer info (PII: name, email) ---
    try:
        buyer_resp = pii.get_order_buyer_info(order_id)
        buyer = buyer_resp.payload or {}
        time.sleep(RPS_SLEEP)
    except Exception as e:
        buyer = {}
        print(f"  [get_order_buyer_info] ERROR: {e}")

    # ---- Pretty print exactly the PII fields we narrate on camera ----
    print("  Buyer Name      :", buyer.get("BuyerName") or addr.get("Name") or "—")
    print("  Buyer Email     :", buyer.get("BuyerEmail") or "—")
    print("  Address Line 1  :", addr.get("AddressLine1") or "—")
    print("  Address Line 2  :", addr.get("AddressLine2") or "—")
    print("  City            :", addr.get("City") or "—")
    print("  State / Region  :", addr.get("StateOrRegion") or "—")
    print("  Postal Code     :", addr.get("PostalCode") or "—")
    print("  Country         :", addr.get("CountryCode") or "—")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    banner("SP-API Tax Invoicing — PII Retrieval Demo")
    print(f"Marketplace : {MARKETPLACE.name} ({MARKETPLACE.marketplace_id})")
    print(f"Look-back   : {DAYS_BACK} days")
    print(f"Order cap   : {DEMO_LIMIT}\n")

    print("Step 1 — fetch recent shipped orders (no PII, no RDT)...")
    orders = fetch_shipped_orders(DEMO_LIMIT)
    print(f"  Got {len(orders)} order(s).")

    if not orders:
        print("  No orders in window — extend DAYS_BACK and try again.")
        return

    print("\nStep 2 — for each order, mint an RDT and pull PII through it.")
    for o in orders:
        pull_pii(o.get("AmazonOrderId", "?"))

    banner("Done — PII retrieved via Tax Invoicing RDT", "=")


if __name__ == "__main__":
    main()
