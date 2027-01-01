import asyncio, os, re
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
from open_deep_research.deep_researcher import deep_researcher

QUESTIONS = [
 "空调类采购有多少条、合计多少钱？只用采购数据工具，数字带来源，查不到说未查到。",
 "中央空调采购有多少条、合计多少钱？只用采购数据工具，数字带来源，查不到说未查到。",
 "安徽省采购记录有多少条、合计多少钱？只用采购数据工具，数字带来源，查不到说未查到。",
 "上海地区采购有多少条、合计多少钱？只用采购数据工具，数字带来源，查不到说未查到。",
 "电脑类采购有多少条、合计多少钱？只用采购数据工具，数字带来源，查不到说未查到。",
 "电梯类采购有多少条、合计多少钱？只用采购数据工具，数字带来源，查不到说未查到。",
 "家具类采购有多少条、合计多少钱？只用采购数据工具，数字带来源，查不到说未查到。",
 "安徽省空调类采购有多少条、合计多少钱？只用采购数据工具，数字带来源，查不到说未查到。",
 "江苏省空调类采购有多少条、合计多少钱？只用采购数据工具，数字带来源，查不到说未查到。",
 "多联机采购有多少条、合计多少钱？只用采购数据工具，数字带来源，查不到说未查到。",
]
CFG = {"configurable": {
 "research_model": "deepseek:deepseek-chat", "summarization_model": "deepseek:deepseek-chat",
 "compression_model": "deepseek:deepseek-chat", "final_report_model": "deepseek:deepseek-chat",
 "allow_clarification": False, "search_api": "none",
 "max_react_tool_calls": 3, "max_concurrent_research_units": 3, "max_researcher_iterations": 3,
 "mcp_config": {"url": r"stdio:D:\bidding-mcp\.venv\Scripts\python.exe|D:\1open_deep_research\bidding_mcp_server.py",
  "tools": ["search_projects","stats_by_region","stats_by_keyword_region","get_project"], "auth_required": False},
 "mcp_prompt": "涉及采购数量、金额、地区统计必须调采购数据工具，数字照抄工具返回，查不到说未查到，不要编。",
 "apiKeys": {"DEEPSEEK_API_KEY": os.getenv("DEEPSEEK_API_KEY"), "TAVILY_API_KEY": os.getenv("TAVILY_API_KEY")},
}}

async def main():
    os.makedirs("eval_reports", exist_ok=True)
    for i, q in enumerate(QUESTIONS, 1):
        if os.path.exists(f"eval_reports/q{i}.md"):
            print(f"q{i} skip (done)", flush=True); continue
        print(f"q{i} start", flush=True)
        try:
            r = await asyncio.wait_for(deep_researcher.ainvoke({"messages":[{"role":"user","content":q}]}, config=CFG), timeout=240)
        except Exception as e:
            print(f"q{i} FAILED {type(e).__name__}: {e}", flush=True); continue
        text = r["messages"][-1].content
        open(f"eval_reports/q{i}.md","w",encoding="utf-8").write(text)
        src = len(re.findall(r"^\[\d+\]", text, re.M))
        print(f"q{i} done, sources={src}, 未查到={'未查到' in text}", flush=True)
    print("ALL DONE")

asyncio.run(main())
