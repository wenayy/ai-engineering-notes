import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from anim import *
from svgmovie import SvgMovie as Movie
from PIL import Image, ImageDraw
OUT="../../assets/svg/"

# ---------- 02 memory illusion (svg) ----------
from svgmovie import rgb, esc, FONT, MONOF
seq=[
 ([("system","You are a snarky assistant")],"System prompt = the overall context / character",0,1800),
 ([("system","You are a snarky assistant"),("user","Hi, my name is Ed")],"Turn 1: user speaks",1,1600),
 ([("system","You are a snarky assistant"),("user","Hi, my name is Ed"),("assistant","Hi Ed!")],"LLM replies, and we APPEND the reply to our list",2,1600),
 ([("system","You are a snarky assistant"),("user","Hi, my name is Ed"),("assistant","Hi Ed!"),("user","What's my name?")],"Turn 2: we send ALL 4 messages, not just the new one",3,2000),
 ([("system","You are a snarky assistant"),("user","Hi, my name is Ed"),("assistant","Hi Ed!"),("user","What's my name?"),("assistant","You're Ed.")],"It 'remembers' only because WE re-sent the history",4,2200),
 ([("system","You are a snarky assistant"),("user","What's my name?")],"No history sent = no memory. Memory = your list (or a Session / checkpointer)",1,2600),
]
total=sum(x[3] for x in seq)
cols={"system":"gray","user":"blue","assistant":"orange"}
o=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 540" width="960" height="540" font-family="{FONT}">',
   f'<rect width="960" height="540" fill="{rgb(BG)}"/>',
   f'<text x="24" y="40" font-size="22" font-weight="700" fill="{rgb(TEXT)}">The illusion of memory</text>',
   f'<text x="24" y="70" font-size="15" font-family="{MONOF}" fill="{rgb(MUTED)}">messages = [ ... ]   this WHOLE list is sent on every call</text>',
   f'<rect x="730" y="170" width="190" height="100" rx="12" fill="{rgb("orange")}"/>',
   f'<text x="825" y="208" font-size="18" font-weight="700" fill="{rgb(TEXT)}" text-anchor="middle">LLM</text>',
   f'<text x="825" y="234" font-size="12" fill="{rgb(TEXT)}" text-anchor="middle">stateless: forgets</text>',
   f'<text x="825" y="251" font-size="12" fill="{rgb(TEXT)}" text-anchor="middle">after every call</text>',
   '<rect x="20" y="478" width="920" height="46" rx="10" fill="#282c36"/>']
t=0
for msgs,cap,hl,ms in seq:
    k0,k1=t/total,(t+ms)/total
    def vis():
        kt=["0"]; v=["0"]
        if k0>0: kt.append(f"{k0:.5f}"); v.append("1")
        else: v[0]="1"
        kt.append(f"{k1:.5f}"); v.append("0")
        if k1<1: kt.append("1"); v.append("0")
        return f'<animate attributeName="opacity" calcMode="discrete" dur="{total/1000}s" repeatCount="indefinite" keyTimes="{";".join(kt)}" values="{";".join(v)}"/>'
    g=[f'<g opacity="0">{vis()}']
    y=92
    for i,(role,text) in enumerate(msgs):
        if i==hl: g.append(f'<rect x="55" y="{y-5}" width="630" height="50" rx="13" fill="none" stroke="{rgb("yellow")}" stroke-width="3"/>')
        g.append(f'<rect x="60" y="{y}" width="620" height="40" rx="10" fill="{rgb(cols[role])}"/>')
        g.append(f'<text x="74" y="{y+25}" font-size="14" font-family="{MONOF}" fill="{rgb(TEXT)}">{esc(chr(123)+chr(34)+"role"+chr(34)+": "+chr(34)+role+chr(34)+", "+chr(34)+"content"+chr(34)+": "+chr(34)+text+chr(34)+chr(125))}</text>')
        y+=52
    g.append(f'<text x="480" y="507" font-size="17" fill="{rgb(TEXT)}" text-anchor="middle">{esc(cap)}</text></g>')
    o.append("".join(g)); t+=ms
o.append("</svg>")
open(OUT+"02_memory_illusion.svg","w").write("\n".join(o))

