# Course map, built with the diagram-animation skill's rules: nodes -> edges -> labels, flowing connectors, reduced-motion fallback
W=[("Week 1","Foundations","Raw API + hand-built loop","Digital Twin","#ff7a00"),
   ("Week 2","OpenAI Agents SDK","Agent • Runner • tools • handoffs","SDR + Deep Research","#2d80b4"),
   ("Week 3","CrewAI","agents.yaml • tasks.yaml • crews","Stock Picker + Eng Team","#2ea05a"),
   ("Week 4","LangGraph / LangChain","graphs • create_agent • deep agents","Sidekick","#8250be"),
   ("Week 5","6 frameworks + A2A","same 5 steps everywhere","Agent Loop arcade","#c8508c"),
   ("Week 6","MCP","use + build servers • context eng.","Autonomous Traders","#149696")]
pos=[(40,80),(350,80),(660,80),(660,300),(350,300),(40,300)]
bw,bh=260,150
css=["text{fill:#e6e8ee;font-family:Inter,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif}",
".t{font-size:22px;font-weight:700}.w{font-size:13px;font-weight:700;fill:#11131899}.n{font-size:18px;font-weight:700}.s{font-size:12.5px}.p{font-size:13px;font-weight:700;fill:#ecad0a}",
".node{opacity:0;transform-box:fill-box;transform-origin:center;animation:pop .45s cubic-bezier(.34,1.56,.64,1) forwards}",
"@keyframes pop{from{opacity:0;transform:scale(.8)}to{opacity:1;transform:scale(1)}}",
".edge{fill:none;stroke:#6e7482;stroke-width:3;stroke-dasharray:1;stroke-dashoffset:1;animation:draw .5s ease-in-out forwards}",
"@keyframes draw{to{stroke-dashoffset:0}}",
".flow{fill:none;stroke:#ecad0a;stroke-width:3;stroke-dasharray:8 8;opacity:0;animation:fadein .3s forwards,march .6s linear infinite}",
"@keyframes march{to{stroke-dashoffset:-16}}@keyframes fadein{to{opacity:1}}",
".lab{opacity:0;animation:fadein .4s forwards}",
"@media (prefers-reduced-motion: reduce){.node,.lab,.flow{opacity:1;animation:none}.edge{stroke-dashoffset:0;animation:none}}"]
o=[]
o.append('<text x="24" y="44" class="t">The course map: 6 weeks, 6 ways to build the same idea</text>')
# nodes
for i,((wk,fw,sub,proj,col),(x,y)) in enumerate(zip(W,pos)):
    d=0.3+i*0.35
    o.append(f'<g class="node" style="animation-delay:{d:.2f}s"><rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="14" fill="{col}"/>'
             f'<text x="{x+16}" y="{y+28}" class="w">{wk.upper()}</text><text x="{x+16}" y="{y+56}" class="n">{fw}</text>'
             f'<text x="{x+16}" y="{y+80}" class="s">{sub}</text></g>')
# edges (after all nodes)
def c(i):
    x,y=pos[i]; return x+bw/2,y+bh/2
paths=[]
for i in range(5):
    (x1,y1),(x2,y2)=pos[i],pos[i+1]
    if y1==y2:
        if x2>x1: a=(x1+bw,y1+bh/2); b=(x2,y2+bh/2)
        else: a=(x1,y1+bh/2); b=(x2+bw,y2+bh/2)
    else: a=(x1+bw/2,y1+bh); b=(x2+bw/2,y2)
    paths.append(f"M{a[0]:.0f} {a[1]:.0f}L{b[0]:.0f} {b[1]:.0f}")
for i,p in enumerate(paths):
    d=0.3+6*0.35+i*0.3
    o.append(f'<path d="{p}" pathLength="1" class="edge" style="animation-delay:{d:.2f}s"/>')
# labels (projects) after edges
for i,((wk,fw,sub,proj,col),(x,y)) in enumerate(zip(W,pos)):
    d=0.3+6*0.35+5*0.3+i*0.25
    o.append(f'<g class="lab" style="animation-delay:{d:.2f}s"><rect x="{x+12}" y="{y+100}" width="{bw-24}" height="34" rx="8" fill="#111318cc"/>'
             f'<text x="{x+24}" y="{y+122}" class="p">Project: {proj}</text></g>')
# flowing connectors last, looping
d=0.3+6*0.35+5*0.3+6*0.25+0.2
for p in paths:
    o.append(f'<path d="{p}" class="flow" style="animation-delay:{d:.2f}s,{d:.2f}s"/>')
o.append(f'<g class="lab" style="animation-delay:{d:.2f}s"><rect x="20" y="482" width="920" height="46" rx="10" fill="#282c36"/>'
         '<text x="480" y="511" text-anchor="middle" style="font-size:17px">Every week: an LLM + tools + a loop. Only the framework\'s spelling changes.</text></g>')
svg=('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 540" width="960" height="540">'
     f'<style>{"".join(css)}</style><rect width="960" height="540" fill="#111318"/>'+"".join(o)+'</svg>')
open('../../assets/svg/00_course_map.svg','w').write(svg)
print(len(svg))
