# CHANGELOG ｜ CCB（Hollowbox 个人特化版）整合与修改记录

本文件记录 CCB 相对上游（Z-Vanadium/ChineseCiv6Balance）的整合与修改内容。
本仓库为 **Hollowbox 个人特化版**，在不破坏 CCB 数值收敛风格的前提下，有选择地引入 BBG（Better Balanced Game）中具有玩法价值的文明与机制，并补充对应中文本地化。

---

## 2026-08-18｜P0 + P1：全局数值调整 & 引入「奥地利」「泰诺·阿娜卡奥娜」

### 📦 整合来源

| 内容 | 来源 |
|---|---|
| 奥地利 / 泰诺 内容本体（美术、Assets、XLP） | BBG_EX 2.1 → `CCB_EX`（`Europe/Austria`、`Meso/Taino`、`Meso/TainoAnacaona`） |
| 平衡层 SQL（数值/机制） | BBG 7.5 `sql/BBG_Expanded/` |
| 中文本地化文本 | BBG `lang/chinese.xml` |

### 🟢 P0｜全局数值调整

- `sql/Base/base.sql` 新增一行：
  ```sql
  UPDATE GlobalParameters SET Value=10 WHERE Name='EXPERIENCE_MAXIMUM_ONE_COMBAT';
  ```
  即"单次战斗获得的最大经验"设为 10（对齐 BBG 的升级节奏收敛，位于 `COMBAT_BASE_DAMAGE=30` 之后）。

### 🔵 P1｜引入「奥地利」与「泰诺·阿娜卡奥娜」

**1. 平衡层 SQL（本仓库新增）**

- `sql/BBG_Expanded/Austria_Front.sql` — 奥地利前置注册文件，**必须早于** `Austria.sql` 加载。
- `sql/BBG_Expanded/Austria.sql` — 奥地利平衡（文明特性"政治联姻"、领袖"特蕾西亚改革"、边防军、咖啡馆、大外交官体系）。
- `sql/BBG_Expanded/TainoAnacaona.sql` — 泰诺·阿娜卡奥娜平衡（文明"瓜蒂亚奥"、领袖"金色之花"幸福→金币/着力点→政策槽、巴泰球场、马卡纳武士、阿雷托、科努科）。

**2. `CCB.modinfo` 注册**

- 在 `BBG_Expanded_WIP` 与 `BBG_Expanded_Release` 两个块（LoadOrder 100000）中注册以上 3 个 SQL 文件；
- 加载顺序：`Austria_Front.sql` → `Austria.sql`；`TainoAnacaona.sql` 紧随其后。

**3. 内容本体（`CCB_EX` 仓库）**

- 从 BBG_EX 复制 `Europe/Austria/`、`Meso/Taino/`、`Meso/TainoAnacaona/` 到 CCB_EX；
- `modinfoCombiner.py` 的 `get_mod_folders()` 新增上述 3 个文件夹，并重新生成 `CCBExpanded.modinfo`（XML 校验通过）。

**4. 中文本地化（本仓库 `lang/chinese.xml`）**

- 从 BBG 中文包并入 **奥地利 + 泰诺共 373 条** 中文文本：
  - 城市名 79、公民名 60、政体称号 20（卡西克/女卡西克等）、百科 61、大外交官伟人名 13、泰诺山/河名 7；
  - 特色单位/区域/建筑/改良/项目/特性/议程/外交对话全量覆盖。
- 泰诺城市名/山名/河名为不含 `CVS_TAINO` 前缀的通用 tag（如 `LOC_CITY_NAME_YAGUANA`），脚本已用白名单正则专门捕获。
- 验证：XML 解析校验通过、0 条误抓、文件尾部完整闭合（8642 → 10137 行）。

**5. 泰诺「幸福→金币」第三档核实结论（非 bug）**

- 第三档 `BBG_TAINO_GOLD_EUPHORIC` 绑定 `HAPPINESS_UNHAPPY` +15% 金币**并非 bug**；
- Civ6 无独立"极度兴奋"类型，CCB/BBG 的 `sql/Base/base.sql` 均把 `HAPPINESS_UNHAPPY` 重定义为最高幸福档（`MinimumAmenityScore=8, MaximumAmenityScore=NULL`）；
- BBG 中苏格兰、凯瑟琳、民主、伊本·赫勒敦的"极度兴奋"全部以该档作载体，泰诺用法与之一致，保持不动。
- 泰诺三档：快乐 +5% / 欣喜若狂 +10% / 极度兴奋（宜居≥8）+15% 金币。

### 🛠️ 新增工具脚本（`dev_script/`）

- `merge_bbg_lang.py` — 从 BBG 中文包提取奥地利/泰诺条目，去重后插入 CCB `lang/chinese.xml` 的 `</LocalizedText>` 前，含 XML 校验。
- `check_merged_tags.py` — 核查合并结果，按前缀分组统计并检测误抓条目（本次 0 误抓）。

### 📁 本次变更文件清单

| 文件 | 变更 |
|---|---|
| `sql/Base/base.sql` | 修改：新增 `EXPERIENCE_MAXIMUM_ONE_COMBAT=10` |
| `sql/BBG_Expanded/Austria_Front.sql` | 新增 |
| `sql/BBG_Expanded/Austria.sql` | 新增 |
| `sql/BBG_Expanded/TainoAnacaona.sql` | 新增 |
| `CCB.modinfo` | 修改：BBG_Expanded_WIP / BBG_Expanded_Release 注册 3 个 SQL |
| `lang/chinese.xml` | 修改：并入 373 条奥地利/泰诺中文 |
| `dev_script/merge_bbg_lang.py` | 新增 |
| `dev_script/check_merged_tags.py` | 新增 |
| `CHANGELOG.md` | 新增（本文件） |

> 说明：`CCB_EX`（内容本体）与 `CCBExpanded.modinfo` 属于独立仓库 `CCB_EX/`，不在本仓库提交范围内；`lang/chinese.xml.bak` 为本地备份，不入库。