# ---------- 03 workflow patterns (static) ----------
s=Scene(1200,760,"Anthropic's 5 workflow patterns + the Agent (Week 1 theory)")
def lab(x,y,t): return (x,y,t,16,"yellow","b")
txt=[]
# 1 prompt chaining
y=90; txt.append(lab(30,y-25,"1. Prompt chaining — step by step, output feeds next"))
s.box("c1",30,y,110,50,"LLM 1","orange"); s.box("cg",170,y,90,50,"Gate","gray"); s.box("c2",290,y,110,50,"LLM 2","orange"); s.box("c3",430,y,110,50,"LLM 3","orange")
s.edge("c1","cg"); s.edge("cg","c2"); s.edge("c2","c3")
# 2 routing
y=230; txt.append(lab(30,y-25,"2. Routing — a router LLM picks the expert"))
s.box("rin",30,y+30,110,50,"Input","gray"); s.box("rr",170,y+30,110,50,"Router","purple")
for i,n in enumerate(["r1","r2","r3"]): s.box(n,330,y+5+i*55,140,45,f"Specialist {i+1}","orange"); s.edge("rr",n)
s.edge("rin","rr")
# 3 parallel
y=430; txt.append(lab(30,y-25,"3. Parallelization — many at once, then combine"))
s.box("pin",30,y+40,100,50,"Input","gray")
for i,n in enumerate(["p1","p2","p3"]): s.box(n,170,y+i*55,110,45,f"LLM {i+1}","orange"); s.edge("pin",n); s.edge(n,"pag")
s.box("pag",330,y+40,130,50,"Aggregator","green")
# 4 orchestrator-workers
y=90; X=640; txt.append(lab(X,y-25,"4. Orchestrator-workers — planner splits the job"))
s.box("oo",X,y+50,140,55,"Orchestrator","purple")
for i,n in enumerate(["o1","o2","o3"]): s.box(n,X+200,y+i*55,120,45,f"Worker {i+1}","orange"); s.edge("oo",n); s.edge(n,"osy")
s.box("osy",X+380,y+50,140,55,"Synthesizer","green")
# 5 evaluator-optimizer
y=300; txt.append(lab(X,y-25,"5. Evaluator-optimizer — generate, judge, retry"))
s.box("eg",X,y+20,160,60,"Generator","orange"); s.box("ee",X+300,y+20,160,60,"Evaluator","red")
s.edge("eg","ee","solution",bend=-40); s.edge("ee","eg","rejected + feedback",bend=-40,side="below")
# agent
y=470; txt.append(lab(X,y-25,"Agent — LLM decides its own path, in a loop, with tools"))
s.box("ah",X,y+30,120,55,"Human","gray"); s.box("al",X+200,y+30,140,55,"LLM","orange"); s.box("ae",X+420,y+30,120,55,"Tools/Env","green")
s.edge("ah","al"); s.edge("al","ae","action",bend=-35); s.edge("ae","al","feedback",bend=-35,side="below")
_m=Movie(s); _m.hold(1000,caption="Workflows = YOU decide the path (predictable).  Agents = the LLM decides the path (powerful, less predictable)."); _m.save(OUT+"03_patterns.svg",extra_text=txt)

# ---------- 04 sales orchestration ----------
s=Scene(960,540,"Week 2: Orchestrating the SDR (Sales Development Rep)")
s.box("mgr",40,215,180,80,"Sales Manager","purple","planning agent")
for i,(n,t) in enumerate([("a1","Professional"),("a2","Humorous"),("a3","Executive")]):
    s.box(n,330,70+i*125,180,70,t,"orange","agent .as_tool()")
s.box("send",640,215,170,80,"send_email","green","@function_tool")
s.box("picker",640,390,170,70,"Sales Picker","blue","handoff target")
for n in ["a1","a2","a3"]: s.edge("mgr",n); s.edge(n,"mgr",bend=0)
s.edge("mgr","send",bend=-60); s.edge("mgr","picker","handoff",bend=60)
m=Movie(s)
m.hold(1500,caption="One agent can use OTHER agents as tools")
m.move_many([("mgr","a1"),("mgr","a2"),("mgr","a3")],"write email",caption="Tool call ×3: \"write a sales email\" (each draft from a different style)",active=["a1","a2","a3"])
m.move_many([("a1","mgr"),("a2","mgr"),("a3","mgr")],"draft",caption="Agents-as-tools: control comes BACK (A → B → A)",active=["mgr"])
m.hold(900,active=["mgr"],caption="The manager compares the 3 drafts and picks the best one")
m.move("mgr","send","best email",caption="Then calls the send_email tool (a plain python function)",active=["send"])
m.hold(1000,caption="Alternative: a HANDOFF passes control ACROSS (A → B), it never comes back")
m.move("mgr","picker","conversation",caption="Handoff = A → B (one-way). Ed finds handoffs less reliable than tools.",active=["picker"])
m.hold(1800,caption="My memory trick: TOOL = Boomerang (comes back)   •   HANDOFF = Relay baton (passed on)")
m.save(OUT+"04_sales_orchestration.svg")

# ---------- 05 deep research ----------
s=Scene(960,540,"Week 2: Deep Research (orchestrated by CODE)")
s.box("q",30,225,130,70,"Query","gray")
s.box("plan",200,225,150,70,"Planner","purple","output_type=Plan")
for i in range(5): s.box(f"s{i}",400,60+i*85,150,60,f"Search agent {i+1}","orange","WebSearchTool")
s.box("wr",600,225,150,70,"Writer","blue","ReportData")
s.box("em",790,225,140,70,"Emailer","green","send_email")
s.edge("q","plan")
for i in range(5): s.edge("plan",f"s{i}"); s.edge(f"s{i}","wr")
s.edge("wr","em")
m=Movie(s)
m.hold(1300,caption="4 agents, each with ONE job. Python code calls Runner.run() for each step")
m.move("q","plan","\"AI agent frameworks\"",caption="1. Planner returns a STRUCTURED OUTPUT: a list of 5 searches (Pydantic)",active=["plan"])
m.move_many([("plan",f"s{i}") for i in range(5)],None,caption="2. asyncio.gather → 5 searches run in PARALLEL",active=[f"s{i}" for i in range(5)])
m.move_many([(f"s{i}","wr") for i in range(5)],None,caption="3. 5 short summaries go to the Writer",active=["wr"])
m.hold(900,active=["wr"],caption="Writer returns ReportData: short_summary, markdown_report, follow_up_questions")
m.move("wr","em","report",caption="4. Emailer turns the report into a nice HTML email and sends it",active=["em"])
m.hold(1800,caption="My memory trick: P-S-W-E = \"Plan, Search, Write, Email\"")
m.save(OUT+"05_deep_research.svg")
