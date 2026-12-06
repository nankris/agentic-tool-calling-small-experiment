"""Checks blog.md against raw data. Prints PASS/FAIL per claim. No API calls."""
import json, re, os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
blog=open(os.path.join(ROOT,"blog.md")).read()
S=json.load(open(os.path.join(HERE,"summary.json")))
rows=[json.loads(l) for l in open(os.path.join(HERE,"results.jsonl"))]
tr=[json.loads(l) for l in open(os.path.join(HERE,"trace.jsonl"))]
rt=json.load(open(os.path.join(HERE,"react_turns_summary.json")))
before=json.load(open(os.path.join(ROOT,"outputs/summary_v2_before_harness_fix.json")))
fails=0
def chk(name, cond):
    global fails
    print(("PASS " if cond else "FAIL ")+name); fails+= (not cond)
def has(s): return s in blog
A=S["agents"]
# recompute from raw rows, then compare to summary and blog
def cnt(a,fl=False,g=None):
    return sum(r["correct"] for r in rows if r["agent"]==a and r["flaky"]==fl and (g is None or r["task_group"]==g))
for a,exp in (("no_tools",3),("single_call",28),("react",34),("plan_execute",34),("plan_execute_replan4",34),("react_reflect",36)):
    chk(f"raw std correct {a}={exp} == summary", cnt(a)==exp==A[a]["correct_runs"])
chk("blog states 3,28,34,34,34,36 bullets", all(has(x) for x in ["`no_tools`: 3.","`single_call`: 28.","`react`: 34.","`plan_execute` (1 replan): 34.","`plan_execute_replan4`: 34.","`react_reflect`: 36."]))
grp={"single_call":("single_step",12,"multi_step",11,"complex",5),"react":(12,12,10),"plan_execute":(11,11,12),"plan_execute_replan4":(11,12,11)}
chk("single_call groups 12/11/5", [cnt("single_call",g=g) for g in("single_step","multi_step","complex")]==[12,11,5])
for a in("react","plan_execute","plan_execute_replan4"):
    chk(f"{a} groups", [cnt(a,g=g) for g in("single_step","multi_step","complex")]==list(grp[a]))
for a,(fl,exp) in {"react":(True,36),"plan_execute":(True,22),"plan_execute_replan4":(True,35)}.items():
    chk(f"flaky {a}={exp}", cnt(a,True)==exp==S["flaky_condition"][a]["flaky_correct"])
chk("before-fix plan_execute 32 std, 9 flaky", before["agents"]["plan_execute"]["correct_runs"]==32 and before["flaky_condition"]["plan_execute"]["flaky_correct"]==9)
chk("blog states 9 before, 22 after, 35, 36, std 32 to 34", all(has(x) for x in ["9 before the fix, 22 after","35 after the fix","from 32 to 34"]))
v1=[json.loads(l) for l in open(os.path.join(ROOT,"outputs/results_v1_lenient.jsonl"))]
chk("lenient v1: react 36, flaky plan_execute 11", sum(r["correct"] for r in v1 if r["agent"]=="react" and not r["flaky"])==36 and sum(r["correct"] for r in v1 if r["agent"]=="plan_execute" and r["flaky"])==11)
# cost
for a,(c,t,w) in {"no_tools":(1.0,352.5,2.79),"single_call":(2.0,955.7,2.43),"react":(2.75,2118.7,3.55),"plan_execute":(2.0,995.8,4.68),"plan_execute_replan4":(2.0,1001.7,6.89),"react_reflect":(3.75,2564.7,4.23)}.items():
    rr=[r for r in rows if r["agent"]==a and not r["flaky"]]
    mc=round(sum(r["model_calls"] for r in rr)/len(rr),2); mt=round(sum(r["prompt_tokens"]+r["completion_tokens"] for r in rr)/len(rr),1); mw=round(sum(r["wall_seconds"] for r in rr)/len(rr),2)
    chk(f"cost {a} calls {c} tok {t} wall {w}", abs(mc-c)<0.01 and abs(mt-t)<0.06 and abs(mw-w)<0.01 and f"{t}" in blog and f"{w:.2f}" in blog)
