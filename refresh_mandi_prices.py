"""Refresh official AP paddy observations using a personal OGD API key.
No secrets are printed or stored in the JSON. A failure preserves the previous snapshot.
"""
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
import json, os, sys, urllib.parse, urllib.request
from pathlib import Path

RESOURCE = "35985678-0d79-46b4-9ed6-6f13308a1d24"
SOURCE = "https://www.data.gov.in/resource/variety-wise-daily-market-prices-data-commodity"
API = "https://api.data.gov.in/resource/" + RESOURCE
COMMODITIES = ("Paddy(Common)", "Paddy(Dhan)(Common)", "Paddy(Basmati)", "Paddy(Dhan)(Basmati)")
IST = timezone(timedelta(hours=5,minutes=30))
OUT = Path(__file__).with_name("mandi-prices.json")

def norm(s): return "".join(c for c in str(s).lower() if c.isalnum())

def parse_row(record):
    data = {norm(k):v for k,v in record.items()}
    def value(key): return str(data.get(norm(key),"")).strip()
    def price(key):
        try:
            p = Decimal(value(key).replace(",",""))
            if not p.is_finite() or p <= 0: raise ValueError
            return float(p)
        except (InvalidOperation, ValueError):
            raise ValueError("Missing or invalid price field") from None
    arrival = value("arrival_date")
    for fmt in ("%d/%m/%Y","%Y-%m-%d","%d-%m-%Y"):
        try:
            date = datetime.strptime(arrival[:10],fmt).date().isoformat()
            break
        except ValueError: pass
    else: raise ValueError("Unrecognised arrival date")
    r = dict(state=value("state"),district=value("district"),market=value("market"),
             commodity=value("commodity"),variety=value("variety"),grade=value("grade"),
             date=date,min_price=price("min_price"),modal_price=price("modal_price"),max_price=price("max_price"))
    if not all(r[k] for k in ("state","district","market","commodity","variety")): raise ValueError("Missing market metadata")
    if not r["min_price"] <= r["modal_price"] <= r["max_price"]: raise ValueError("Inconsistent price range")
    return r

def get_rows(key, day, commodity):
    records=[]; offset=0; limit=500
    for page in range(20):
        query={"api-key":key,"format":"json","offset":str(offset),"limit":str(limit),
               "filters[State]":"Andhra Pradesh","filters[Commodity]":commodity,
               "filters[Arrival_Date]":day.strftime("%d/%m/%Y")}
        try:
            with urllib.request.urlopen(API+"?"+urllib.parse.urlencode(query),timeout=30) as response:
                data=json.load(response)
        except Exception as exc:
            raise RuntimeError("Government API request failed: "+type(exc).__name__) from None
        if not isinstance(data,dict) or not isinstance(data.get("records"),list):
            raise RuntimeError("Unexpected government API response")
        batch=data["records"]
        for row in batch:
            try:r=parse_row(row)
            except (TypeError,ValueError):continue
            # Verify the source honored exact filters; never mislabel a date.
            if r["date"]==day.isoformat() and r["state"].casefold()=="andhra pradesh" and r["commodity"].casefold()==commodity.casefold():
                records.append(r)
        offset+=len(batch)
        try: total=int(data.get("total",offset))
        except (TypeError,ValueError): raise RuntimeError("Invalid API total") from None
        if not batch or offset>=total: return records
    raise RuntimeError("Response exceeded safe pagination limit")

def main():
    key=os.environ.get("OGD_API_KEY","").strip()
    if not key: print("OGD_API_KEY not configured; keeping prior snapshot.");return
    now=datetime.now(IST)
    today=now.date()
    for i in range(7):
        d=today-timedelta(days=i)
        all_rows=[]
        for c in COMMODITIES: all_rows.extend(get_rows(key,d,c))
        if all_rows:
            unique={tuple(row.values()):row for row in all_rows}
            records=sorted(unique.values(),key=lambda r:(r["district"],r["market"],r["commodity"],r["variety"],r["grade"]))
            result={"source":"Directorate of Marketing and Inspection (DMI), Ministry of Agriculture and Farmers Welfare — AGMARKNET / data.gov.in",
                    "source_url":SOURCE,"resource_id":RESOURCE,"retrieved_at":now.astimezone(timezone.utc).isoformat(),
                    "checked_date":today.isoformat(),"method":"government_api","coverage":"Andhra Pradesh · paddy · latest date with valid records found in a seven-day window: "+d.isoformat(),
                    "unit_note":"Reported price values; confirm their weight unit with the source market before transacting.","records":records}
            temp=OUT.with_suffix(".tmp");temp.write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n");temp.replace(OUT)
            print("Saved",len(records),"official records for",d.isoformat());return
    raise RuntimeError("No valid paddy records for the last seven days; previous snapshot preserved.")

if __name__=="__main__":
    try: main()
    except RuntimeError as exc:
        print(str(exc),file=sys.stderr);sys.exit(1)
