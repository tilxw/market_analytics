"""
指标模块的单元测试。

用手工可验证的合成序列检验每个指标的正确性。
可用 pytest 运行（`pytest`），也可直接运行（`python tests/test_metrics.py`）。
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from metrics import (  # noqa: E402
    daily_returns,
    cumulative_returns,
    annualized_return,
    annualized_volatility,
    max_drawdown,
    drawdown_series,
    sharpe_ratio,
)

TOL = 1e-9


def test_daily_returns():
    r = daily_returns(pd.Series([100.0, 110.0, 99.0]))
    assert pd.isna(r.iloc[0])              # 首日无前值可比
    assert abs(r.iloc[1] - 0.10) < TOL     # 110/100 - 1
    assert abs(r.iloc[2] + 0.10) < TOL     # 99/110 - 1


def test_cumulative_returns_compounds():
    # +10% 后 -10% 并非回本，而是 -1%（复利）
    c = cumulative_returns(pd.Series([100.0, 110.0, 99.0]))
    assert abs(c.iloc[0]) < TOL
    assert abs(c.iloc[1] - 0.10) < TOL
    assert abs(c.iloc[2] + 0.01) < TOL


def test_annualized_return_doubling():
    # 正好 252 个交易日翻倍 => 年化 100%
    doubling = pd.Series([100 * 2 ** (i / 252) for i in range(253)])
    assert abs(annualized_return(doubling) - 1.0) < 1e-6


def test_annualized_volatility_constant_growth_is_zero():
    # 每日涨幅完全相同 => 无波动
    doubling = pd.Series([100 * 2 ** (i / 252) for i in range(253)])
    assert abs(annualized_volatility(doubling)) < 1e-9


def test_max_drawdown():
    # 100 -> 120 -> 90 -> 110，最深自高点 120 跌到 90，为 -25%
    dd = max_drawdown(pd.Series([100.0, 120.0, 90.0, 110.0]))
    assert abs(dd + 0.25) < TOL


def test_drawdown_series_matches_max():
    prices = pd.Series([100.0, 120.0, 90.0, 110.0])
    assert abs(drawdown_series(prices).min() - max_drawdown(prices)) < TOL


def test_sharpe_matches_definition():
    prices = pd.Series([100 * 1.001 ** i for i in range(300)])
    expected = annualized_return(prices) / annualized_volatility(prices)
    assert abs(sharpe_ratio(prices) - expected) < TOL


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"通过: {name}")
    print("全部指标测试通过")
