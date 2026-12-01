import re
from .planner import create_plan
from .tools import web_search,calculator

STOP={"research","summarize","summary","latest","developments","trends","compare","comparison","find","about","with","from","that","this","into","what","which","important","top","please","include","reliable","sources","links","identify","explain","matter"}

def _queries(goal):
    words=re.findall(r"[A-Za-z0-9][A-Za-z0-9-]{2,}",goal)
    topic=" ".join(w for w in words if w.lower() not in STOP) or goal
    return [f"{topic} latest news analysis",f"{topic} official documentation research"]

class ResearchAgent:
    def __init__(self,max_results=5,induce_failure=False):
        self.max_results=max_results
        self.induce_failure=induce_failure

    def run(self,goal):
        plan=create_plan(goal)
        trace=[]; all_sources=[]; metrics={"tool_calls":0,"recoveries":0}
        queries=_queries(goal)
        completed=False
        for index,query in enumerate(queries):
            metrics["tool_calls"]+=1
            try:
                if self.induce_failure and index==0:
                    self.induce_failure=False
                    raise TimeoutError("Controlled demo fault: simulated first-call timeout.")
                found=web_search(query,self.max_results)
                all_sources.extend(found)
                trace.append({"tool":"Live Web Search","status":"success","message":f"Retrieved {len(found)} results for the research query.","details":{"query":query,"sample_results":found[:3]}})
                completed=True
                break
            except Exception as exc:
                trace.append({"tool":"Live Web Search","status":"failed","message":str(exc),"details":{"query":query}})
                metrics["recoveries"]+=1
                metrics["tool_calls"]+=1
                retry=re.sub(r"\\b(latest|news|analysis|official|documentation|research)\\b","",query,flags=re.I).strip() or "agentic AI research"
                try:
                    found=web_search(retry,self.max_results)
                    all_sources.extend(found)
                    trace.append({"tool":"Live Web Search retry","status":"recovered","message":"Retry succeeded with a simplified query.","details":{"query":retry,"sample_results":found[:3]}})
                    completed=True
                    break
                except Exception as retry_error:
                    trace.append({"tool":"Live Web Search retry","status":"failed","message":str(retry_error),"details":{"query":retry}})
        # Distinct second tool: calculator computes a transparent evidence-coverage metric.
        metrics["tool_calls"]+=1
        expression=f"{len(all_sources)} * 100 / {self.max_results}"
        try:
            coverage=round(calculator(expression),2)
            trace.append({"tool":"Calculator","status":"success","message":"Computed returned-result count relative to requested result capacity.","details":{"expression":expression,"result_percent":coverage}})
        except Exception as exc:
            coverage=0
            trace.append({"tool":"Calculator","status":"failed","message":str(exc),"details":{}})
        unique={s["url"]:s for s in all_sources}
        sources=list(unique.values())
        findings=[{"title":s["title"],"summary":s["snippet"] or "No snippet was provided by the search provider.","source_url":s["url"]} for s in sources[:6]]
        if not findings:
            findings=[{"title":"No verified search results","summary":"The live search provider did not return usable results. The agent did not fabricate findings; retry when the provider is available.","source_url":None}]
        status="completed" if completed and sources else "partial"
        report={
          "title":"ResearchPilot AI — Research Brief",
          "goal":goal,
          "summary":f"Execution status: {status}. The agent gathered {len(sources)} unique live search results. Result-capacity coverage: {coverage}%. Search snippets are discovery evidence; open the linked sources to verify context and claims.",
          "findings":findings,
          "limitations":["Search snippets are not full-article verification and may omit context.","The public DuckDuckGo HTML interface can throttle requests or change without notice.","The calculator metric measures returned results against requested capacity, not factual accuracy or research quality.","The planner is deterministic and transparent; it is not an LLM and does not claim hidden reasoning."],
        }
        return {"goal":goal,"status":status,"plan":plan,"trace":trace,"sources":sources,"metrics":metrics,"report":report}
