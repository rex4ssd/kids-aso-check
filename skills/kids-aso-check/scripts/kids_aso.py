#!/usr/bin/env python3
# Copyright © 2026 RexCode (rexcode.app). MIT License.
"""Kids App ASO Checker — command-line twin of https://rexcode.app/utility/aso_check/

Uses only Apple's public iTunes Search / Lookup API (no account, no key) and the
Python standard library. Same formulas as the web tool, so results match.

  python3 kids_aso.py lookup <app id | App Store URL | name> [--country us]
  python3 kids_aso.py ranks  <app> [--subtitle "..."] [--keywords "a,b,c"] [--limit 15]
  python3 kids_aso.py bench  <app> --term "kids drum"
  python3 kids_aso.py kids   <app> [--subtitle ...] [--keywords ...] [--kids-category yes|no]
  python3 kids_aso.py all    <app> [all of the above options]
"""
import argparse, json, math, re, statistics, sys, time, urllib.parse, urllib.request
from datetime import datetime, timezone

API = "https://itunes.apple.com/"
WEB = "https://rexcode.app/utility/aso_check/"


def api(path, **params):
    url = API + path + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "kids-aso-check/1.0"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:   # Apple rate-limits bursts with 403/429
            if attempt == 2:
                raise SystemExit(f"Apple API error: {e}. Wait 30-60 s and retry, or lower --limit.")
            time.sleep(5 * (attempt + 1))


# ── app lookup ───────────────────────────────────────────────────────────
def parse_app(raw):
    m = re.search(r"/id(\d+)", raw) or re.search(r"[?&]id=(\d+)", raw)
    if m:
        return "id", m.group(1)
    if re.fullmatch(r"\d{6,}", raw.strip()):
        return "id", raw.strip()
    return "term", raw.strip()


def country_from(raw, default):
    m = re.search(r"apps\.apple\.com/([a-z]{2})/", raw, re.I)
    return m.group(1).lower() if m else default


def get_app(raw, country, entity="software"):
    kind, val = parse_app(raw)
    if kind == "id":
        res = api("lookup", id=val, country=country).get("results", [])
    else:
        res = api("search", term=val, country=country, entity=entity, limit=8).get("results", [])
        if len(res) > 1:
            print("Several matches; using the first. Pass the app ID to pick another:", file=sys.stderr)
            for a in res:
                print(f"  {a['trackId']}  {a['trackName']}  ({a.get('artistName')})", file=sys.stderr)
    if not res:
        raise SystemExit(f"Not found in the {country.upper()} store. Try another --country, or pass the App Store URL / ID.")
    return res[0]


def days_ago(iso):
    if not iso:
        return None
    t = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    return (datetime.now(timezone.utc) - t).days


def app_card(a, country):
    ipad = len(a.get("ipadScreenshotUrls") or [])
    return "\n".join([
        f"## {a['trackName']}",
        f"{a.get('artistName')} · {' / '.join(a.get('genres') or [])} · {a.get('contentAdvisoryRating')} · "
        f"{country.upper()} · id {a['trackId']} · v{a.get('version')}",
        "",
        "| Rating | Ratings | Screenshots (iPhone+iPad) | Languages | Days since update | Title chars |",
        "|---|---|---|---|---|---|",
        f"| {a.get('averageUserRating') or '—'} | {a.get('userRatingCount') or 0} | "
        f"{len(a.get('screenshotUrls') or [])}+{ipad} | {len(a.get('languageCodesISO2A') or [])} | "
        f"{days_ago(a.get('currentVersionReleaseDate'))} | {len(a['trackName'])} |",
    ])


# ── keywords (same as the web tool) ──────────────────────────────────────
STOP = set(("a,an,the,and,or,of,for,to,in,on,with,your,you,my,it,is,are,be,app,free,best,new,pro,plus,"
            "lite,hd,by,at,from,de,la,le,les,el,und,et,der,die,das,für,mit,pour,des,du,avec").split(","))
CJK = re.compile(r"[一-鿿぀-ヿ가-힯]")


def tokens(s):
    out = []
    for p in re.split(r"[^\w]+", (s or "").lower()):
        p = p.replace("_", "")
        if not p:
            continue
        if CJK.search(p) or (len(p) >= 2 and p not in STOP):
            if p not in out:
                out.append(p)
    return out


