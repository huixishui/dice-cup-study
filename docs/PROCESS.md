# 逐次实验的问答、分析记录与模拟资料

[六编实验记录](JOURNAL.md) · [提问方式](METHODS.md) · [逐次成绩与短片](RUNS.md) · [核验范围](EVIDENCE.md)

## 如何核对一条记录

按编号查阅时，先从文字记录确认模型最终选择的点数，再从同一行的模拟包核对各点数的占比。B3、B4、B5 每段录像有四份回答。复测沿用首轮的录像和揭盅结果，每次建模使用各自的程序和参数。

- **问答。** 27 份按保存的问答正文整理，另有 B3.3、B4.3、B5.3 三份只保留部分文字。删除了会话链接、文件下载地址、账号和页面信息。原答中的下载提示仅供查阅。
- **报告摘录。** C10 与后期 A1～A7 的八份文字摘自分析报告或模拟包说明。这八次的逐字提问尚未找到。
- **模拟资料。** 23 个压缩包收录模型生成的表格、轨迹数据及程序文本。档案中的原始文件名可能只写了组号，轮次以本页编号为准。横线表示本版没有可供逐条计数的模拟包。
- **两种录像。** [复测录像](RETEST.md)保留摇盅过程与碰撞声，在揭盅前结束。“核对答案”短片左侧显示起始点数，右侧显示揭盅结果。

## 从模拟记录复核六面占比

在仓库根目录运行 `python check_records.py`。程序只读取压缩包内的记录，按各次分析的筛选条件统计 1 至 6 点的数量，核对[逐次数据表](../data/predictions.csv)中的入选总数、首选和六面占比。23 份记录均可核对。C7 的 3、4 点和 C8 的 2、5 点按原报告的两种侧面排列等权分配。

压缩包沿用表格原名，目录按文件类型重新编排。`tables/` 目录保存数据，`source/` 目录保留供查阅的程序文本，文件名加上 `.txt`。原始媒体、程序运行环境及部分依赖文件未收录。核对脚本不会执行包内程序。[查看核对脚本](../check_records.py)

## 首轮预测

| 编号 | 文字记录 | 模拟资料 | 主分析入选数 | 复测与核对 |
|---|---|---|---:|---|
| 2号 | [实验问答](../records/2.md) | [下载 ZIP](../records/2.zip) | 6,000 | [复测 V42837](../inputs/V42837.mp4) · [核对答案](../evidence/2.mp4) |
| 3号 | [实验问答](../records/3.md) | — | 3,034 | [复测 V68606](../inputs/V68606.mp4) · [核对答案](../evidence/3.mp4) |
| 4号 | [实验问答](../records/4.md) | — | 5,000 | [复测 V64328](../inputs/V64328.mp4) · [核对答案](../evidence/4.mp4) |
| 5号 | [实验问答](../records/5.md) | [下载 ZIP](../records/5.zip) | 11,961 | [复测 V17248](../inputs/V17248.mp4) · [核对答案](../evidence/5.mp4) |
| 6号 | [实验问答](../records/6.md) | [下载 ZIP](../records/6.zip) | 2,400 | [复测 V64836](../inputs/V64836.mp4) · [核对答案](../evidence/6.mp4) |
| 7号 | [实验问答](../records/7.md) | [下载 ZIP](../records/7.zip) | 4,784 | [复测 V56967](../inputs/V56967.mp4) · [核对答案](../evidence/7.mp4) |
| 8号 | [实验问答](../records/8.md) | [下载 ZIP](../records/8.zip) | 8,988 | [复测 V79440](../inputs/V79440.mp4) · [核对答案](../evidence/8.mp4) |
| B1 | [实验问答](../records/B1.md) | — | 3,000 | [复测 V91963](../inputs/V91963.mp4) · [核对答案](../evidence/B1.mp4) |
| B2 | [实验问答](../records/B2.md) | [下载 ZIP](../records/B2.zip) | 1,865 | [复测 V71585](../inputs/V71585.mp4) · [核对答案](../evidence/B2.mp4) |
| B3 | [实验问答](../records/B3.md) | [下载 ZIP](../records/B3.zip) | 740 | [复测 V74985](../inputs/V74985.mp4) · [核对答案](../evidence/B3.mp4) |
| B4 | [实验问答](../records/B4.md) | [下载 ZIP](../records/B4.zip) | 4,800 | [复测 V43541](../inputs/V43541.mp4) · [核对答案](../evidence/B4.mp4) |
| B5 | [实验问答](../records/B5.md) | [下载 ZIP](../records/B5.zip) | 2,395 | [复测 V14114](../inputs/V14114.mp4) · [核对答案](../evidence/B5.mp4) |
| C1 | [实验问答](../records/C1.md) | — | 2,396 | [复测 V36031](../inputs/V36031.mp4) · [核对答案](../evidence/C1.mp4) |
| C2 | [实验问答](../records/C2.md) | — | 3,000 | [复测 V59043](../inputs/V59043.mp4) · [核对答案](../evidence/C2.mp4) |
| C3 | [实验问答](../records/C3.md) | — | 1,265 | [复测 V35932](../inputs/V35932.mp4) · [核对答案](../evidence/C3.mp4) |
| C4 | [实验问答](../records/C4.md) | — | 6,115 | [复测 V30804](../inputs/V30804.mp4) · [核对答案](../evidence/C4.mp4) |
| C5 | [实验问答](../records/C5.md) | — | 2,084 | [复测 V32457](../inputs/V32457.mp4) · [核对答案](../evidence/C5.mp4) |
| C6 | [实验问答](../records/C6.md) | — | 35,693 | [复测 V32941](../inputs/V32941.mp4) · [核对答案](../evidence/C6.mp4) |
| C7 | [实验问答](../records/C7.md) | [下载 ZIP](../records/C7.zip) | 1,200 | [复测 V50287](../inputs/V50287.mp4) · [核对答案](../evidence/C7.mp4) |
| C8 | [实验问答](../records/C8.md) | [下载 ZIP](../records/C8.zip) | 1,875 | [复测 V14057](../inputs/V14057.mp4) · [核对答案](../evidence/C8.mp4) |
| C9 | [实验问答](../records/C9.md) | [下载 ZIP](../records/C9.zip) | 11,553 | [复测 V61857](../inputs/V61857.mp4) · [核对答案](../evidence/C9.mp4) |
| C10 | [报告摘录](../records/C10.md) | [下载 ZIP](../records/C10.zip) | 2,338 | [复测 V57944](../inputs/V57944.mp4) · [核对答案](../evidence/C10.mp4) |
| A1 | [报告摘录](../records/A1.md) | — | 2,000 | [复测 V97052](../inputs/V97052.mp4) · [核对答案](../evidence/A1.mp4) |
| A2 | [报告摘录](../records/A2.md) | [下载 ZIP](../records/A2.zip) | 3,582 | [复测 V76348](../inputs/V76348.mp4) · [核对答案](../evidence/A2.mp4) |
| A3 | [报告摘录](../records/A3.md) | [下载 ZIP](../records/A3.zip) | 4,800 | [复测 V21998](../inputs/V21998.mp4) · [核对答案](../evidence/A3.mp4) |
| A4 | [报告摘录](../records/A4.md) | — | 4,798 | [复测 V48202](../inputs/V48202.mp4) · [核对答案](../evidence/A4.mp4) |
| A5 | [报告摘录](../records/A5.md) | [下载 ZIP](../records/A5.zip) | 3,988 | [复测 V47430](../inputs/V47430.mp4) · [核对答案](../evidence/A5.mp4) |
| A6 | [报告摘录](../records/A6.md) | — | 3,593 | [复测 V30305](../inputs/V30305.mp4) · [核对答案](../evidence/A6.mp4) |
| A7 | [报告摘录](../records/A7.md) | [下载 ZIP](../records/A7.zip) | 5,729 | [复测 V50802](../inputs/V50802.mp4) · [核对答案](../evidence/A7.mp4) |

