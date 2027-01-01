# 招投标行业调研多 Agent

基于 LangChain 官方开源项目 [Open Deep Research](https://github.com/langchain-ai/open_deep_research)（MIT 协议）改造，面向招投标/政府采购行业调研。原版主管拆题、研究员并行查网页；本版数据源换成自有采购数据，输出带工具来源的调研报告，查不到明确标注"未查到"。

## 改造点（与原版的差异）

1. **数据源**：网页搜索（Tavily）→ 自建采购数据 MCP 服务（FastMCP，8789 条真实采购记录），4 个只读工具：`search_projects` 按关键词查项目（返回条数与金额合计）、`stats_by_region` 按地区统计、`stats_by_keyword_region` 关键词×地区交叉统计、`get_project` 按编号查详情。原版 MCP 只支持 HTTP，新增 stdio 本地子进程接入。
2. **模型接入**：原版取钥匙逻辑只认 OpenAI/Anthropic/Google，补 DeepSeek 分支。
3. **提示词**：主管按市场规模、地区分布、采购品类、中标格局、数据边界拆维度；研究员数字照抄工具返回、查不到停、不逐个试同义词。
4. **成本硬限制**：提示词预算压不住工具调用（实测一轮 24 次），改配置硬限制：研究员最多 3 轮工具调用、并发研究员 3 个、主管最多 3 轮，调用降至 9–11 次。
5. **引用核查**：`check_citations.py` 核正文引用编号与来源条目对应、正文大数字能在来源中找到。

## 验证（已知答案题）

- 空调类：219 条，中标金额合计 6,488,861 元；安徽 218 条 + 江苏 1 条与总数吻合。
- 上海地区：2 条，合计 621,703 元；关闭网页搜索后数字不变，证明换源成功。
- 引用核查通过：来源 11 条正文全引用，正文大数字全在来源中。

## 边界

数据以安徽为主（8720/8789 条），地区分布结论受限；无品类分类字段，子品类靠关键词口径；金额为记录级合计，可能含重复行。报告中不可得项均标"未查到"，不做估算。

## 运行

```powershell
cd D:\1open_deep_research
$env:PYTHONUTF8="1"
uv run --no-sync python run_odr.py
uv run --no-sync python check_citations.py report1.md
```