# ── field format (same warnings as the web tool) ─────────────────────────
def fields_md(title, sub, kw):
    w = []
    if len(title) > 30: w.append(f"Title is {len(title)}/30 characters and will be truncated.")
    if len(sub) > 30: w.append(f"Subtitle is {len(sub)}/30 characters and will be truncated.")
    if len(kw) > 100: w.append(f"Keywords is {len(kw)}/100 characters; App Store Connect will reject it.")
    # only a space next to a comma is wasted; "practice pad" is as long as "practice,pad"
    if re.search(r"\s,|,\s|^\s|\s$", kw): w.append("Keywords has spaces next to commas: write a,b,c. Each space beside a comma wastes a character (spaces inside a phrase are fine).")
    if "，" in kw: w.append("Keywords uses a full-width comma '，'; Apple only accepts ','.")
    upper = tokens(title) + tokens(sub)
    d = [x for x in tokens(kw.replace(",", " ")) if x in upper]
    if d: w.append(f"Keywords repeats words already in Title/Subtitle: {', '.join(d)}. Apple combines fields; repeating wastes characters.")
    d = [x for x in tokens(sub) if x in tokens(title)]
    if d: w.append(f"Subtitle repeats Title words: {', '.join(d)}.")
    if sub and kw and len(kw) < 80: w.append(f"Keywords uses only {len(kw)}/100 characters; room for long-tail terms.")
    if not (sub or kw):
        return ""
    return "### Field format\n\n" + ("\n".join("- ⚠️ " + x for x in w) if w else "- ✅ Lengths and format are fine.")


def build_keywords(title, sub, kw, limit):
    tT, tS = tokens(title), tokens(sub)
    tK = [s.strip().lower() for s in re.split(r"[,，]", kw or "") if len(s.strip()) >= 2]
    seen, lst = set(), []

    def push(k, src):
        k = k.strip()
        if k and k not in seen:
            seen.add(k); lst.append((k, src))
    for i in range(len(tT) - 1): push(tT[i] + " " + tT[i + 1], "T")
    for w in tT: push(w, "T")
    for i in range(len(tS) - 1): push(tS[i] + " " + tS[i + 1], "S")
    for x in tT[:3]:
        for y in tS[:3]:
            if x != y: push(x + " " + y, "T×S")
    for w in tS: push(w, "S")
    for w in tK: push(w, "K")
    return lst[:limit]


def competitiveness(results):
    top = [r.get("userRatingCount") or 0 for r in results[:10]]
    if not top:
        return 0, 0
    med = statistics.median(top)
    strength = max(0.0, min(1.0, (math.log10(med + 1) - 2) / 5))
    breadth = min(1.0, len(results) / 200)
    return round(strength * 85 + breadth * 15), med


def verdict(rank, comp, src):
    if rank and rank <= 10: return "✅ Keep"
    if rank and rank <= 50: return "🟡 Watch"
    if rank and rank <= 200: return "⚠️ Consider swapping"
    costly = src in ("T", "S", "T×S")
    if costly and comp >= 40: return "❌ Remove"
    if costly: return "⚠️ Not ranking"
    return "🔵 Low-competition chance" if comp < 45 else "🔵 Long-tail spare"


def run_ranks(a, country, entity, sub, kw, limit):
    rows = []
    kws = build_keywords(a["trackName"], sub, kw, limit)
    for i, (k, src) in enumerate(kws, 1):
        print(f"  [{i}/{len(kws)}] {k}", file=sys.stderr)
        res = api("search", term=k, country=country, entity=entity, limit=200).get("results", [])
        rank = next((j + 1 for j, r in enumerate(res) if r["trackId"] == a["trackId"]), 0)
        comp, med = competitiveness(res)
        rows.append(dict(kw=k, src=src, rank=rank, total=len(res), comp=comp, med=med, v=verdict(rank, comp, src)))
        time.sleep(0.25)
    rows.sort(key=lambda r: (r["rank"] or 9999, -r["comp"]))
    # a single word that only ranks inside a phrase must stay
    for r in rows:
        r["protected"] = None
        if " " not in r["kw"] and not (r["rank"] and r["rank"] <= 50):
            hit = sorted((x for x in rows if x is not r and x["rank"] and x["rank"] <= 50 and r["kw"] in x["kw"].split()),
                         key=lambda x: x["rank"])
            if hit:
                r["protected"] = hit[0]
    return rows


