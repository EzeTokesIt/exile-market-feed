import json, urllib.request, urllib.parse, pathlib, datetime, math, time
BASE="https://poe.ninja/poe2/api/economy/"
def get(path):
    req=urllib.request.Request(BASE+path,headers={"User-Agent":"ExileMarketScanner/0.2 (contact: https://github.com/EzeTokesIt)"})
    with urllib.request.urlopen(req,timeout=30) as r:
        return json.load(r)
league=get("leagues")[0]
rows=[]
for category in ["Currency","Essences","Runes","UncutGems","Ritual"]:
    data=get("exchange/current/overview?"+urllib.parse.urlencode({"league":league["id"],"type":category}))
    core=data["core"]
    names={str(i["id"]):i.get("name",str(i["id"])) for i in data.get("items",core.get("items",[]))}
    for line in data["lines"]:
        value=float(line["primaryValue"])
        if math.isfinite(value) and value>0:
            rows.append({"name":names.get(str(line["id"]),str(line["id"])),"category":category,"value":value,"primary":core["primary"],"volume":line.get("volumePrimaryValue",0)})
    time.sleep(2)
currency={r["name"].lower():r for r in rows if r["category"]=="Currency"}
ex=currency.get("exalted orb") or currency.get("exalted")
if not ex and rows and rows[0]["primary"]=="exalted": ex={"primary":"exalted","value":1}
if not ex: raise ValueError("Exalted reference missing; refusing to guess conversion")
for row in rows:
    if row["primary"]!=ex["primary"]: raise ValueError("Inconsistent reference currency")
    row["exalted"]=row["value"]/ex["value"]
if not rows: raise ValueError("Empty market snapshot")
out={"league":league["name"],"retrieved":datetime.datetime.now(datetime.timezone.utc).isoformat(),"items":rows}
pathlib.Path("market.json").write_text(json.dumps(out),encoding="utf-8")
