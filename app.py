import asyncio, os, json
from http.server import BaseHTTPRequestHandler, HTTPServer
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
from open_deep_research.deep_researcher import deep_researcher

CFG = {"configurable": {
    "research_model": "deepseek:deepseek-chat",
    "summarization_model": "deepseek:deepseek-chat",
    "compression_model": "deepseek:deepseek-chat",
    "final_report_model": "deepseek:deepseek-chat",
    "allow_clarification": False, "search_api": "none",
    "max_react_tool_calls": 3, "max_concurrent_research_units": 3,
    "max_researcher_iterations": 3,
    "mcp_config": {"url": r"stdio:D:\bidding-mcp\.venv\Scripts\python.exe|D:\1open_deep_research\bidding_mcp_server.py",
                   "tools": ["search_projects", "stats_by_region", "stats_by_keyword_region", "get_project"],
                   "auth_required": False},
    "mcp_prompt": "涉及采购数量、金额、地区统计必须先调采购数据工具，数字以工具返回为准，查不到说未查到。",
    "apiKeys": {"DEEPSEEK_API_KEY": os.getenv("DEEPSEEK_API_KEY")},
}}

PAGE = """<!doctype html><meta charset=utf-8><title>招投标行业调研多Agent</title>
<style>body{font-family:sans-serif;max-width:860px;margin:40px auto;padding:0 16px}
textarea{width:100%;height:80px}button{padding:10px 28px;font-size:16px}
pre{white-space:pre-wrap;background:#f6f6f6;padding:16px;border-radius:8px}</style>
<h2>招投标行业调研多 Agent</h2>
<p>主管拆维度 → 研究员查采购数据（8789条）→ 带来源报告。查不到会说未查到。</p>
<textarea id=q>调研空调类政府采购：市场规模多大、主要分布在哪些地区？只用采购数据工具，数字带来源。</textarea><br>
<button onclick=run()>开始调研</button> <span id=s></span><pre id=r></pre>
<script>async function run(){s.textContent='调研中，约1-3分钟…';r.textContent='';
let d=await(await fetch('/run',{method:'POST',body:JSON.stringify({q:q.value})})).json();
s.textContent='完成';r.textContent=d.report||d.error}</script>"""

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.send_header("Content-Type", "text/html;charset=utf-8"); self.end_headers()
        self.wfile.write(PAGE.encode())
    def do_POST(self):
        q = json.loads(self.rfile.read(int(self.headers["Content-Length"])))["q"]
        try:
            r = asyncio.run(deep_researcher.ainvoke({"messages": [{"role": "user", "content": q}]}, config=CFG))
            out = {"report": r["messages"][-1].content}
        except Exception as e:
            out = {"error": f"{type(e).__name__}: {e}"}
        self.send_response(200); self.send_header("Content-Type", "application/json;charset=utf-8"); self.end_headers()
        self.wfile.write(json.dumps(out, ensure_ascii=False).encode())
    def log_message(self, *a): pass

if __name__ == "__main__":
    print("http://127.0.0.1:8765")
    HTTPServer(("127.0.0.1", 8765), H).serve_forever()
