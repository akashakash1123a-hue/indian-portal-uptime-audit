import csv
import os
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta
import requests

# Indian Standard Time (UTC+5:30)
IST = timezone(timedelta(hours=5, minutes=30))
CSV_FILE = "portal_logs.csv"

PORTALS = [
    # Central Govt & Identity
    ("uidai.gov.in", "https://uidai.gov.in", "Central_Govt"),
    ("digilocker.gov.in", "https://www.digilocker.gov.in", "Central_Govt"),
    ("incometax.gov.in", "https://www.incometax.gov.in", "Central_Govt"),
    ("epfindia.gov.in", "https://www.epfindia.gov.in", "Central_Govt"),
    ("gst.gov.in", "https://www.gst.gov.in", "Central_Govt"),
    ("passportindia.gov.in", "https://www.passportindia.gov.in", "Central_Govt"),
    ("india.gov.in", "https://www.india.gov.in", "Central_Govt"),
    ("mygov.in", "https://www.mygov.in", "Central_Govt"),
    # Transit & Booking
    ("irctc.co.in", "https://www.irctc.co.in", "Transit"),
    ("tnstc.in", "https://www.tnstc.in", "Transit"),
    ("parivahan.gov.in", "https://parivahan.gov.in", "Transit"),
    ("indianrail.gov.in", "https://www.indianrail.gov.in", "Transit"),
    # State & Local Services (Tamil Nadu & National)
    ("tnreginet.gov.in", "https://tnreginet.gov.in", "State_Services"),
    ("tnpds.gov.in", "https://www.tnpds.gov.in", "State_Services"),
    ("tangedco.org", "https://www.tangedco.org", "State_Services"),
    ("tnesevai.tn.gov.in", "https://www.tnesevai.tn.gov.in", "State_Services"),
    ("nfsa.gov.in", "https://nfsa.gov.in", "State_Services"),
    # Education & Exams
    ("nta.ac.in", "https://www.nta.ac.in", "Education"),
    ("upsc.gov.in", "https://upsc.gov.in", "Education"),
    ("ugc.gov.in", "https://www.ugc.gov.in", "Education"),
    ("annauniv.edu", "https://www.annauniv.edu", "Education"),
    # Banking & Payments
    ("onlinesbi.sbi", "https://www.onlinesbi.sbi", "Banking"),
    ("rbi.org.in", "https://www.rbi.org.in", "Banking"),
    ("npci.org.in", "https://www.npci.org.in", "Banking"),
    ("pnbindia.in", "https://www.pnbindia.in", "Banking"),
]

HEADERS = {"User-Agent": "Mozilla/5.0 (PublicPortalAudit/1.0)"}

def check_portal(portal):
    name, url, category = portal
    now = datetime.now(IST)
    date_str = now.strftime("%Y-%m-%d")
    hour_str = now.strftime("%H")
    start = time.perf_counter()
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        elapsed_ms = round((time.perf_counter() - start) * 1000)
        status = str(resp.status_code)
    except requests.exceptions.Timeout:
        elapsed_ms = 10000
        status = "TIMEOUT"
    except requests.exceptions.RequestException:
        elapsed_ms = round((time.perf_counter() - start) * 1000)
        status = "ERROR"
    return [date_str, hour_str, name, category, elapsed_ms, status]

def main():
    file_exists = os.path.isfile(CSV_FILE)
    with ThreadPoolExecutor(max_workers=10) as executor:
        rows = list(executor.map(check_portal, PORTALS))

    with open(CSV_FILE, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["date", "hour", "website_name", "category", "response_ms", "status_code"])
        writer.writerows(rows)

if __name__ == "__main__":
    main()
