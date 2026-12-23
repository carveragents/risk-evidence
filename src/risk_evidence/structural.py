"""Conservative, language-aware structural candidates; no execution or dependencies."""
import ast
import re
import sys
from .security import contains_secret
from .contracts import canonical,digest,EvidenceError
from .inventory import safe_path

PARSER_VERSION = f"1.1-py{sys.version_info.major}.{sys.version_info.minor}"
DOC_EXTENSIONS={".md",".rst",".txt",".adoc"}
# Heuristics deliberately nominate candidates rather than assert their semantics.
PATTERNS = {
    "entrypoint": r"\b(?:route|router|endpoint|webhook|handler|consume|subscribe|app\.(?:get|post|put|delete)|cron|schedule)\b",
    "agent_registration": r"\b(?:Agent|StateGraph|create_react_agent|AssistantAgent|register_agent|registerAgent)\b",
    "tool_registration": r"\b(?:function_tool|register_tool|bind_tools|tool_calls|Tool|McpServer|registerTool|bindTools)\b",
    "model_call": r"\b(?:invoke|ainvoke|run_streamed|chat\.completions|responses\.create|generateContent|ChatOpenAI|ChatAnthropic|ChatClient|invokeAsync|generateText)\b",
    "action_sink": r"\b(?:send_email|send_message|send_calendar_invite|sendEmail|sendMessage|sendCalendarInvite|execute|insert|delete|update|modify|write|publish|payment|transfer|request|fetch|save|remove)\b",
}
REGEX = {kind:re.compile(p,re.I) for kind,p in PATTERNS.items()}
SYMBOL=re.compile(r"\b(?:def|function|class|fn|func|interface|struct|impl|record|enum|const|let|var)\s+([A-Za-z_$][\w$]*)")
HEADING=re.compile(r"^\s{0,3}#{1,6}\s+(.{1,120})")

def node_name(node):
    if isinstance(node,ast.Name): return node.id
    if isinstance(node,ast.Attribute):
        prefix=node_name(node.value)
        return prefix+"."+node.attr if prefix else node.attr
    if isinstance(node,ast.Call): return node_name(node.func)
    return ""

def candidate(kind,name,start,end=None):
    return {"kind":kind,"name":name[:160],"line_start":start,"line_end":end or start}

def classify(name):
    return [kind for kind,p in REGEX.items() if p.search(name)]

def python_index(text):
    tree=ast.parse(text)
    rows=[]
    for node in ast.walk(tree):
        if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
            name=node.name
            rows.append(candidate("symbol",name,node.lineno,getattr(node,"end_lineno",node.lineno)))
            for kind in classify(name):
                rows.append(candidate(kind,name,node.lineno,node.lineno))
            for decorator in node.decorator_list:
                d=node_name(decorator)
                for kind in classify(d):
                    rows.append(candidate(kind,d+" -> "+name,decorator.lineno,decorator.lineno))
        elif isinstance(node,ast.Call):
            name=node_name(node.func)
            for kind in classify(name):
                rows.append(candidate(kind,name,node.lineno,getattr(node,"end_lineno",node.lineno)))
        elif isinstance(node,(ast.Import,ast.ImportFrom)):
            for alias in node.names:
                rows.append(candidate("import",alias.name,node.lineno))
        elif isinstance(node,ast.If):
            # Entry point guard is an observable launch surface; expression is not executed.
            if "__name__" in ast.dump(node.test) and "__main__" in ast.dump(node.test):
                rows.append(candidate("entrypoint","__main__",node.lineno))
    return rows

def lexical_index(text,doc=False):
    rows=[]
    for n,line in enumerate(text.splitlines(),1):
        if doc:
            match=HEADING.match(line)
            if match: rows.append(candidate("heading",match.group(1),n))
        else:
            for match in SYMBOL.finditer(line):
                rows.append(candidate("symbol",match.group(1),n))
        for kind,regex in REGEX.items():
            # Store only matched token, not source lines or secret values.
            for match in regex.finditer(line):
                rows.append(candidate(kind,match.group(0),n))
    return rows

def extract(data,language,extension):
    if b"\0" in data:
        return {"method":"binary","status":"not_analyzed","surfaces":[],"limitations":["Binary content not parsed"]}
    try: text=data.decode("utf-8")
    except UnicodeDecodeError:
        return {"method":"binary","status":"not_analyzed","surfaces":[],"limitations":["Non-UTF-8 content not parsed"]}
    if contains_secret(text):
        return {"method":"excluded_sensitive","status":"not_analyzed","surfaces":[],"limitations":["Likely secret pattern; structural extraction suppressed"]}
    if not text.strip():
        return {"method":"empty","status":"complete","surfaces":[],"limitations":[]}
    if language=="Python":
        try:
            return {"method":"python_ast","status":"complete","surfaces":python_index(text),"limitations":[]}
        except (SyntaxError,ValueError,RecursionError):
            return {"method":"lexical","status":"fallback","surfaces":lexical_index(text),"limitations":["Python AST parse failed; lexical candidates only"]}
    doc=extension in DOC_EXTENSIONS
    return {"method":"documentation" if doc else "lexical","status":"fallback",
            "surfaces":lexical_index(text,doc),"limitations":["Heuristic candidates; semantic and reachability analysis required"]}

def build_structural(census,config,registry,full=False):
    from pathlib import Path
    roots={loc["id"]:loc["path"] for loc in config["repositories"]+config["additional_evidence"]}
    result=[]; reused=parsed=0; errors=[]
    for item in census["files"]:
        loc=item["source_id"]; path=item["path"]; sha=item["content_hash"]
        ext=Path(path).suffix.lower(); lang=item["language"] or ext or "unknown"
        try:
            payload=None if full else registry.cache_get(PARSER_VERSION,lang,sha)
            if payload is None:
                raw=safe_path(roots[loc],path).read_bytes()
                if digest(raw)!=sha: raise EvidenceError("Source changed after census")
                payload=extract(raw,item["language"],ext)
                registry.cache_put(PARSER_VERSION,lang,sha,payload); parsed+=1; cache_hit=False
            else: reused+=1; cache_hit=True
            surfaces=[]
            seen=set()
            for row in payload["surfaces"]:
                key=canonical(row)
                if key in seen: continue
                seen.add(key)
                sid="surface-"+digest(canonical([loc,path,sha,row]))[:32]
                surfaces.append({"id":sid,**row})
            result.append({"source_id":loc,"path":path,"content_hash":sha,"cache_hit":cache_hit,
                           "method":payload["method"],"status":payload["status"],
                           "surfaces":surfaces,"limitations":payload["limitations"]})
        except (EvidenceError,OSError,UnicodeError) as exc:
            errors.append({"source_id":loc,"path":path,"reason":"unavailable_or_changed"})
            result.append({"source_id":loc,"path":path,"content_hash":sha,"cache_hit":False,
                           "method":"none","status":"failed","surfaces":[],"limitations":["Source unavailable or changed"]})
    return {"schema_version":"1.0","parser_version":PARSER_VERSION,"files":result,
            "stats":{"parsed":parsed,"reused":reused,"failed":len(errors)},"errors":errors}
