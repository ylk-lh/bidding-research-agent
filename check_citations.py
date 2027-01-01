import re, sys
text = open(sys.argv[1] if len(sys.argv)>1 else "report1.md", encoding="utf-8").read()
body, _, sources = text.partition("### Sources")
src_ids = set(re.findall(r"^\[(\d+)\]", sources, re.M))
cited = set(re.findall(r"\[(\d+)\]", body))
print(f"来源条目 {len(src_ids)}，正文引用 {len(cited)}，引用了不存在的来源: {sorted(cited-src_ids) or '无'}，未被引用的来源: {sorted(src_ids-cited) or '无'}")
def nums(s):
    out=set()
    for n in re.findall(r"\d[\d,]*\.?\d*", s):
        v=n.replace(",","")
        if "." in v and float(v)<100: continue
        if v in ("2023","2024","2025","2026"): continue
        if len(v)>=3: out.add(v)
    return out
body_nums, src_nums = nums(body), nums(sources)
missing = sorted(body_nums - src_nums)
print(f"正文大数字 {len(body_nums)} 个，来源里找不到的: {missing or '无'}")
print("核查结论:", "通过" if not (cited-src_ids) and not missing else "有问题，见上")
