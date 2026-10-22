# -*- coding: utf-8 -*-
"""
merge_bbg_lang.py
从 BBG 中文包 (BBG/lang/chinese.xml) 提取「奥地利」与「泰诺」的全部中文本地化条目，
并入 CCB 的中文包 (CCB/ChineseCiv6Balance/lang/chinese.xml)。

用法:
    python dev_script/merge_bbg_lang.py
"""
import re
import sys
from xml.etree import ElementTree as ET

BBG = r"d:\personal\civ6\BBG\lang\chinese.xml"
CCB = r"d:\personal\civ6\CCB\ChineseCiv6Balance\lang\chinese.xml"

# tag 关键词（子串匹配，命中即视为奥地利/泰诺条目）
KEYS = [
    # 奥地利
    "MER_AUSTRIA", "MER_MARIA_THERESA", "MER_THERESIAN", "MER_CROWNLANDS",
    "MER_GRENZER", "MER_COFFEE", "GREAT_DIPLOMAT", "AUSTRIAN_DIPLOMAT",
    "AGENDA_MER_THERESA", "DIPLOMAT_PASSIVE", "THEMINGBONUS_COFFEEHOUSE",
    "GREAT_PERSON_INDIVIDUAL_AUSTRIA",
    # 泰诺
    "CVS_TAINO", "CVS_ANACAONA", "CVS_ROMANIA", "TAINO", "ANACAONA",
    # 波兰·斯坦尼斯瓦夫（JFD 第二领袖）
    "JFD_STANISLAW", "JFD_UHLAN", "JFD_NATIONAL_EDUCATION", "JFD_POLAND",
]

# 泰诺专属的山 / 河 / 城市名（tag 不含 CVS_TAINO 前缀）
NAMED_RE = re.compile(
    r"LOC_NAMED_MOUNTAIN_(GUANIGUANICO|BAORUCO)|"
    r"LOC_NAMED_RIVER_(ARTIBONITE|THOA|YAQUE|YUNA|OZAMA)|"
    r"LOC_CITY_NAME_(YAGUANA|GUARICO|MAGUA|MAGUANA|HIGUEY|YAUCO|GUAYNIA|TOA|"
    r"ARASIBO|AYMAMON|CAYNIABON|TURABO|SEBUCO|GUAYANEY|GUAYAMA|OTOAO|MACAO|"
    r"GUAJATACA|BAYAMON|GUAYNABO|YAGUECAS|DAGUAO|JAYMANIO|COABEY|CAYEY|"
    r"JATIBONICU|BIEKE|ABEYNO|HOROMICO|MAYGUEZ|BARACOA|CAMAGUEY|YABUCOA|"
    r"HAYUYA|CAMUY|BAYAMO|AMONA|GONAIBO|GUANTANAMO|ABAWANA|GUANABO|YAQUIMEL)"
)

ENTRY_RE = re.compile(
    r"<(Replace|Row) Tag=\"([^\"]+)\" Language=\"zh_Hans_CN\">.*?</\1>",
    re.DOTALL,
)


def wanted(tag):
    if NAMED_RE.search(tag):
        return True
    return any(k in tag for k in KEYS)


def parse_entries(path):
    """返回 [(顺序号, tag, 原始块), ...]"""
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    found = []
    order = 0
    for m in ENTRY_RE.finditer(text):
        order += 1
        tag = m.group(2)
        if wanted(tag):
            found.append((order, tag, m.group(0)))
    return found


def existing_tags(path):
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    return set(m.group(2) for m in ENTRY_RE.finditer(text))


def newline_of(path):
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    return "\r\n" if "\r\n" in text else "\n"


def main():
    bbg_entries = parse_entries(BBG)
    print(f"BBG 中命中条目数: {len(bbg_entries)}")

    existing = existing_tags(CCB)
    print(f"CCB 现有本地化条目数: {len(existing)}")

    # 去重：跳过 CCB 已存在的 tag
    new_entries = []
    skipped = []
    for order, tag, block in bbg_entries:
        if tag in existing:
            skipped.append(tag)
        else:
            new_entries.append((order, tag, block))

    print(f"新增条目: {len(new_entries)}, 已存在跳过: {len(skipped)}")
    if skipped:
        print("  [跳过] " + ", ".join(skipped))

    if not new_entries:
        print("没有需要新增的条目，结束。")
        return

    # 按 BBG 出现顺序排序
    new_entries.sort(key=lambda x: x[0])

    nl = newline_of(CCB)
    block_lines = []
    block_lines.append("")
    block_lines.append("\t\t<!-- ===== BBG 中文合并 ===== -->")
    block_lines.append("")
    for order, tag, block in new_entries:
        # 去掉块首尾空白，保留内部结构；统一缩进为两个 Tab（与 CCB 一致）
        lines = block.strip().splitlines()
        block_lines.append("\t\t" + nl.join(lines).replace(nl, nl + "\t\t"))
        block_lines.append("")

    insert_block = nl.join(block_lines)

    with open(CCB, "r", encoding="utf-8") as f:
        ccb_text = f.read()

    marker = "</LocalizedText>"
    if ccb_text.count(marker) != 1:
        print("!! CCB chinese.xml 中 </LocalizedText> 出现次数异常，中止。")
        sys.exit(1)

    ccb_new = ccb_text.replace(marker, insert_block + nl + "\t" + marker, 1)

    with open(CCB, "w", encoding="utf-8", newline="") as f:
        f.write(ccb_new)

    # 校验 XML
    try:
        ET.parse(CCB)
        print("OK: CCB chinese.xml XML 校验通过")
    except ET.ParseError as e:
        print(f"!! XML 校验失败: {e}")
        sys.exit(1)

    print(f"完成：共插入 {len(new_entries)} 条奥地利/泰诺中文本地化条目")


if __name__ == "__main__":
    main()