chk("completion tokens 328.8 vs 142.6", A["plan_execute"]["mean_completion_tokens"]==328.8 and A["react"]["mean_completion_tokens"]==142.6 and has("328.8") and has("142.6"))
# turns
bt=rt["by_turn"]
chk("react turns 609.9/729.5/824.8/872.8, n 36/36/24/6", [bt[k]["mean_prompt_tokens"] for k in "1234"]==[609.9,729.5,824.8,872.8] and [bt[k]["n"] for k in "1234"]==[36,36,24,6] and all(has(x) for x in ["609.9","729.5","824.8","872.8"]))
chk("react turns rerun 35/36", rt["correct"]==35 and rt["runs"]==36 and has("35 of 36"))
# arithmetic
ap=S["arithmetic_probe"]; chk("arith 20/20 both, seed 144", ap["no_tools_correct"]==20 and ap["single_call_correct"]==20 and ap["total_pairs"]==20 and ap["seed"]==144)
ar=[json.loads(l) for l in open(os.path.join(HERE,"arith_results.jsonl"))]
chk("arith raw rows: 40, all correct, digits 6", len(ar)==40 and all(r["correct"] for r in ar) and all(len(str(r["a"]))==6 and len(str(r["b"]))==6 for r in ar))
# raw anecdotes
nt=lambda tid:[r for r in rows if r["agent"]=="no_tools" and r["task_id"]==tid and not r["flaky"]]
chk("437x829 no_tools 3/3 correct", sum(r["correct"] for r in nt("task_s3"))==3)
s1=nt("task_s1"); chk("widget_pro no_tools 0/3, no digits-price claimed", sum(r["correct"] for r in s1)==0 and all("120" not in r["final_answer"] for r in s1) and has("Insufficient data provided"))
chk("no_tools private lookups 0/9", sum(r["correct"] for t in("task_s1","task_s2","task_s4") for r in nt(t))==0)
# c4 claims
c4=lambda a,fl:[r for r in rows if r["agent"]==a and r["task_id"]=="task_c4" and r["flaky"]==fl and not r["correct"]]
allmiss=[(r["agent"],r["flaky"]) for r in rows if not r["correct"] and r["task_id"]=="task_c4" and r["agent"]=="react"]
chk("react std misses both task_c4", len(c4("react",False))==2 and sum(1 for r in rows if r["agent"]=="react" and not r["flaky"] and not r["correct"])==2)
chk("replan4 flaky exactly one miss and it is c4", len(c4("plan_execute_replan4",True))==1 and sum(1 for r in rows if r["agent"]=="plan_execute_replan4" and r["flaky"] and not r["correct"])==1)
chk("plan_execute flaky m1..m4 each 0/3", all(sum(r["correct"] for r in rows if r["agent"]=="plan_execute" and r["flaky"] and r["task_id"]==t)==0 for t in("task_m1","task_m2","task_m3","task_m4")))
chk("replan4 flaky m1..m4 each 3/3", all(sum(r["correct"] for r in rows if r["agent"]=="plan_execute_replan4" and r["flaky"] and r["task_id"]==t)==3 for t in("task_m1","task_m2","task_m3","task_m4")))
import sys as _s; _s.path.insert(0,HERE); import tasks
c4q=[t for t in tasks.TASKS if t["id"]=="task_c4"][0]; chk("c4 expected 270 and 'Orders above $500' $30 credit in tools.py", c4q["expected"]==270 and "$30 flat credit" in open(os.path.join(HERE,"tools.py")).read())
chk("solar_panel 350 and 7.5 kg in tools.py", "350" in open(os.path.join(HERE,"tools.py")).read() and "7.5" in open(os.path.join(HERE,"tools.py")).read())
# trace: parse the JSON blocks in the blog and compare them with trace entries 1 and 2
blocks=[json.loads(b) for b in re.findall(r"```json\n(.*?)\n```",blog,flags=re.S)]
req_blog=[b for b in blocks if "tools" in b][0]
t1,t2=tr[1],tr[2]
rq=t1["request_payload"]; lk=[t for t in rq["tools"] if t["function"]["name"]=="lookup"][0]
chk("blog request: model, temperature, messages equal trace[1]", req_blog["model"]==rq["model"] and req_blog["temperature"]==rq["temperature"] and req_blog["messages"]==rq["messages"])
chk("blog lookup tool definition equals trace[1] lookup exactly", req_blog["tools"][0]==lk)
msg1=t1["response_body"]["choices"][0]["message"]; tc=msg1["tool_calls"][0]
call_blog=[b for b in blocks if "tool_calls" in b][0]["tool_calls"][0]
chk("blog tool call id, name, arguments equal trace[1]", call_blog["id"]==tc["id"] and call_blog["function"]==tc["function"] and msg1["content"]=="")
tool_blog=[b for b in blocks if b.get("role")=="tool"][0]
tmsg=[m for m in t2["request_payload"]["messages"] if m["role"]=="tool"][0]
chk("blog tool result message equals trace[2] request", tool_blog["tool_call_id"]==tmsg["tool_call_id"]==tc["id"] and tool_blog["content"]==tmsg["content"])
fin=[b for b in blocks if b.get("role")=="assistant" and "tool_calls" not in b][0]
chk("blog final answer equals trace[2] response", fin["content"]==t2["response_body"]["choices"][0]["message"]["content"])
# totals
chk("324 runs, 216 std, 108 flaky", len(rows)==324==S["total_runs"] and S["standard_runs"]==216 and S["flaky_runs"]==108 and has("324 runs"))
print("FAILS:", fails); sys.exit(1 if fails else 0)
