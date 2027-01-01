import asyncio, os
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
from open_deep_research.deep_researcher import deep_researcher

async def main():
    q = "调研空调类政府采购：市场规模多大、主要分布在哪些地区、有哪些子品类？只用采购数据工具，数字带来源，查不到就说未查到。"
    cfg = {"configurable": {
        "research_model": "deepseek:deepseek-chat",
        "summarization_model": "deepseek:deepseek-chat",
        "compression_model": "deepseek:deepseek-chat",
        "final_report_model": "deepseek:deepseek-chat",
        "allow_clarification": False,
        "search_api": "none",
        "max_react_tool_calls": 3,
        "max_concurrent_research_units": 3,
        "max_researcher_iterations": 3,
        "mcp_config": {
            "url": r"stdio:D:\bidding-mcp\.venv\Scripts\python.exe|D:\1open_deep_research\bidding_mcp_server.py",
            "tools": ["search_projects", "stats_by_region", "stats_by_keyword_region", "get_project"],
            "auth_required": False,
        },
        "mcp_prompt": "你有招投标采购数据工具：search_projects按关键词查项目，stats_by_region按地区统计，get_project按编号查详情。涉及采购数量、金额、地区统计时必须先调这些工具，数字以工具返回为准，查不到就说未查到，不要编。",
        "apiKeys": {"DEEPSEEK_API_KEY": os.getenv("DEEPSEEK_API_KEY"), "TAVILY_API_KEY": os.getenv("TAVILY_API_KEY")},
    }}
    r = await deep_researcher.ainvoke({"messages": [{"role": "user", "content": q}]}, config=cfg)
    open("report1.md", "w", encoding="utf-8").write(r["messages"][-1].content)
    print("done, report1.md written")

asyncio.run(main())
