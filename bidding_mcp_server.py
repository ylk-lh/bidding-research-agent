import openpyxl
from mcp.server.fastmcp import FastMCP

DATA = r"E:\1bid-qa-chatbot\data\processed\招标采购标的物信息提取训练数据.xlsx"
wb = openpyxl.load_workbook(DATA, read_only=True)
ws = wb["Sheet2"]
rows = list(ws.iter_rows(values_only=True))
HEAD = rows[0]
RECORDS = [dict(zip(HEAD, r)) for r in rows[1:] if r[0]]

mcp = FastMCP("bidding-data")

def fmt(r):
    return f"{r['项目编号']} | {r['项目名称']} | {r['省份']}{r['市区']} | 预算{r['预算']} | 中标{r['中标人']} {r['中标金额']}"

@mcp.tool()
def search_projects(keyword: str, limit: int = 10) -> str:
    """按关键词查采购项目，返回项目编号、名称、地区、预算、中标信息"""
    limit = max(1, min(limit, 20))
    hits = [r for r in RECORDS if keyword in str(r["项目名称"]) or keyword in str(r["标题"])]
    if not hits:
        return f"未查到含'{keyword}'的项目"
    total = sum(r["中标金额"] for r in hits if isinstance(r["中标金额"], (int, float)))
    return f"共{len(hits)}条，中标金额合计{total:,.0f}元，显示前{min(limit,len(hits))}条：\n" + "\n".join(fmt(r) for r in hits[:limit])

@mcp.tool()
def stats_by_keyword_region(keyword: str, region: str = "") -> str:
    """按关键词（可加地区）统计记录数和中标金额合计，地区留空为全部"""
    hits = [r for r in RECORDS if keyword in str(r["项目名称"]) or keyword in str(r["标题"])]
    if region:
        hits = [r for r in hits if region in str(r["省份"]) or region in str(r["市区"])]
    if not hits:
        return f"未查到含'{keyword}'{region}的项目"
    total = sum(r["中标金额"] for r in hits if isinstance(r["中标金额"], (int, float)))
    return f"含'{keyword}'{region or '全部地区'}共{len(hits)}条记录，中标金额合计{total:,.0f}元"

@mcp.tool()
def stats_by_region(region: str) -> str:
    """按省份或市区统计项目数和中标金额总和"""
    hits = [r for r in RECORDS if region in str(r["省份"]) or region in str(r["市区"])]
    if not hits:
        return f"未查到{region}的项目"
    total = sum(r["中标金额"] for r in hits if isinstance(r["中标金额"], (int, float)))
    return f"{region}共{len(hits)}条记录，中标金额合计{total:,.0f}元"

@mcp.tool()
def get_project(project_id: str) -> str:
    """按项目编号查单个项目全部字段"""
    for r in RECORDS:
        if str(r["项目编号"]) == project_id:
            return "\n".join(f"{k}：{v}" for k, v in r.items())
    return f"未查到项目编号{project_id}"

if __name__ == "__main__":
    mcp.run()
