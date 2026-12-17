#!/usr/bin/env python3
"""news.json의 판례·뉴스를 홈페이지 HTML에 미리 넣는다(자바스크립트를 실행하지 않는 검색엔진·AI도 읽을 수 있게).
페이지를 연 뒤에는 기존 스크립트가 최신 news.json으로 다시 채운다. 사용: python3 build_news.py"""
import json, html, os, re
ROOT = os.path.dirname(os.path.abspath(__file__))
e = lambda s: html.escape(str(s or ""), quote=True)
safe = lambda u: u if str(u or "").startswith("https://") else "#"
d = json.load(open(os.path.join(ROOT, "news.json"), encoding="utf-8"))
cases = "".join(
    (lambda dt: f'<li><div class="badge"><span class="court">{e(c.get("court"))}</span><span class="md">{e(dt[1] if len(dt)>1 else "")}.{e(dt[2] if len(dt)>2 else "")}</span><span class="yr">{e(dt[0])}</span></div>'
     f'<div><h4><a href="{e(safe(c.get("url")))}" target="_blank" rel="noopener">{e(c.get("title"))}</a></h4><p>{e(c.get("summary"))}</p>'
     + (f'<div class="point"><b>실무 포인트</b> {e(c.get("point"))}</div>' if c.get("point") else "")
     + f'<div class="meta">{e(" | ".join(x for x in [c.get("tax"), c.get("caseNo"), c.get("result")] if x))}</div></div></li>')((c.get("date") or "").split("-"))
    for c in d.get("cases", [])[:4]) or '<li class="empty">새 판례가 들어오면 정리해 올립니다.</li>'
heads = "".join(f'<li><a href="{e(safe(n.get("url")))}" target="_blank" rel="noopener">{e(n.get("title"))}</a><span class="src">{e(n.get("source"))} {e(n.get("time"))}</span></li>'
                for n in d.get("news", [])[:8]) or '<li class="empty">새 뉴스를 모으고 있습니다.</li>'
p = os.path.join(ROOT, "site", "index.html")
s = open(p, encoding="utf-8").read()
s = re.sub(r'(<ol class="cases" id="cases">).*?(</ol>)', lambda m: m.group(1) + cases + m.group(2), s, count=1, flags=re.S)
s = re.sub(r'(<ol class="headlines" id="headlines">).*?(</ol>)', lambda m: m.group(1) + heads + m.group(2), s, count=1, flags=re.S)
if d.get("updated"):
    s = re.sub(r'(<p class="fine" id="news-updated">).*?(</p>)', lambda m: m.group(1) + e(f'업데이트: {d["updated"]} · 제목을 누르면 원문으로 이동합니다.') + m.group(2), s, count=1, flags=re.S)
open(p, "w", encoding="utf-8").write(s)
print("news prerendered:", len(d.get("cases", [])[:4]), "cases,", len(d.get("news", [])[:8]), "news")
