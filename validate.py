"""news.json 점검. 문제가 있으면 1로 끝난다. 사용: python3 validate.py"""
import json, re, sys
from datetime import datetime, timedelta, timezone
d = json.load(open("news.json", encoding="utf-8")); err = []
def need(ok, msg):
    if not ok: err.append(msg)
now = datetime.now(timezone(timedelta(hours=9)))
u = datetime.fromisoformat(d["updated"])
need(u <= now + timedelta(minutes=30), "updated가 미래입니다")
I = d["issues"]; ids = [i["id"] for i in I]
need(3 <= len(I) <= 12, "쟁점은 3~12개여야 합니다"); need(len(ids) == len(set(ids)), "쟁점 id가 겹칩니다")
for i in I:
    t = i["id"]
    need(re.fullmatch(r"[a-z0-9-]+", t), t + ": id 형식")
    need(i["field"] in ("교원·안전", "대입·수능", "고교학점제", "수업·평가·AI", "진로"), t + ": field 값")
    need(re.fullmatch(r"\d{4}-\d\d-\d\d", i["date"]) and i["date"] <= now.strftime("%Y-%m-%d"), t + ": date")
    need(all(i.get(k) for k in ("title", "fact", "check")), t + ": title, fact, check 필요")
    need(len(i["articles"]) >= 2, t + ": 출처 2곳 이상 필요")
    for a in i["articles"]:
        need(all(a.get(k) for k in "hmdu") and a["u"].startswith("https://"), t + ": 기사 h, m, d, u(https)")
    for s in i["sides"]:
        need(s["kind"] in ("gov", "union", "assembly", "press") and s["who"] and s["say"], t + ": sides 값")
        need(s["src"] and all(0 <= n < len(i["articles"]) for n in s["src"]), t + ": sides.src 번호")
    o = i.get("official") or {}; src = o.get("src", [])
    need(o.get("v") in ("deny", "match", "part", "none") and o.get("say"), t + ": official.v(deny, match, part, none)와 say 필요")
    need(all(0 <= n < len(i["articles"]) for n in src) and (src or o.get("v") == "none"), t + ": official.src 번호")
    need(o.get("v") not in ("deny", "match") or any(i["articles"][n].get("o") for n in src if n < len(i["articles"])), t + ": deny, match는 공식 자료(o:1) 근거 필요")
    need(i["sides"] or i.get("missing"), t + ": sides가 없으면 missing 필요")
    need(len(i["ask"]) == 3 and all(k["q"] and k["p"] for k in i["ask"]) and [bool(k.get("s")) for k in i["ask"]] == [True, True, False], t + ": ask 3개 필요(앞의 2개는 s 있음, 마지막은 s 없음)")
need([s["n"] for s in d["sources"]] == ["교육부", "서울시교육청", "경기도교육청", "한국교육신문", "교육언론 창", "EBS 뉴스"], "sources 6곳의 이름과 순서")
for s in d["sources"]:
    need(s["u"].startswith("https://") and s["a"] and all(a["h"] and a["d"] and a["u"].startswith("https://") for a in s["a"]), s["n"] + ": 링크")
print("\n".join(err) or f"정상: 쟁점 {len(I)}개, 기사 {sum(len(i['articles']) for i in I)}건"); sys.exit(bool(err))
