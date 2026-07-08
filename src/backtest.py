"""
均线交叉策略与回测引擎。

流程：均线交叉信号 → 规避前视偏差的持仓 → 计入交易成本 → 策略净值。
"""

import pandas as pd

from metrics import (
    daily_returns,
    annualized_return,
    annualized_volatility,
    max_drawdown,
    sharpe_ratio,
)


def ma_crossover_signal(prices: pd.Series, fast: int = 20, slow: int = 60) -> pd.Series:
    """均线交叉信号：短期均线在长期均线之上为 1（持有），否则为 0（空仓）。"""
    fast_ma = prices.rolling(fast).mean()
    slow_ma = prices.rolling(slow).mean()
    return (fast_ma > slow_ma).astype(int)


def strategy_returns(prices: pd.Series, signal: pd.Series) -> pd.Series:
    """
    策略日收益，规避前视偏差。

    今日持仓由昨日信号决定（signal.shift(1)）：信号在收盘后才可知，
    最早只能于次日执行。策略日收益 = 持仓 × 市场日收益。
    """
    position = signal.shift(1)
    return position * daily_returns(prices)


def transaction_cost(signal: pd.Series, cost_rate: float = 0.001) -> pd.Series:
    """交易成本：仅在持仓变化（买/卖）当日，按换手额收取 cost_rate（默认 10 bps）。"""
    position = signal.shift(1)
    turnover = position.diff().abs().fillna(0)
    return turnover * cost_rate


def run_backtest(
    prices: pd.Series,
    fast: int = 20,
    slow: int = 60,
    cost_rate: float = 0.001,
) -> pd.DataFrame:
    """
    运行回测，返回含 signal / position / net_ret / nav 四列的表。
    nav 为计入成本后的策略净值曲线（起点为 1）。
    """
    signal = ma_crossover_signal(prices, fast, slow)
    net_ret = (
        strategy_returns(prices, signal) - transaction_cost(signal, cost_rate)
    ).fillna(0)
    nav = (1 + net_ret).cumprod()
    return pd.DataFrame(
        {
            "signal": signal,
            "position": signal.shift(1),
            "net_ret": net_ret,
            "nav": nav,
        }
    )


def buy_and_hold_nav(prices: pd.Series) -> pd.Series:
    """买入持有基准净值：价格除以首日价格（起点为 1）。"""
    return prices / prices.iloc[0]


def split_sample(prices: pd.Series, split_date: str):
    """以 split_date 为界切分为 (样本内, 样本外)，边界日归入样本外。"""
    in_sample = prices[prices.index < split_date]
    out_sample = prices[prices.index >= split_date]
    return in_sample, out_sample


def _report(name: str, nav: pd.Series) -> None:
    print(
        f"[{name}] 终值 {nav.iloc[-1]:.3f} | 年化 {annualized_return(nav):.2%} | "
        f"波动 {annualized_volatility(nav):.2%} | 回撤 {max_drawdown(nav):.2%} | "
        f"夏普 {sharpe_ratio(nav):.3f}"
    )


if __name__ == "__main__":
    from data_loader import load_prices

    spy = load_prices()["Close"]

    print("===== 全期 2015-2024 =====")
    _report("策略  ", run_backtest(spy)["nav"])
    _report("买入持有", buy_and_hold_nav(spy))

    in_spy, out_spy = split_sample(spy, "2020-01-01")

    print("\n===== 样本内 2015-2019 =====")
    _report("策略  ", run_backtest(in_spy)["nav"])
    _report("买入持有", buy_and_hold_nav(in_spy))

    print("\n===== 样本外 2020-2024 =====")
    _report("策略  ", run_backtest(out_spy)["nav"])
    _report("买入持有", buy_and_hold_nav(out_spy))
