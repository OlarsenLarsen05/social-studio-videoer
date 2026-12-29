"""Tilføjer en video til køen for Udsender.
Brug: python3 koe_tilfoej.py <id> <kanal UC...> <offentlig ISO med tidszone> <kategori> <titel> <fil med beskrivelse>
"""
import datetime, hashlib, json, re, sys
vid, kanal, tid, kategori, titel, bfil = sys.argv[1:7]
assert re.fullmatch(r"[a-z0-9_]{3,60}", vid), "ugyldigt id"
assert re.fullmatch(r"UC[\w-]{22}", kanal), "ugyldig kanal"
t = datetime.datetime.fromisoformat(tid.replace("Z", "+00:00"))
assert t.tzinfo, "tidspunktet mangler tidszone"
b = open(bfil, encoding="utf-8").read().strip()
assert 0 < len(titel) <= 100 and not set("<>") & set(titel + b), "titel eller tekst er ikke gyldig"
q = json.load(open("koe.json", encoding="utf-8"))
assert all(v["id"] != vid and v["titel"] != titel for v in q["videoer"]), "ligger allerede i køen"
dag = lambda x: datetime.datetime.fromisoformat(x.replace("Z", "+00:00")).astimezone().date()
# YellToast (klip) må få ti om dagen. De fire bedste kanaler må få to. Resten én.
maks = {"UChn8HmRgbMCmX-UFlHXereA": 10, "UCNjPlGAmPvmyVEdrUr-Ofkw": 2, "UCBbw-Rr8quUBkJqvrQ7erQw": 2,
        "UC598vO52Gw_8CPcwTvu1hBw": 2, "UCb52JMkPLBiPfpMlsuutw-Q": 2}.get(kanal, 1)
assert sum(v["kanal"] == kanal and dag(v["offentlig"]) == t.astimezone().date() for v in q["videoer"]) < maks, "kanalen har allerede fået sine videoer den dag"
q["videoer"].append(dict(id=vid, kanal=kanal, titel=titel, beskrivelse=b, kategori=kategori,
    offentlig=t.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    sha256=hashlib.sha256(open(vid + ".mp4", "rb").read()).hexdigest()))
json.dump(q, open("koe.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("tilføjet", vid, t.isoformat())
