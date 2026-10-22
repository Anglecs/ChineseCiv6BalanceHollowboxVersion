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

---

## 2026-08-19｜P2：社区重做 / 相邻卡降强度 / 寡头重做 + 政体效果重分配

### 🟢 P2-4｜社区(Neighborhood)重做
- `sql/Base/Districts.sql`：社区每城 1 个、+2 食物基础产出、为全区域提供 +1 六项相邻加成（镜像 BBG）
- 中文本地化：社区描述「+2 食物 / 标准相邻」+ 6 条「相邻社区」加成文本

### 🟡 P2-1｜相邻卡降强度 + 替代卡
- `sql/Base/Policies.sql`：自然哲学 / 工匠 / 城市宪章 / 海军基础设施，+100% 邻接 → **+50% + 固定基础产出**
- 新增 **实证研究**（+100% 学院邻接）/ **能工巧匠**（+100% 工业区邻接），土木工程解锁，过时链衔接
- 经济联盟前置市政 → 土木工程；并入 4 条中文

### 🔵 P2-2｜寡头(OLIGARCHY)重做
- `sql/Base/Government.sql`：删原版寡头修饰；legacy **+40% 经验**；战斗单位**每级晋升 +1 战力**（15 兵种类）
- `sql/Base/LoadLast.sql`（**新建**）：近战 / 抗骑兵 / 海军近战 / 武将 / 武僧 基础战力 **+4**，政治哲学前 **-4** 修正
- `sql/_utils.sql`：移植「假能力」基础设施（`BBG_UNIT_<晋升>_REQUIREMENTS` 动态生成，是「每级 +1 战力」的前置依赖）
- `CCB.modinfo`：独立 `BBG_LoadLast` 块注册（LoadOrder 200000000，Criteria XP1_AND_XP2）+ 加入 `<Files>` 打包
- 中文本地化：能力文本 + 固有加成/传承简述
- 修正 BBG 原文本两处过时/不准确：`+20%经验`→`+40%`（代码实为 40）；「近战和海军单位」→「战斗单位」（实际覆盖 15 兵种类）
- ⚠ 设计取舍：BBG 寡头原「非军事单位 +1 移动」**本次未带入寡头**，改作下方政体效果重分配

### 🔧 政体效果重分配
- **古典共和(Classical Republic)**：非军事单位（平民+支援）境内 +1 移动——仅 `GovernmentModifiers`，**不进传承**
- **海军传统(Naval Tradition)市政**：海军单位 +1 移动（解锁奖励，能力「抢风航行」，绑 `CivicModifiers`）
- 中文：古典共和固有加成文本、海军传统描述（使者 + 移动）、抢风航行能力文本

### 📁 本次变更文件清单

| 文件 | 变更 |
|---|---|
| `sql/Base/Districts.sql` | 社区重做 |
| `sql/Base/Policies.sql` | 相邻卡重做 + 海军传统奖励 |
| `sql/Base/Government.sql` | 寡头重做 + 古典共和移动 |
| `sql/Base/LoadLast.sql` | 新增（寡头 +4 战力） |
| `sql/_utils.sql` | 假能力基础设施 |
| `CCB.modinfo` | 注册 LoadLast.sql |
| `lang/chinese.xml` | 全部中文本地化 |
| `CHANGELOG.md` | 本文件 |

---

## 2026-08-20｜P2-8：引入「波兰·斯坦尼斯瓦夫」（第二领袖）

### 📦 整合来源

| 内容 | 来源 |
|---|---|
| 内容本体 | BBG_EX `Europe/PolandStanislaw/` → CCB_EX |
| 平衡层 SQL | BBG `sql/BBG_Expanded/PolandStanislaw.sql` → CCB |
| 中文 | BBG `lang/chinese.xml`（56 条，JFD 前缀） |

### 平衡层（本仓库）

- `sql/BBG_Expanded/PolandStanislaw.sql`（新增）：乌兰骑兵 BaseMoves=5 / Cost=330、侧翼加成 100%→50%、领袖特质重做为「军营/马厩相邻战略资源产出 +1 粮/文/科/产」
- 补齐缺失依赖 `BBG_PLOT_IS_ADJACENT_ENCAMPMENT`（源自 BBG `Base/Kongo.sql`，CCB 原本没有）
- `CCB.modinfo`：在 `BBG_Expanded_WIP` / `BBG_Expanded_Release` 两块 + `<Files>` 段注册

### 内容本体（CCB_EX 仓库，见其 CHANGELOG）

- `Europe/PolandStanislaw/`（新增）；`modinfoCombiner.py` 注册并重新生成 `CCBExpanded.modinfo`

### 中文本地化

- 并入 56 条（`LOC_LEADER_JFD_STANISLAW` / `LOC_UNIT_JFD_UHLAN` / `LOC_TRAIT_LEADER_JFD_NATIONAL_EDUCATION` / 外交 pedia 等），与 BBG 集合精确一致（0 缺失 / 0 多余）
- `dev_script/merge_bbg_lang.py`：增加 JFD 前缀白名单

### 📁 变更文件清单

| 文件 | 变更 |
|---|---|
| `sql/BBG_Expanded/PolandStanislaw.sql` | 新增 |
| `CCB.modinfo` | 注册 |
| `lang/chinese.xml` | 并入 56 条波兰中文 |
| `dev_script/merge_bbg_lang.py` | JFD 白名单 |
| `CHANGELOG.md` | 本文件 |
