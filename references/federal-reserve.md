# 美联储与数字货币宏观核验

## 每次查询的官方入口

| 问题 | 来源 | 用法 |
| --- | --- | --- |
| 下次决议、最新政策与预期差 | [FOMC 日历、声明、实施说明、预测和纪要](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) | 查日期和发布时间，按 America/New_York 转用户时区。区分决议、新闻发布会和滞后发布的纪要。SEP 是参与者预测。若缺少有时间戳的会前市场定价，标为预期差不可核验。 |
| 政策区间与实际隔夜利率 | [目标区间上限](https://fred.stlouisfed.org/series/DFEDTARU) · [下限](https://fred.stlouisfed.org/series/DFEDTARL) · [EFFR](https://fred.stlouisfed.org/series/EFFR) | 用实施说明核实当次操作。区间上下限和实际有效联邦基金利率分别记录。 |
| 实际利率与美元 | [美国十年实际收益率 DFII10](https://fred.stlouisfed.org/series/DFII10) · [广义美元 DTWEXBGS](https://fred.stlouisfed.org/series/DTWEXBGS) | 保留观测日和更新日。日频资料用于背景，不用来归因分钟级反应。 |
| 资产负债表与准备金 | [H.4.1](https://www.federalreserve.gov/releases/h41/) · [WALCL](https://fred.stlouisfed.org/series/WALCL) · [WRESBAL](https://fred.stlouisfed.org/series/WRESBAL) · [TGA 周三余额](https://fred.stlouisfed.org/series/WTREGEN) · [ON RRP](https://fred.stlouisfed.org/series/RRPONTSYD) | 分列总资产、准备金、TGA 和 ON RRP。比较周变化时将观察日和单位对齐。若用资产减 TGA 与 ON RRP，只标为自定义代理指标，解释它与银行准备金及加密市场流动性的区别。 |

## 接到交易与风控流程

1. 读取最新可用观测和下一事件。保留原始链接、发布时刻、观测期、时区及滞后。回测只使用当时可获得的版本。缺失或节假日保留缺失标记。
2. 事件复盘先比较声明与会前定价，再检查同时间窗口的 BTC、资产自身、利率或美元反应及并发消息。若同频数据缺失，降级到匹配频率的比较。ETF 申赎、期货去杠杆或项目消息都可能提供替代解释。
3. 现货计划逐项给出事件前后条件。若入场窗口与决议或发布会重叠，默认先观察，等价差、可成交深度和价格结构恢复后按原规则重算盈亏比。宏观方向只可用于风险背景与情景，进场仍需独立行情与执行证据。
4. 输出四项：下一事件及本地时间、已核验政策和流动性背景、市场反应与替代解释、对原交易计划的影响。核心信息未核验时保留观察状态。

使用宿主的只读网页或官方公开数据。无法联网时使用有时间戳的用户材料，并标出待核验项。