def ranks_md(rows):
    src = {"T": "Title", "S": "Subtitle", "K": "Keywords", "T×S": "Title×Subtitle"}
    out = ["### Keyword ranks (measured, top 200 scanned)", "",
           "| Keyword | Field | Verdict | Rank | Results | Competitiveness |", "|---|---|---|---|---|---|"]
    for r in rows:
        v = r["v"]
        if r["protected"] and ("Remove" in v or "swap" in v or "Not ranking" in v):
            v += f" — keep it: \"{r['protected']['kw']}\" ranks #{r['protected']['rank']}"
        out.append(f"| {r['kw']} | {src[r['src']]} | {v} | {r['rank'] or '>200'} | "
                   f"{'200+' if r['total'] >= 200 else r['total']} | {r['comp']} |")
    top10 = [r for r in rows if r["rank"] and r["rank"] <= 10]
    dead = [r for r in rows if r["src"] == "T" and (not r["rank"] or r["rank"] > 100) and not r["protected"]]
    opps = [r for r in rows if "Low-competition" in r["v"]][:5]
    out += ["", f"- Top-10 combinations: {len(top10)}" + (f" ({', '.join(r['kw'] + ' #' + str(r['rank']) for r in top10[:6])})" if top10 else " — no organic traffic yet")]
    if dead:
        worst = max(dead, key=lambda r: r["comp"])
        out.append(f"- Title combinations outside the top 100: {', '.join(r['kw'] for r in dead[:5])}. "
                   f"Replace the costliest first: \"{worst['kw']}\" (competitiveness {worst['comp']}), then wait 2–4 weeks.")
    if opps:
        out.append(f"- Low-competition chances: {', '.join(r['kw'] for r in opps)}")
    out.append("- Change one field at a time; ranks take 2–4 weeks to move.")
    return "\n".join(out)


# ── kids signals (zh / en / de / fr) ─────────────────────────────────────
RE = dict(
    age=re.compile(r"\b(toddlers?|preschool(?:ers?)?|pre-?k|kindergarten|babies|baby|infants?|grade\s?\d|ages?\s?\d{1,2}|"
                   r"\d{1,2}\s?[-–~]\s?\d{1,2}\s?(?:years?|yrs?|jahre?n?|ans)?|kleinkind\w*|vorschul\w*|kita|"
                   r"tout-petits?|maternelle|\d{1,2}\s?ans)\b|(幼兒|幼童|學齡前|幼稚園|幼兒園|\d{1,2}\s*歲)", re.I),
    trust=re.compile(r"\b(no ads|ad-free|without ads|no in-app purchases?|no data collect\w*|collects? no data|no tracking|"
                     r"offline|no account|kid-?safe|coppa|werbefrei|ohne werbung|keine werbung|keine daten|"
                     r"sans (?:publicité|pub|achats intégrés|compte)|aucune (?:publicité|donnée)|hors ligne)\b|"
                     r"(無廣告|沒有廣告|不收集|不追蹤|離線|免註冊|無內購)", re.I),
    # "ad-free" / "werbefrei" are about ads, not price: an English price word must not follow "-" (same rule as the family copy validator)
    price=re.compile(r"(?<![-\w])(free|discount|sale|cheap|kostenlos|gratis|rabatt|gratuit|gratuite|promo|réduction)(?!\w)|(免費|折扣|特價|限免)", re.I),
    forkids=re.compile(r"\b(for (?:kids|children|toddlers|babies)|für kinder|pour (?:les )?enfants)\b|(兒童專用|給孩子的|專為孩子)", re.I),
    tm=re.compile(r"\b(ghibli|disney|pixar|pok[eé]mon|peppa|paw patrol|bluey|cocomelon|sesame street|minecraft|lego|barbie|"
                  r"marvel|frozen|mickey|hello kitty|sanrio|baby shark|pinkfong|roblox|nintendo|mario|sonic)\b|"
                  r"(吉卜力|迪士尼|寶可夢|佩佩豬|汪汪隊|樂高|冰雪奇緣)", re.I),
    parent=re.compile(r"\b(parental gate|parent(?:al)? (?:zone|area|lock|controls?)|grown-?ups?|elternsperre|verrou parental)\b|(家長閘|家長區)", re.I),
    kidsapp=re.compile(r"\b(kids?|children|child|toddlers?|bab(?:y|ies)|preschool\w*|kindergarten|family|kinder|enfants?)\b|(兒童|幼兒|孩子|寶寶|親子)", re.I),
)


