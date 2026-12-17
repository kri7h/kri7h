import os, json, urllib.request, textwrap
from datetime import date
from xml.sax.saxutils import escape as esc

USER = "kri7h"
TOKEN = os.environ.get("GITHUB_TOKEN")

# Fallback data (used only when no token, e.g. first local run)
repos = [
  {"name":"snapfeed","description":"Full-stack social media app (React, Node.js, Express, MongoDB) with JWT authentication and ImageKit uploads.","stars":0,"lang":"JavaScript","color":"#f1e05a"},
  {"name":"echoflow","description":"Full-stack music streaming web app (React, Tailwind, Node, Express, MongoDB) with song search, audio player and playlists.","stars":0,"lang":"CSS","color":"#563d7c"},
]
days = [0]*182  # 26 weeks x 7

if TOKEN:
    q = """query($u:String!){user(login:$u){
      contributionsCollection{contributionCalendar{weeks{contributionDays{contributionCount}}}}
      repositories(first:4,orderBy:{field:PUSHED_AT,direction:DESC},privacy:PUBLIC,isFork:false){
        nodes{name description stargazerCount primaryLanguage{name color}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query":q,"variables":{"u":USER}}).encode(),
        headers={"Authorization":"bearer "+TOKEN,"Content-Type":"application/json"})
    u = json.load(urllib.request.urlopen(req))["data"]["user"]
    flat = [d["contributionCount"] for w in u["contributionsCollection"]["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    flat = flat[-182:]
    days = [0]*(182-len(flat)) + flat
    repos = [{"name":n["name"],"description":n["description"] or "","stars":n["stargazerCount"],
              "lang":(n["primaryLanguage"] or {}).get("name",""),"color":(n["primaryLanguage"] or {}).get("color","#888")}
             for n in u["repositories"]["nodes"]]

# ---------- repo cards ----------
for r in repos:
    lines = textwrap.wrap(r["description"], 52)[:3]
    desc = "".join(f'<text x="28" y="{78+i*22}" font-size="15" fill="#9aa7ad">{esc(l)}</text>' for i,l in enumerate(lines))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="480" height="190" viewBox="0 0 480 190" font-family="'Segoe UI',Arial,sans-serif">
<rect x="1" y="1" width="478" height="188" rx="14" fill="#10161a" stroke="#22303a" stroke-width="2"/>
<rect x="28" y="26" width="26" height="26" rx="5" fill="#d4ff1f"/>
<text x="41" y="45" font-size="13" font-weight="800" fill="#0b0d0c" text-anchor="middle">{{ }}</text>
<text x="66" y="46" font-size="22" font-weight="700" fill="#fff">{esc(r["name"])}</text>
{desc}
<circle cx="34" cy="165" r="6" fill="{esc(r["color"])}"/>
<text x="46" y="170" font-size="14" fill="#c5d0d5">{esc(r["lang"])}</text>
<text x="452" y="170" font-size="14" fill="#9aa7ad" text-anchor="end">★ {r["stars"]}</text>
</svg>'''
    open(f'card-{r["name"]}.svg','w').write(svg)

# ---------- expedition log ----------
def level(n):
    return 0 if n==0 else 1 if n<3 else 2 if n<6 else 3 if n<10 else 4
pal = ["#e7dfc6","#c3d4b0","#9fc08f","#6fa56f","#3f7d52"]
cells = ""
for i,n in enumerate(days):
    w,d = divmod(i,7)
    cells += f'<rect x="{w*17}" y="{d*17}" width="14" height="14" rx="3" fill="{pal[level(n)]}"/>'
active = sum(1 for n in days if n>0)
best = cur = 0
for n in days:
    cur = cur+1 if n>0 else 0
    best = max(best,cur)
total = sum(days)
stat = lambda y,l,v: f'<text x="640" y="{y}" font-family="Courier New,monospace" font-size="11" letter-spacing="2" fill="#6b6650">{l}</text><text x="640" y="{y+28}" font-family="Georgia,serif" font-size="28" font-weight="700" fill="#1f2a3a">{v}</text>'
log = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="300" viewBox="0 0 1000 300">
<rect x="1" y="1" width="998" height="298" rx="16" fill="#f3ecd9"/>
<rect x="10" y="10" width="980" height="280" rx="10" fill="none" stroke="#c9bf9f" stroke-width="1.5" stroke-dasharray="5 4"/>
<text x="48" y="52" font-family="Courier New,monospace" font-size="12" letter-spacing="3" fill="#c0392b">◆ EXPEDITION LOG · 26 WEEKS</text>
<g transform="translate(48,82)">{cells}</g>
{stat(110,"DAYS ACTIVE",f"{active} days")}
{stat(172,"LONGEST STREAK",f"{best} days")}
{stat(234,"CONTRIBUTIONS",f"{total:,}")}
<g transform="translate(930,50)"><circle r="22" fill="none" stroke="#c9bf9f" stroke-width="1.5"/><path d="M0 -16 L5 0 L0 16 L-5 0Z" fill="#c0392b"/><text y="-26" font-size="9" text-anchor="middle" fill="#6b6650" font-family="Courier New,monospace">N</text></g>
</svg>'''
open('expedition.svg','w').write(log)
print("ok", len(repos), "cards; active", active, "best", best, "total", total)
