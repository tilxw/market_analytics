# Market Analytics — A Moving-Average Crossover Backtest on SPY
# 市场分析 —— SPY 上的均线交叉策略回测

> 用一个刻意做得严谨的回测，诚实地回答一个问题：**简单的均线择时策略，能不能跑赢"无脑买入并持有"标普 500？**
>
> A small, deliberately rigorous backtesting study that asks one honest question:
> **Can a simple moving-average timing strategy beat just buying and holding the S&P 500?**

**中文**：基于 2015–2024 年 SPY 数据，简短的答案是：**不能——至少在总收益上不能。** 但完整的答案更有意思，而且把*分析*做对，比结果本身更重要。本项目坚持**方法论上的诚实高于漂亮的数字**：防止未来函数、计入真实交易成本、与买入持有基准对比，并在样本外时段做验证。

**English**: Based on 2015–2024 SPY data, the short answer is: **no — not on total return.** But the full answer is more interesting, and getting the *analysis* right matters more than the result. This project prioritizes **methodological honesty over impressive-looking numbers**: it guards against look-ahead bias, charges realistic transaction costs, compares against a buy-and-hold benchmark, and validates on an out-of-sample period.

![Strategy vs Buy & Hold](assets/SPY_strategy_vs_benchmark.png)

## Background / 背景

**中文**：均线（MA）交叉是最古老的趋势跟踪思想之一：当短期均线在长期均线之上（动量为正）时持有资产，否则空仓。它简单、透明，是"诚实地对比躺平基准"的天然首选策略。本项目的目标**不是**找到一台印钞机，而是搭建一条正确的评估流水线，并如实报告它的发现——包括对策略不利的部分。

**English**: Moving-average (MA) crossover is one of the oldest trend-following ideas: hold the asset when a short-term average is above a long-term average (momentum is positive), move to cash otherwise. It is simple, transparent, and a natural first strategy to test honestly against the "do nothing" baseline of buying and holding the index. The goal is **not** to discover a money printer — it is to build a correct evaluation pipeline and to report what it finds, including the parts that are unflattering to the strategy.

## Method / 方法

**中文 —— 策略：20/60 日均线交叉（持有 / 空仓）**
- 当 20 日均线在 60 日均线之上时信号 = `1`（持有），否则 = `0`（空仓）。
- **防未来函数**：今天的持仓由*昨天*的信号决定（`position = signal.shift(1)`）。信号要到收盘才知道，因此最早只能第二天执行。省掉这一步会把 10 年终值从 **2.25 虚高到 2.66**——纯粹是偷看未来带来的虚假收益。
- **交易成本**：每次仓位变化（买或卖）收取 0.1%（10 个基点），只在交易日计入。全周期共交易 41 次，约 72% 的时间在场内。

**中文 —— 评估**
- **基准**：买入并持有 SPY，任何主动策略都必须打赢的"躺平"底线。
- **样本内 / 样本外**：以 2020-01-01 为界切分，检验策略在"设计时没见过的数据"上是否表现稳定（防过拟合）。
- **指标**（全部从零实现）：日/累计收益率、年化收益（CAGR）、年化波动率（√252 法则）、最大回撤、夏普比率。

**English — Strategy: 20/60-day SMA crossover (long / flat)**
- Signal = `1` (hold) when the 20-day SMA is above the 60-day, else `0` (cash).
- **Look-ahead protection:** today's position is decided by *yesterday's* signal (`position = signal.shift(1)`). The signal is only known at the close, so it can only be acted on the next day. Skipping this step inflates the 10-year final value from **2.25 → 2.66** — a purely fictional gain from peeking at the future.
- **Transaction costs:** 0.1% (10 bps) charged on every position change, applied only on trade days. Over the full period the strategy trades 41 times and is in the market ~72% of the time.

**English — Evaluation**
- **Benchmark:** buy-and-hold SPY, the "do nothing" baseline every active strategy must beat.
- **In-sample / out-of-sample split** at 2020-01-01, to check whether behavior is stable on data the design never saw (a guard against overfitting).
- **Metrics** (all implemented from scratch): daily & cumulative returns, annualized return (CAGR), annualized volatility (√252 rule), maximum drawdown, and Sharpe ratio.

## Data / 数据

