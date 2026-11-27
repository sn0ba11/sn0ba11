"""Render public GitHub contribution activity as a deterministic sage SVG."""
import json
import os
import random
import urllib.request
from pathlib import Path

query = """query { user(login:"sn0ba11") { contributionsCollection { contributionCalendar { weeks { contributionDays { date contributionCount } } } } } }"""
req = urllib.request.Request("https://api.github.com/graphql", data=json.dumps({"query":query}).encode(), headers={"Authorization":"Bearer "+os.environ["GH_TOKEN"],"Content-Type":"application/json","User-Agent":"profile-activity"})
with urllib.request.urlopen(req, timeout=30) as response:
    payload = json.load(response)
if payload.get("errors"):
    raise RuntimeError("GitHub API returned errors")
weeks = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
counts = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks]
peak = max(1, *counts)
rng = random.Random(42)
points = [(28+i*844/max(1,len(counts)-1), 141-92*c/peak) for i,c in enumerate(counts)]
line = " ".join(f"{x:.1f},{y:.1f}" for x,y in points)
sketch = " ".join(f"{x+rng.uniform(-1,1):.1f},{y+rng.uniform(-2,2):.1f}" for x,y in points)
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="273" viewBox="0 0 900 273" role="img" aria-label="Public GitHub contribution activity">','<rect width="900" height="273" rx="12" fill="#151d19"/>','<g font-family="monospace" fill="#c6d6c3"><text x="28" y="29" font-size="14" letter-spacing="2">ACTIVITY / LAST YEAR</text>',f'<text x="872" y="29" text-anchor="end" font-size="12">{sum(counts)} contributions</text></g>']
for y in (49,72,95,118,141):
    svg.append(f'<path d="M28 {y} Q450 {y+1} 872 {y}" fill="none" stroke="#394b3e" stroke-dasharray="3 5"/>')
svg.extend([f'<polygon points="28,141 {line} 872,141" fill="#91af95" opacity=".10"/>',f'<polyline points="{line}" fill="none" stroke="#aac3a4" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>',f'<polyline points="{sketch}" fill="none" stroke="#aac3a4" opacity=".35" stroke-width="1"/>'])
palette = ["#26362c","#405c47","#608365","#86a787","#c6d6c3"]
daily_peak = max(1, *(d["contributionCount"] for w in weeks for d in w["contributionDays"]))
from datetime import date
for i,w in enumerate(weeks):
    for d in w["contributionDays"]:
        c=d["contributionCount"]
        level=0 if c==0 else min(4,1+int(3*c/daily_peak))
        x=28+i*844/max(1,len(weeks))
        y=157+((date.fromisoformat(d["date"]).weekday()+1)%7)*13
        svg.append(f'<rect x="{x:.1f}" y="{y}" width="12" height="10" rx="1.5" fill="{palette[level]}" transform="rotate({rng.uniform(-2,2):.1f} {x+6:.1f} {y+5})"/>')
svg.append('<text x="28" y="260" font-family="monospace" font-size="10" fill="#91af95">WEEKLY ACTIVITY / DAILY CONTRIBUTIONS</text></svg>')
Path("assets/activity.svg").write_text("\n".join(svg)+"\n", encoding="utf-8")
