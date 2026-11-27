import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from anim import *
from PIL import Image, ImageDraw
OUT="../../assets/gifs/"

# ---------- 02 memory illusion ----------
def mem_frame(msgs, caption, hl=None, title="The illusion of memory"):
    W,H=960,540
    img=Image.new("RGB",(W*S,H*S),BG); d=ImageDraw.Draw(img)
    d.text((24*S,16*S),title,font=font(22),fill=TEXT)
    d.text((24*S,52*S),"messages = [ ... ]   ← this whole list is sent on EVERY call",font=font(15,"m"),fill=MUTED)
    colors={"system":"gray","user":"blue","assistant":"orange","tool":"green"}
    y=90
    for i,(role,text) in enumerate(msgs):
        c=COLORS[colors[role]]
        x=60
        d.rounded_rectangle([x*S,y*S,(x+620)*S,(y+40)*S],radius=10*S,fill=c)
        if hl==i: d.rounded_rectangle([(x-5)*S,(y-5)*S,(x+625)*S,(y+45)*S],radius=13*S,outline=COLORS["yellow"],width=3*S)
        d.text(((x+14)*S,(y+20)*S),f'{{"role": "{role}", "content": "{text}"}}',font=font(14,"m"),fill=TEXT,anchor="lm")
        y+=50
    d.rounded_rectangle([730*S,170*S,920*S,270*S],radius=12*S,fill=COLORS["orange"])
    d.text((825*S,205*S),"LLM",font=font(18),fill=TEXT,anchor="mm")
    d.text((825*S,235*S),"stateless: forgets",font=font(12,"r"),fill=TEXT,anchor="mm")
    d.text((825*S,252*S),"after every call",font=font(12,"r"),fill=TEXT,anchor="mm")
    d.rounded_rectangle([20*S,(H-62)*S,(W-20)*S,(H-16)*S],radius=10*S,fill=PANEL)
    d.text((W/2*S,(H-39)*S),caption,font=font(17,"r"),fill=TEXT,anchor="mm")
    return img.resize((W,H),Image.LANCZOS)
F=[];D=[]
seq=[
 ([("system","You are a snarky assistant")],"System prompt = the overall context / character",0,1500),
 ([("system","You are a snarky assistant"),("user","Hi, my name is Ed")],"Turn 1: user speaks",1,1300),
 ([("system","You are a snarky assistant"),("user","Hi, my name is Ed"),("assistant","Hi Ed!")],"LLM replies — we APPEND the reply to our list",2,1300),
 ([("system","You are a snarky assistant"),("user","Hi, my name is Ed"),("assistant","Hi Ed!"),("user","What's my name?")],"Turn 2: we send ALL 4 messages, not just the new one",3,1600),
 ([("system","You are a snarky assistant"),("user","Hi, my name is Ed"),("assistant","Hi Ed!"),("user","What's my name?"),("assistant","You're Ed.")],"It 'remembers' only because WE re-sent the history",4,1800),
 ([("system","You are a snarky assistant"),("user","What's my name?")],"Without history → it has no idea. Memory = your list (or a Session / checkpointer)",1,2200),
]
for msgs,cap,hl,ms in seq:
    F.append(mem_frame(msgs,cap,hl)); D.append(ms)
pal=[f.convert("P",palette=Image.ADAPTIVE,colors=96) for f in F]
pal[0].save(OUT+"02_memory_illusion.gif",save_all=True,append_images=pal[1:],duration=D,loop=0)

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
img=s.render(caption="Workflows = YOU decide the path (predictable).  Agents = the LLM decides the path (powerful, less predictable).",extra_text=txt)
img.save(OUT+"03_patterns.png")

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
m.hold(1800,caption="Mnemonic: TOOL = Boomerang (comes back)   •   HANDOFF = Relay baton (passed on)")
m.save(OUT+"04_sales_orchestration.gif")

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
m.hold(1800,caption="Mnemonic: P-S-W-E = \"Plan, Search, Write, Email\"")
m.save(OUT+"05_deep_research.gif")
