"""
冲刺 4 结果出图（管道代码）

生成一张三面板对比图：
  1) 价格
  2) 策略净值 vs 买入持有净值
  3) 两者的回撤对比
并用一条竖虚线标出样本内/样本外的分界。
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from data_loader import load_prices, ROOT
from backtest import run_backtest, buy_and_hold_nav
from metrics import drawdown_series, sharpe_ratio, max_drawdown, annualized_return

OUTPUT_DIR = ROOT / "output"

STRAT_COLOR = "darkorange"
BENCH_COLOR = "steelblue"


def plot_results(ticker: str = "SPY", split_date: str = "2020-01-01") -> None:
    prices = load_prices(ticker)["Close"]
    strat_nav = run_backtest(prices)["nav"]
    bench_nav = buy_and_hold_nav(prices)

    strat_dd = drawdown_series(strat_nav)
    bench_dd = drawdown_series(bench_nav)

    OUTPUT_DIR.mkdir(exist_ok=True)
    fig, axes = plt.subplots(3, 1, figsize=(12, 12), sharex=True)
    split = pd.Timestamp(split_date)

    # --- Panel 1: price ---
    axes[0].plot(prices.index, prices, color=BENCH_COLOR, lw=1.0)
    axes[0].set_ylabel("Price (USD)")
    axes[0].set_title(f"{ticker} Price (Adjusted)", fontweight="bold")

    # --- Panel 2: NAV comparison (both start at 1) ---
    axes[1].plot(strat_nav.index, strat_nav,
                 label=f"MA Crossover  (Sharpe {sharpe_ratio(strat_nav):.2f}, "
                       f"CAGR {annualized_return(strat_nav):.1%})",
                 color=STRAT_COLOR, lw=1.3)
    axes[1].plot(bench_nav.index, bench_nav,
                 label=f"Buy & Hold  (Sharpe {sharpe_ratio(bench_nav):.2f}, "
                       f"CAGR {annualized_return(bench_nav):.1%})",
                 color=BENCH_COLOR, lw=1.3)
    axes[1].set_ylabel("Net Asset Value (start = 1)")
    axes[1].set_title("Strategy vs Buy & Hold — Equity Curve", fontweight="bold")
    axes[1].legend(loc="upper left")

    # --- Panel 3: drawdown comparison ---
    axes[2].fill_between(strat_dd.index, strat_dd, 0, color=STRAT_COLOR, alpha=0.45,
                         label=f"MA Crossover  (MaxDD {max_drawdown(strat_nav):.1%})")
    axes[2].fill_between(bench_dd.index, bench_dd, 0, color=BENCH_COLOR, alpha=0.35,
                         label=f"Buy & Hold  (MaxDD {max_drawdown(bench_nav):.1%})")
    axes[2].set_ylabel("Drawdown")
    axes[2].set_title("Drawdown Comparison", fontweight="bold")
    axes[2].legend(loc="lower left")
    axes[2].yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f"{y:.0%}"))

    # --- split line + labels on all panels ---
    for ax in axes:
        ax.axvline(split, color="gray", ls="--", lw=1, alpha=0.8)
        ax.grid(True, alpha=0.3)
    axes[0].text(prices.index[0], axes[0].get_ylim()[1] * 0.95, "  In-Sample",
                 va="top", color="gray", fontsize=9)
    axes[0].text(split, axes[0].get_ylim()[1] * 0.95, "  Out-of-Sample",
                 va="top", color="gray", fontsize=9)

    axes[2].set_xlabel("Date")
    fig.tight_layout()
    out = OUTPUT_DIR / f"{ticker}_strategy_vs_benchmark.png"
    fig.savefig(out, dpi=120)
    print(f"图已保存: {out}")


if __name__ == "__main__":
    plot_results()