def fold(desc):
    return " ".join([l for l in (desc or "").split("\n") if l.strip()][:3])[:250]


def found(rx, s):
    return sorted({m.group(0).lower() for m in rx.finditer(s or "")})


def kids_md(a, sub, kw, kidscat):
    title, desc = a["trackName"], a.get("description") or ""
    meta = f"{title} {sub} {kw}"
    rows = []
    rows.append(("✅" if a.get("contentAdvisoryRating") == "4+" else "⚠️", "Age rating 4+", f"Currently {a.get('contentAdvisoryRating')}."))
    p = found(RE["price"], meta)
    rows.append(("❌" if p else "✅", "No price words in Name/Subtitle/Keywords (2.3.7)", f"Found {p}." if p else "Clean."))
    fk = bool(RE["forkids"].search(meta))
    rows.append(("✅" if not fk or kidscat == "yes" else "❌" if kidscat == "no" else "⚠️",
                 "\"For Kids\" wording only in the Kids Category (2.3.8)",
                 "Not used." if not fk else "Used; confirm the app is in the Kids Category."))
    t = found(RE["tm"], meta + " " + fold(desc))
    rows.append(("❌" if t else "✅", "No third-party trademarks (4.1(a))", f"Found {t}." if t else "None found."))
    am, ak = bool(RE["age"].search(f"{title} {sub}")), bool(RE["age"].search(kw + " " + fold(desc)))
    rows.append(("✅" if am else "⚠️" if ak else "❌", "Age/stage word in Title or Subtitle",
                 "Yes." if am else "Only in Keywords/description." if ak else "None — try toddler, preschool, ages 3-5."))
    tf, ta = bool(RE["trust"].search(fold(desc))), bool(RE["trust"].search(desc))
    rows.append(("✅" if tf else "⚠️" if ta else "❌", "Trust signal (no ads / no data / offline) in the first 3 lines",
                 "Yes." if tf else "Present but below the 'more' fold." if ta else "Not mentioned."))
    pg = bool(RE["parent"].search(desc))
    rows.append(("✅" if pg else "⚠️" if kidscat == "yes" else "➖", "Description mentions a parental gate", "Yes." if pg else "No."))
    ipad = any(d.startswith("iPad") for d in a.get("supportedDevices") or [])
    ish = len(a.get("ipadScreenshotUrls") or [])
    rows.append(("⚠️" if not ipad else "✅" if ish >= 3 else "❌", "iPad support with ≥3 iPad screenshots", f"{ish} iPad screenshots."))
    rows.append(("✅" if a.get("sellerUrl") else "⚠️", "Developer website", a.get("sellerUrl") or "Missing."))
    out = ["### Kids review & trust checks", "", "| | Check | Detail |", "|---|---|---|"]
    out += [f"| {r[0]} | {r[1]} | {r[2]} |" for r in rows]
    out += ["", "Check by hand before submitting: no third-party ads/analytics SDKs (1.3); parental gate before links, "
            "purchases and permission prompts (1.3); answer the four privacy questions in App Review Notes (2.1); "
            "no embedded YouTube if you choose Made for Kids; Parental Controls / Age Assurance = None (2.3.6); "
            "Made for Kids locks after first approval."]
    return "\n".join(out)


# ── peer benchmark ───────────────────────────────────────────────────────
def quant(vals, q):
    v = sorted(x for x in vals if x is not None)
    if not v:
        return None
    pos = (len(v) - 1) * q
    lo, hi = math.floor(pos), math.ceil(pos)
    return v[lo] + (v[hi] - v[lo]) * (pos - lo)