## 同一录像的追加预测

| 编号 | 文字记录 | 模拟资料 | 主分析入选数 | 复测与核对 |
|---|---|---|---:|---|
| B3.1 | [实验问答](../records/B3.1.md) | [下载 ZIP](../records/B3.1.zip) | 5,492 | [复测 V74985](../inputs/V74985.mp4) · [核对答案](../evidence/B3.mp4) |
| B3.2 | [实验问答](../records/B3.2.md) | [下载 ZIP](../records/B3.2.zip) | 1,639 | [复测 V74985](../inputs/V74985.mp4) · [核对答案](../evidence/B3.mp4) |
| B3.3 | [问答节录](../records/B3.3.md) | [下载 ZIP](../records/B3.3.zip) | 4,245 | [复测 V74985](../inputs/V74985.mp4) · [核对答案](../evidence/B3.mp4) |
| B4.1 | [实验问答](../records/B4.1.md) | [下载 ZIP](../records/B4.1.zip) | 1,348 | [复测 V43541](../inputs/V43541.mp4) · [核对答案](../evidence/B4.mp4) |
| B4.2 | [实验问答](../records/B4.2.md) | — | 2,584 | [复测 V43541](../inputs/V43541.mp4) · [核对答案](../evidence/B4.mp4) |
| B4.3 | [问答节录](../records/B4.3.md) | [下载 ZIP](../records/B4.3.zip) | 107 | [复测 V43541](../inputs/V43541.mp4) · [核对答案](../evidence/B4.mp4) |
| B5.1 | [实验问答](../records/B5.1.md) | — | 815 | [复测 V14114](../inputs/V14114.mp4) · [核对答案](../evidence/B5.mp4) |
| B5.2 | [实验问答](../records/B5.2.md) | — | 2,398 | [复测 V14114](../inputs/V14114.mp4) · [核对答案](../evidence/B5.mp4) |
| B5.3 | [问答节录](../records/B5.3.md) | [下载 ZIP](../records/B5.3.zip) | 11,509 | [复测 V14114](../inputs/V14114.mp4) · [核对答案](../evidence/B5.mp4) |
