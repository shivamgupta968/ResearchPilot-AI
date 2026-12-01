def to_markdown(result):
    r=result["report"]
    lines=[f"# {r['title']}","",f"**Status:** {result['status']}","",f"**Research goal:** {result['goal']}","",r["summary"],"","## Findings"]
    for i,item in enumerate(r["findings"],1):
        lines += [f"### {i}. {item['title']}",item["summary"],f"Source: {item.get('source_url') or 'Not available'}",""]
    lines += ["## Execution trace"]
    for e in result["trace"]:
        lines.append(f"- **{e['tool']} — {e['status']}**: {e['message']}")
    lines += ["","## Limitations"]+[f"- {x}" for x in r["limitations"]]
    return "\\n".join(lines)
