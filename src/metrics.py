"""
绩效与风险指标。

所有函数接收价格 Series（通常为收盘价，index 为日期），返回对应指标。
"""

import pandas as pd


def daily_returns(prices: pd.Series) -> pd.Series:
    """日收益率。首行为 NaN（无前一日可比）。"""
    return prices.pct_change()


def cumulative_returns(prices: pd.Series) -> pd.Series:
    """累计收益率：各日相对首日的复利涨跌幅，首日为 0。"""
    r = daily_returns(prices).fillna(0)
    return (1 + r).cumprod() - 1


def annualized_return(prices: pd.Series, periods_per_year: int = 252) -> float:
    """年化收益率（CAGR）。periods_per_year 为每年交易日数，日频默认 252。"""
    total_growth = prices.iloc[-1] / prices.iloc[0]
    years = (len(prices) - 1) / periods_per_year
    return total_growth ** (1 / years) - 1


def annualized_volatility(prices: pd.Series, periods_per_year: int = 252) -> float:
    """年化波动率：日收益率标准差按 √periods_per_year 放大。"""
    daily_vol = daily_returns(prices).std()
    return daily_vol * (periods_per_year ** 0.5)


def max_drawdown(prices: pd.Series) -> float:
    """最大回撤：相对历史最高水位的最深跌幅（负数）。"""
    peak = prices.cummax()
    return (prices / peak - 1).min()


def drawdown_series(prices: pd.Series) -> pd.Series:
    """每日回撤序列：各日相对历史最高水位的跌幅（<= 0）。"""
    peak = prices.cummax()
    return prices / peak - 1


def sharpe_ratio(
    prices: pd.Series,
    risk_free_rate: float = 0.0,
    periods_per_year: int = 252,
) -> float:
    """夏普比率：(年化收益率 - 无风险利率) / 年化波动率。"""
    excess = annualized_return(prices, periods_per_year) - risk_free_rate
    return excess / annualized_volatility(prices, periods_per_year)


if __name__ == "__main__":
    from data_loader import load_prices

    spy = load_prices()["Close"]
    print("SPY 2015-2024 绩效指标")
    print(f"  年化收益率: {annualized_return(spy):.2%}")
    print(f"  年化波动率: {annualized_volatility(spy):.2%}")
    print(f"  最大回撤:   {max_drawdown(spy):.2%}")
    print(f"  夏普比率:   {sharpe_ratio(spy):.2f}")
