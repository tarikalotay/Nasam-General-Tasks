# Pull all Wafeq invoices + lookups into sources/wafeq_api_snapshot.json.
# Auth: reads ACCOUNTING_API_KEY (or WAFEQ_API_KEY) from the environment — the key is NEVER stored in this repo.
#   export ACCOUNTING_API_KEY=...   then:  python3 fetch_wafeq.py
import os, sys, json, urllib.request

KEY=os.environ.get("ACCOUNTING_API_KEY") or os.environ.get("WAFEQ_API_KEY")
if not KEY:
    sys.exit("ACCOUNTING_API_KEY not set — add it to the environment (Claude Code environment settings), never to this repo.")
BASE="https://api.wafeq.com/v1"
HERE=os.path.dirname(os.path.abspath(__file__))

def get(path):
    req=urllib.request.Request(BASE+path, headers={"Authorization":f"Api-Key {KEY}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)

def get_all(resource):
    out=[]; page=1
    while True:
        d=get(f"/{resource}/?page={page}&page_size=100")
        out+=d.get("results",[])
        if not d.get("next"): break
        page+=1
    return out

def canon(rows):
    """Order the snapshot so it only changes when the ledger does.

    Wafeq returns each invoice's `attachments` in arbitrary order, and the record order within a
    page is not guaranteed either. That churned this file on every pull — in the week to 29 Nov the
    whole 1.2MB diff was 18 invoices whose attachment ids had been shuffled, with no amount, status
    or balance touched. Sorting both makes `git diff` on the snapshot mean "billing changed".
    """
    for row in rows:
        a=row.get("attachments")
        if isinstance(a,list): row["attachments"]=sorted(a)
    return sorted(rows, key=lambda row: str(row.get("id") or ""))

snap={r: canon(get_all(r)) for r in ("invoices","contacts","items","projects")}
dest=os.path.join(HERE,"sources","wafeq_api_snapshot.json")
json.dump(snap, open(dest,"w"), ensure_ascii=False, sort_keys=True)
print("saved", dest, "|", {k:len(v) for k,v in snap.items()})