def bench_md(a, country, entity, term, sub):
    res = api("search", term=term, country=country, entity=entity, limit=50).get("results", [])
    rated = [r for r in res if r["trackId"] != a["trackId"] and r.get("contentAdvisoryRating") == "4+"]
    kids = [r for r in rated if RE["kidsapp"].search((r.get("trackName") or "") + " " + (r.get("description") or "")[:300])]
    kids_only = len(kids) >= 8
    peers = (kids if kids_only else rated)[:20]
    if len(peers) < 5:
        return f"### Peer benchmark\n\nFewer than 5 apps rated 4+ for \"{term}\". Try a broader term."
    my_rank = next((i + 1 for i, r in enumerate(res) if r["trackId"] == a["trackId"]), 0)
    metrics = [
        ("Number of ratings", lambda x: x.get("userRatingCount") or 0, True),
        ("Average rating", lambda x: x.get("averageUserRating") if x.get("userRatingCount") else None, True),
        ("iPhone screenshots", lambda x: len(x.get("screenshotUrls") or []), True),
        ("iPad screenshots", lambda x: len(x.get("ipadScreenshotUrls") or []), True),
        ("Languages", lambda x: len(x.get("languageCodesISO2A") or []), True),
        ("Days since update", lambda x: days_ago(x.get("currentVersionReleaseDate")), False),
        ("Description length", lambda x: len(x.get("description") or ""), True),
    ]
    out = ["### Peer benchmark", "",
           f"Peers: top {len(peers)} apps rated 4+{' that mention kids' if kids_only else ' (fewer than 8 kids apps, so general 4+ apps included)'} "
           f"for \"{term}\" in {country.upper()}. You rank {'#' + str(my_rank) if my_rank else 'outside the top 50'}.", "",
           "| Metric | You | Peer median | Top 25% | Result |", "|---|---|---|---|---|"]
    above = total = 0
    for name, f, up in metrics:
        vals = [f(p) for p in peers]
        med, good, mine = quant(vals, .5), quant(vals, .75 if up else .25), f(a)
        if med is None or mine is None:
            continue
        total += 1
        ok = mine >= med if up else mine <= med
        top = mine >= good if up else mine <= good
        above += ok
        out.append(f"| {name} | {round(mine, 1)} | {round(med, 1)} | {round(good, 1)} | "
                   f"{'🏆 Top' if top else '✅ Above' if ok else '⚠️ Below'} |")
    for name, f, mine in [("Age word in Title", lambda x: bool(RE["age"].search(x.get("trackName") or "")),
                           bool(RE["age"].search(a["trackName"] + " " + sub))),
                          ("Trust signal above the fold", lambda x: bool(RE["trust"].search(fold(x.get("description")))),
                           bool(RE["trust"].search(fold(a.get("description")))))]:
        pct = round(sum(f(p) for p in peers) / len(peers) * 100)
        st = ("🏆 Top" if pct < 50 else "✅ Above") if mine else ("🟡 Even · chance" if pct < 50 else "⚠️ Below")
        total += 1
        above += not st.startswith("⚠️")
        out.append(f"| {name} | {'Yes' if mine else 'No'} | {pct}% of peers | | {st} |")
    v = "🏆 Above the kids-app benchmark" if above >= total - 1 else \
        "👍 Close to the benchmark" if above >= math.ceil(total / 2) else "🔧 Below the benchmark"
    out.insert(2, f"**{above}/{total} — {v}**\n")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["lookup", "ranks", "bench", "kids", "all"])
    ap.add_argument("app", help="App Store URL, app ID, or app name")
    ap.add_argument("--country", default="us")
    ap.add_argument("--entity", default="software", choices=["software", "iPadSoftware", "macSoftware"])
    ap.add_argument("--subtitle", default="")
    ap.add_argument("--keywords", default="")
    ap.add_argument("--limit", type=int, default=15)
    ap.add_argument("--term", default="", help="search term for the peer benchmark")
    ap.add_argument("--kids-category", default="", choices=["", "yes", "no"])
    o = ap.parse_args()
    country = country_from(o.app, o.country)
    a = get_app(o.app, country, o.entity)
    parts = [app_card(a, country)]
    fm = fields_md(a["trackName"], o.subtitle, o.keywords)
    if fm and o.cmd != "lookup":
        parts.append(fm)
    rows = None
    if o.cmd in ("ranks", "all"):
        rows = run_ranks(a, country, o.entity, o.subtitle, o.keywords, o.limit)
        parts.append(ranks_md(rows))
    if o.cmd in ("bench", "all"):
        term = o.term
        if not term and rows:
            best = next((r for r in rows if r["rank"] and r["src"] != "K"), None)
            term = best["kw"] if best else ""
        term = term or " ".join(tokens(a["trackName"])[:2])
        parts.append(bench_md(a, country, o.entity, term, o.subtitle))
    if o.cmd in ("kids", "all"):
        parts.append(kids_md(a, o.subtitle, o.keywords, o.kids_category))
    parts.append(f"---\nInteractive version with the 100-point scorecard: {WEB}?app={a['trackId']}&c={country}")
    print("\n\n".join(parts))


if __name__ == "__main__":
    main()
