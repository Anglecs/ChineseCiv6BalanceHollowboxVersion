# -*- coding: utf-8 -*-
"""临时核查：列出 CCB chinese.xml 中新增块（奥地利/泰诺）的所有 tag，按前缀分组统计。"""
import re
from collections import Counter, defaultdict

CCB = r"d:\personal\civ6\CCB\ChineseCiv6Balance\lang\chinese.xml"
ENTRY_RE = re.compile(
    r"<(Replace|Row) Tag=\"([^\"]+)\" Language=\"zh_Hans_CN\">.*?</\1>",
    re.DOTALL,
)

with open(CCB, "r", encoding="utf-8") as f:
    text = f.read()

marker = "<!-- ===== 奥地利 (BBG 中文) ===== -->"
idx = text.index(marker)
tail = text[idx:]

tags = [m.group(2) for m in ENTRY_RE.finditer(tail)]
print(f"新增块内条目数: {len(tags)}")

# 按 tag 前缀分组统计
groups = Counter()
detail = defaultdict(list)
for t in tags:
    # 取有意义的段（去掉 LOC_ 前缀后，取前 2-3 段）
    parts = t.split("_")
    # 前两段作为分组键
    key = "_".join(parts[:3])
    groups[key] += 1
    detail[key].append(t)

print("\n=== 按前缀分组 (前3段) ===")
for k in sorted(groups):
    print(f"{groups[k]:4d}  {k}")

# 检查是否混入其他文明 tag
PATTERN = re.compile(
    r"MER_|AUSTRIA|THERESIAN|CROWNLANDS|GRENZER|COFFEE|DIPLOMAT|TAINO|ANACAONA|"
    r"GUANIGUANICO|BAORUCO|ARTIBONITE|THOA|YAQUE|YUNA|OZAMA|YAGUANA|GUARICO|MAGUA|"
    r"MAGUANA|HIGUEY|YAUCO|GUAYNIA|ARASIBO|AYMAMON|CAYNIABON|TURABO|SEBUCO|"
    r"GUAYANEY|GUAYAMA|OTOAO|GUAJATACA|BAYAMON|GUAYNABO|YAGUECAS|DAGUAO|JAYMANIO|"
    r"COABEY|CAYEY|JATIBONICU|BIEKE|ABEYNO|HOROMICO|MAYGUEZ|BARACOA|CAMAGUEY|"
    r"YABUCOA|HAYUYA|CAMUY|BAYAMO|AMONA|GONAIBO|GUANTANAMO|ABAWANA|GUANABO|YAQUIMEL|"
    r"ROMANIA|MACAO|TOA"
)
suspicious = [t for t in tags if not PATTERN.search(t)]
print(f"\n=== 疑似误抓 (不匹配任何奥地利/泰诺关键词): {len(suspicious)} ===")
for t in suspicious:
    print("  " + t)
