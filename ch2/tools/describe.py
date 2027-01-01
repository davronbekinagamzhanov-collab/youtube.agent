#!/usr/bin/env python3
"""Описание ролика: текст, главы, источники, расчёты. python ch2/tools/describe.py p001 -> печатает описание"""
import json,sys,os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),"../episodes",sys.argv[1]);S=json.load(open(D+"/story.json"));M=json.load(open(D+"/meta.json"));T=json.load(open(D+"/timing.json"))["beats"]
o=[M["description"].strip(),"","0:00 "+("The button" if S["id"]=="p001" else "Start")];last=0
for i,b in enumerate(S["beats"]):
    if b[0] and b[0]!="cold":
        t=int(T[i]["t"])
        if t-last>=10:o.append(f"{t//60}:{t%60:02d} {b[0].title()}");last=t
o+=["","SOURCES"]+[f"{a}: {u}" for a,u in M["sources"]]
if M.get("math"):o+=["","OUR MATH",M["math"]]
o+=["","Story, animation and sound made for this channel. The voice is synthetic. New story, new world, same chicken."]
print("\n".join(o))
