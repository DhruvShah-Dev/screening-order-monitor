"""Download the real public data. No key, no cost.

CMS  : Medicare Physician & Other Practitioners - by Provider and Service (annual).
CDC  : NREVSS weekly laboratory test counts by HHS region (weekly, real).
"""
import json
import time
from datetime import date

import pandas as pd
import requests

from . import DATA

CMS_URL = "https://data.cms.gov/data-api/v1/dataset/92396110-2aed-4d63-a6a2-5d6207d46a29/data"
CDC_URL = "https://data.cdc.gov/resource/52kb-ccu2.json"
CODES = {"82270": "FOBT", "82274": "FIT", "77067": "MAMMO", "G0121": "COLO_AVG", "G0105": "COLO_HIGH"}
KEEP = ["Rndrng_NPI", "Rndrng_Prvdr_State_Abrvtn", "Rndrng_Prvdr_Type", "HCPCS_Cd", "Tot_Srvcs"]


def get(url, params):
    for attempt in range(4):
        r = requests.get(url, params=params, timeout=90)
        if r.ok:
            return r.json()
        time.sleep(2 ** attempt)
    r.raise_for_status()


def fetch_cms():
    rows, size = [], 5000
    for code in CODES:
        offset = 0
        while True:
            page = get(CMS_URL, {"filter[HCPCS_Cd]": code, "size": size, "offset": offset})
            rows += [{k: r[k] for k in KEEP} for r in page]
            offset += size
            if len(page) < size:
                break
        print(f"  {code}: {len(rows):,} rows so far")
    return pd.DataFrame(rows)


def main():
    raw = DATA / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    print("CMS ...")
    cms = fetch_cms()
    cms.to_csv(raw / "cms_screening.csv", index=False)
    print("CDC ...")
    cdc = pd.DataFrame(get(CDC_URL, {"$limit": 50000}))
    cdc.to_csv(raw / "cdc_nrevss_rsv.csv", index=False)
    meta = {"fetched": date.today().isoformat(), "cms_url": CMS_URL, "cms_rows": len(cms),
            "cdc_url": CDC_URL, "cdc_rows": len(cdc)}
    (raw / "sources.json").write_text(json.dumps(meta, indent=2))
    print(meta)


if __name__ == "__main__":
    main()
