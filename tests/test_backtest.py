"""
回测引擎的单元测试，重点覆盖前视偏差与样本切分。
可用 pytest 运行，也可直接运行（`python tests/test_backtest.py`）。
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from backtest import (  # noqa: E402
    ma_crossover_signal,
    strategy_returns,
    transaction_cost,
    buy_and_hold_nav,
    split_sample,
)

TOL = 1e-9


def test_signal_is_binary():
    prices = pd.Series([100 * 1.001 ** i for i in range(200)])
    signal = ma_crossover_signal(prices, fast=5, slow=20)
    assert set(signal.unique()).issubset({0, 1})


def test_strategy_returns_avoid_lookahead():
    # 今日持仓必须等于昨日信号：position = signal.shift(1)
    prices = pd.Series([100.0, 101.0, 103.0, 102.0, 105.0])
    signal = pd.Series([0, 1, 1, 0, 1])
    strat = strategy_returns(prices, signal)
    expected = signal.shift(1) * prices.pct_change()
    assert strat.equals(expected)
    assert pd.isna(strat.iloc[0])  # 首日无昨日信号


def test_transaction_cost_only_on_trades():
    # 持仓 = signal.shift(1)，其变化处即交易日：本例含一次买入 + 一次卖出
    signal = pd.Series([0, 1, 1, 0, 0, 0])
    cost = transaction_cost(signal, cost_rate=0.001)
    assert abs(cost.sum() - 0.002) < TOL         # 两次交易 × 0.1%
    assert (cost[cost > 0].round(6) == 0.001).all()
    assert (cost == 0).sum() == 4                # 其余 4 日不交易、零成本


def test_buy_and_hold_starts_at_one():
    prices = pd.Series([50.0, 55.0, 60.0])
    nav = buy_and_hold_nav(prices)
    assert abs(nav.iloc[0] - 1.0) < TOL
    assert abs(nav.iloc[-1] - 1.2) < TOL          # 60/50


def test_split_sample_no_overlap():
    idx = pd.to_datetime(["2019-12-30", "2019-12-31", "2020-01-02", "2020-01-03"])
    prices = pd.Series([1.0, 2.0, 3.0, 4.0], index=idx)
    in_s, out_s = split_sample(prices, "2020-01-01")
    assert len(in_s) == 2 and len(out_s) == 2
    assert in_s.index.max() < pd.Timestamp("2020-01-01")
    assert out_s.index.min() >= pd.Timestamp("2020-01-01")


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"通过: {name}")
    print("全部回测测试通过")
