"""
config.example.py
=================
Template config file for tax_invoicing_demo.py.

USAGE:
  1. Copy this file to `config.py`
  2. Either:
     (a) paste your real values directly into the dict below, or
     (b) load them from the `.env` file via python-dotenv (recommended).
  3. NEVER commit the real `config.py` to a public repo.

Both patterns are shown below — pick one and delete the other.
"""

import os

# =====================================================================
#  OPTION A — direct values (quickest for local testing)
# =====================================================================
# creds = {
#     "refresh_token":     "Atzr|...",
#     "lwa_app_id":        "amzn1.application-oa2-client...",
#     "lwa_client_secret": "amzn1.oa2-cs.v1...",
#     "region":            "DE",
# }

# =====================================================================
#  OPTION B — load from .env (safer; pairs with .env.example)
#  Requires:  pip install python-dotenv
# =====================================================================
from dotenv import load_dotenv

load_dotenv()  # reads .env in the same directory

creds = {
    "refresh_token":     os.getenv("SP_API_REFRESH_TOKEN", ""),
    "lwa_app_id":        os.getenv("LWA_APP_ID", ""),
    "lwa_client_secret": os.getenv("LWA_CLIENT_SECRET", ""),
    "region":            os.getenv("SP_API_REGION", "DE"),
}

# Quick sanity check — fail loudly if anything is missing
_missing = [k for k, v in creds.items() if not v and k != "region"]
if _missing:
    raise RuntimeError(
        f"Missing SP-API credentials: {_missing}. "
        f"Fill them in .env or directly in config.py."
    )