**中文**
- **来源**：[`yfinance`](https://github.com/ranaroussi/yfinance)（Yahoo Finance）。
- **标的**：`SPY`（SPDR 标普500 ETF），干净、流动性极高的美股市场代理。
- **区间**：2015-01-02 至 2024-12-30（2,515 个交易日）。
- **价格**：已做拆股/分红复权（`auto_adjust=True`），使收益率不被公司行为扭曲。数据以 CSV 本地缓存，保证可复现。

**English**
- **Source:** [`yfinance`](https://github.com/ranaroussi/yfinance) — Yahoo Finance.
- **Instrument:** `SPY` (SPDR S&P 500 ETF), a clean, highly liquid proxy for the U.S. market.
- **Period:** 2015-01-02 to 2024-12-30 (2,515 trading days).
- **Prices:** split/dividend-adjusted (`auto_adjust=True`) so returns are not distorted by corporate actions. Data is cached locally as CSV for reproducibility.

## Results / 结果

**中文**：全周期 2015–2024（已计入交易成本、已去除未来函数）：

**English**: Full period, 2015–2024 (transaction costs included, look-ahead removed):

| Metric / 指标 | MA Crossover / 均线策略 | Buy & Hold / 买入持有 |
|---|---:|---:|
| Final value of $1 / 1元终值 | 2.16 | **3.41** |
| Annualized return (CAGR) / 年化收益 | 8.0% | **13.1%** |
| Annualized volatility / 年化波动 | **11.6%** | 17.6% |
| Max drawdown / 最大回撤 | **-27.1%** | -33.7% |
| Sharpe ratio (rf = 0) / 夏普比率 | **0.69** | 0.74 |

| Period / 时段 | MA Crossover (Sharpe / MaxDD) | Buy & Hold (Sharpe / MaxDD) |
|---|---:|---:|
| In-sample 2015–2019 / 样本内 | 0.90 / -10.1% | 0.86 / -19.4% |
| Out-of-sample 2020–2024 / 样本外 | 0.72 / -27.1% | 0.68 / -33.7% |

**中文 —— 诚实的解读：**
- 策略在**总收益上输**（年化 8.0% vs 13.1%）。择时意味着在部分反弹期间空仓，放弃了上涨。
- 但它在**风险调整后收益（夏普）和回撤上赢**，而且在**样本内和样本外都赢**。这种一致性说明结果是策略的真实性质，而非过拟合。
- 然而这一风险优势**并不普遍**。回撤图显示它**几乎完全来自躲过了 2020 年 2–3 月的新冠崩盘**（策略约 -12% vs 大盘 -34%）。而在 2022–2023 的震荡熊市里，策略回撤反而**比买入持有更深**：无趋势的市场反复把滞后的均线信号"打脸"成追高杀低。
- 一句话：**这是一个防御工具，它的优势高度依赖单次崩盘，并不能稳定降低风险，也不能提高收益。**

**English — What this says, honestly:**
- The strategy **loses on total return** (8.0% vs 13.1% annualized). Timing the market meant sitting in cash through part of the recovery and giving up upside.
- It **wins on risk-adjusted return (Sharpe) and drawdown**, and does so in **both** the in-sample and out-of-sample periods. That consistency is evidence of a genuine property, not curve-fitting.
- But the risk advantage is **not broad-based**. The drawdown chart shows it is **almost entirely earned by dodging the Feb–Mar 2020 COVID crash** (strategy ≈ -12% vs market -34%). In the choppy 2022–2023 bear market the strategy actually drew down **more deeply** than buy-and-hold: a directionless market repeatedly whipsawed the lagging MA signal into buying high and selling low.
- In one sentence: **this is a defensive tool whose edge depends heavily on one crash, not a strategy that reliably reduces risk — and it does not increase returns.**

## Limitations / 局限

**中文**
- **单一标的、单一周期**：SPY 2015–2024 的结果未必能推广到其他资产、市场状态或时间段。
- **参数固定，非完整调参流程**：20/60 窗口全程固定；样本外只证明了*固定参数的稳定性*，并非严格的"样本内寻优 → 样本外验证"。真正的参数搜索需报告完整的敏感性，而非单一"侥幸"组合。
- **成本/成交模型简化**：固定 0.1%/次忽略了随波动与流动性变化的滑点；成交假设在收盘价。
- **仅做多/空仓**：不含做空、杠杆或仓位管理。
- **无风险利率取 0**：夏普为低利率年代的常见简化；取正利率会同时压低两者。

**English**
- **A single instrument, a single period.** Results on SPY 2015–2024 need not generalize.
- **Fixed parameters, not a full tuning workflow.** The 20/60 windows were fixed throughout; the split demonstrates *stability of fixed parameters*, not a proper "optimize in-sample → validate out-of-sample" procedure.
- **Simplified cost/execution model.** A flat 0.1% per trade ignores volatility/liquidity-dependent slippage; fills assumed at the close.
- **Long/flat only.** No shorting, leverage, or position sizing.
- **Risk-free rate set to 0** for the headline Sharpe (a common low-rate-era simplification); a positive rate lowers both figures.

## Reproduce / 复现

```bash
# 1. 创建环境 (Python 3.12) / Create the environment
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. 逐步运行（首次运行会自动下载并缓存数据）/ Run each stage (data cached on first run)
python src/data_loader.py     # 拉取+缓存 SPY OHLCV / fetch + cache, print summary
python src/metrics.py         # 打印 SPY 绩效指标 / print SPY performance metrics
python src/backtest.py        # 回测：全周期与样本内外报告 / backtest reports
python src/plot_results.py    # 价格/净值/回撤 三面板图 / 3-panel comparison figure

# 3. 运行单元测试 / Run unit tests
python tests/test_metrics.py
python tests/test_backtest.py
# 或 / or:  pytest
```

## Project structure / 项目结构

```
market_analytics/
├── src/
│   ├── data_loader.py   # 下载+缓存复权 OHLCV / download + cache adjusted OHLCV
│   ├── metrics.py       # 收益、CAGR、波动、回撤、夏普 / returns, CAGR, vol, drawdown, Sharpe
│   ├── backtest.py      # 信号、防未来收益、成本、基准、切分 / signal, look-ahead-safe returns, costs, benchmark, split
│   ├── plot_price.py    # 价格曲线 / price curve
│   └── plot_results.py  # 策略 vs 基准对比图 / strategy vs benchmark figure
├── tests/               # 指标与回测的单元测试 / unit tests
├── assets/              # README 用图 / figures used in this README
├── requirements.txt
└── README.md
```

## Tech stack / 技术栈

Python 3.12 · pandas · numpy · matplotlib · yfinance
