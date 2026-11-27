import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from anim import *
from svgmovie import SvgMovie as Movie
OUT="../../assets/svg/"

# ---------- 06 CrewAI ----------
s=Scene(960,540,"Week 3: CrewAI — Agents + Tasks = Crew")
s.box("ay",30,80,200,70,"agents.yaml","gray","role • goal • backstory • llm")
s.box("ty",30,190,200,70,"tasks.yaml","gray","description • expected_output")
s.box("cp",30,300,200,70,"crew.py","gray","@CrewBase @agent @task @crew")
s.box("t1",330,110,170,70,"research_task","orange","agent: researcher")
s.box("t2",330,300,170,70,"analysis_task","orange","agent: analyst")
s.box("out",600,300,150,70,"report.md","green","output_file")
s.box("mgr",600,90,170,70,"Manager","purple","hierarchical only")
s.box("k",800,200,130,70,"kickoff()","blue","inputs={company}")
s.edge("ay","cp"); s.edge("ty","cp")
s.edge("t1","t2","context"); s.edge("t2","out")
s.edge("mgr","t1","delegates",bend=-20,style="dash"); s.edge("mgr","t2",bend=30,style="dash")
s.edge("k","t1",bend=20)
m=Movie(s)
m.hold(1500,caption="Prompts/config live in YAML; crew.py wires agents + tasks into a Crew")
m.hold(1400,active=["ay","ty"],caption="{company} placeholders in YAML get filled from kickoff(inputs=...)")
m.move("k","t1","company=Tesla",active=["t1"],caption="Process.sequential: tasks run in order, top to bottom")
m.move("t1","t2","research notes",active=["t2"],caption="context: [research_task] → the output of task 1 is given to task 2")
m.move("t2","out","markdown",active=["out"],caption="Last task writes output_file (output_pydantic gives structured output)")
m.hold(1000,active=["mgr"],caption="Process.hierarchical: a Manager agent (allow_delegation=True) decides who does what")
m.move("mgr","t1","delegate",active=["t1"],caption="Stock Picker crew uses hierarchical + memory=True")
m.hold(1900,caption="My memory trick: R-G-B = Role, Goal, Backstory (an agent's \"colour\")  •  D-E = Description, Expected output")
m.save(OUT+"06_crewai.svg")

# ---------- 07 LangGraph ----------
s=Scene(960,560,"Week 4: LangGraph — nodes, edges, state")
s.box("start",40,220,110,60,"START","gray")
s.box("chat",230,210,170,80,"chatbot","orange","llm_with_tools")
s.box("tools",230,390,170,70,"tools","green","ToolNode")
s.box("tr",520,210,170,80,"translator","blue","writes 'spanish'")
s.box("end",780,220,120,60,"END","gray")
s.box("state",470,70,330,75,"State (TypedDict)","purple","messages: Annotated[list, add_messages]")
s.edge("start","chat"); s.edge("chat","tools","tools_condition",bend=-40); s.edge("tools","chat",bend=-40)
s.edge("chat","tr","no tool → END"); s.edge("tr","end")
m=Movie(s)
m.hold(1500,caption="A graph = Python functions (nodes) joined by edges. The State flows through.")
m.move("start","chat","user msg",active=["chat"],caption="Super-step 1: chatbot node calls the LLM")
m.move("chat","tools","tool_calls",active=["tools"],caption="tools_condition: the LLM asked for a tool → go to ToolNode")
m.move("tools","chat","ToolMessage",active=["chat"],caption="Edge back to chatbot — this cycle IS the agent loop")
m.hold(800,active=["state"],caption="Reducer add_messages = APPEND new messages (not overwrite)")
m.move("chat","tr","final answer",active=["tr"],caption="No tool needed → mapped to the translator node")
m.move("tr","end","spanish",active=["end"],caption="Plain fields (no reducer) are simply replaced")
m.hold(1900,caption="Memory: compile(checkpointer=MemorySaver()) + thread_id → snapshot after every super-step (time travel!)")
m.save(OUT+"07_langgraph.svg")

# ---------- 08 LangChain layers (static) ----------
s=Scene(960,560,"Week 4: The 4 layers (control ↔ convenience)")
L=[("l4","4. Harness — deepagents: create_deep_agent()","planning todo • filesystem • sub-agents • skills","purple"),
   ("l3","3. Agent — langchain: create_agent()","model + tools + prompt + middleware","orange"),
   ("l2","2. Orchestration — langgraph: StateGraph","nodes • edges • state • checkpoints","blue"),
   ("l1","1. Building blocks — langchain-core","ChatOpenAI • @tool • messages • with_structured_output","green")]
for i,(n,t,sub,c) in enumerate(L):
    s.box(n,90+i*25,80+i*95,700-i*50,75,t,c,sub)
_m=Movie(s); _m.hold(1000,caption="Each layer is BUILT ON the one below: create_agent() returns a LangGraph graph"); _m.save(OUT+"08_langchain_layers.svg", extra_text=[(840,95,"more",14,"yellow","b"),(822,113,"convenience",14,"yellow","b"),(840,420,"more",14,"teal","b"),(838,438,"control",14,"teal","b")])


# ---------- 09 Sidekick ----------
s=Scene(960,540,"Week 4 project: Sidekick (worker + evaluator loop)")
s.box("u",30,215,150,80,"You","gray","task + success criteria")
s.box("w",290,200,210,110,"Worker","orange","create_agent + middleware")
s.box("t",290,390,210,70,"Tools","green","browser • files • search • push")
s.box("e",620,200,190,110,"Evaluator","red","structured output")
s.box("h",620,60,190,70,"Human approval","purple","HumanInTheLoop")
s.edge("u","w"); s.edge("w","t",bend=-40); s.edge("t","w",bend=-40)
s.edge("w","e","answer + tools used",bend=-40); s.edge("e","w","feedback, retry",bend=-40,side="below")
s.edge("w","h","pause",bend=-30,style="dash"); s.box("done",835,215,105,80,"Done ✓","teal","shown to you")
s.edge("e","done")
m=Movie(s)
m.hold(1400,caption="Your co-worker: give it a task AND a definition of success")
m.move("u","w","task",active=["w"],caption="1. Worker (one create_agent) starts, writes a todo plan (TodoListMiddleware)")
m.move("w","t","browser",active=["t"],caption="2. It uses tools: Playwright browser (MCP), files, Serper search, Wikipedia")
m.move("t","w","result",active=["w"])
m.move("w","h","push?",active=["h"],caption="Sensitive tool (push / need human for login) → pauses for YOUR approval")
m.move("w","e","answer",active=["e"],caption="3. Evaluator checks the answer against the success criteria")
m.move("e","w","not yet",active=["w"],caption="Not met → feedback goes back, worker tries again (max 3 attempts)")
m.move("w","e","better answer",active=["e"])
m.move("e","done","success",active=["done"],caption="Met (or needs your input) → stop and show you")
m.hold(1900,caption="My memory trick: W.E.T. — Worker does it, Evaluator checks, Try again")
m.save(OUT+"09_sidekick.svg")
