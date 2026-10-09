# SP-API Tax Invoicing PII Demo

Companion code for the YouTube video
**"SP-API PII: Unlock Buyer Details With Restricted Tokens"**.

Full write-up: https://www.databaaba.com/blog/amazon-sp-api-restricted-data-token-pii/

> **As of October 2026:** this demo uses Orders API v0, which Amazon removes on 2027-03-27.
> Its replacement, Orders API v2026-01-01, returns buyer PII without a Restricted Data Token;
> your restricted role alone decides what comes back. The RDT flow here still applies to v0
> and to other restricted operations.

This is the exact script shown on screen in the video. It pulls real
buyer name + shipping address from Amazon's Selling Partner API using
a Restricted Data Token (RDT) authorised under the **Tax Invoicing**
restricted role.

---

## What's in this folder

| File                  | Purpose                                                         |
|-----------------------|-----------------------------------------------------------------|
| `tax_invoicing_demo.py` | The demo script. ~150 lines. Mints an RDT per order, fetches PII. |
| `config.example.py`   | Config template — copy to `config.py` and fill in.              |
| `.env.example`        | Environment variables template — copy to `.env` and fill in.    |
| `requirements.txt`    | Python dependencies.                                            |
| `README.md`           | This file.                                                      |

---

## Prerequisites

Before any of this works, you must have:

1. **An approved restricted role** on your developer profile in the
   Solution Provider Portal — `Tax Invoicing` is the easiest path for
   buyer name + shipping address.
2. **The role attached to your specific application** (not just the
   developer profile — these are two separate gates).
3. **A fresh refresh token generated _after_ the role was attached**.
   Old refresh tokens do NOT carry the new role.

If any of those three is missing, the script will return a 403 with
`"Application does not have access to one or more requested data elements"`.

The video walks through all three of these gates step by step.

---

## Quick start

```bash
# 1. Clone or unzip this folder, then:
cd <this-folder>

# 2. Create a virtualenv (recommended)
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up credentials — pick ONE of these two:
cp .env.example .env             # then fill in .env
#   OR
cp config.example.py config.py   # then fill in config.py directly

# 5. Run
python tax_invoicing_demo.py
```

You should see something like:

```
======================================================================
SP-API Tax Invoicing — PII Retrieval Demo
======================================================================
Marketplace : DE (A1PA6795UKMFR9)
Look-back   : 90 days
Order cap   : 3
Step 1 — fetch recent shipped orders (no PII, no RDT)...
  Got 3 order(s).
Step 2 — for each order, mint an RDT and pull PII through it.
— Order XXX-XXXXXXX-XXXXXXX —————————————————————
  RDT minted: Atz.sprdt|...   (1-hour TTL)
  Buyer Name      : <real buyer name>
  Address Line 1  : <real street>
  City            : <real city>
  Postal Code     : <real postcode>
  Country         : DE
======================================================================
```

---

## The one trick the docs hide

When you call `createRestrictedDataToken` for these specific
**per-order** PII endpoints:

- `/orders/v0/orders/{orderId}/address`
- `/orders/v0/orders/{orderId}/buyerInfo`
- `/orders/v0/orders/{orderId}/orderItems/buyerInfo`

**Do NOT pass a `dataElements` field.**

The `dataElements` parameter is only valid on the bulk `getOrders`
and `getOrderItems` calls. For the per-order endpoints, omit it
entirely — the RDT is still fully scoped.

If you include it, Amazon returns a token with no scopes. The token
*looks* valid until you try to use it. (Confirmed with Amazon
Developer Support, case #19534791361.)

---

## Security note

Never commit `.env` or your filled-in `config.py` to a public repo.
Refresh tokens, LWA app IDs, and client secrets are sensitive — leaking
them lets anyone with the values pull data from your seller account.

If you ever do leak them, rotate immediately:
- regenerate the LWA client secret in SPP → Develop Apps,
- generate a new refresh token via the Authorize flow.

---

## License & disclaimer

Code is provided as-is for educational purposes. Use it with your own
seller account and your own approved roles. You are responsible for
your own compliance with Amazon's Data Protection Policy.

---
Built by [Shahzeb Khan](https://www.databaaba.com/about/) — Amazon SP-API & Ads API developer.
More guides at [databaaba.com/blog](https://www.databaaba.com/blog/). From real builds, not the docs.
