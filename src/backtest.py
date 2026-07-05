"""
策略与回测引擎（冲刺 3 · 核心逻辑，由用户编写）

流程：价格 → 均线交叉信号 → 防未来函数 → 扣交易成本 → 策略净值
一步步来，本文件会逐个冲刺阶段往里加函数。
"""

import pandas as pd

from metrics import daily_returns


def ma_crossover_signal(prices: pd.Series, fast: int = 20, slow: int = 60) -> pd.Series:
    """
    ① 均线交叉信号：短均线在长均线上方 => 持有(1)，否则 => 空仓(0)。

    思路：
      1. 短期均线 fast_ma = prices.rolling(fast).mean()
      2. 长期均线 slow_ma = prices.rolling(slow).mean()
      3. 信号 = 当 fast_ma > slow_ma 时为 1，否则为 0
         提示：(fast_ma > slow_ma) 得到 True/False 列，再 .astype(int)

    返回
    ----
    信号序列（值为 0 或 1）。前面均线还是 NaN 的那段，比较结果会是 False→0。
    """
    fast_ma = prices.rolling(fast).mean()
    slow_ma = prices.rolling(slow).mean()
    return (fast_ma > slow_ma).astype(int)


def strategy_returns(prices: pd.Series, signal: pd.Series) -> pd.Series:
    """
    ② 防未来函数：把信号变成“诚实的”策略日收益。

    思路：
      1. 今日持仓 position = signal.shift(1)   ★ 用昨天的信号决定今天的仓位 ★
      2. 市场日收益 market_ret = daily_returns(prices)
      3. 策略日收益 = position * market_ret

    返回
    ----
    策略每天的收益率序列（空仓那天为 0）
    """
    position = signal.shift(1)
    return daily_returns(prices) * position


def transaction_cost(signal: pd.Series, cost_rate: float = 0.001) -> pd.Series:
    """
    ③ 交易成本：只在持仓变化（买/卖）的那天扣 cost_rate。

    思路：
      1. 持仓 position = signal.shift(1)   （和防未来函数里同一个 position）
      2. 换手 turnover = position.diff().abs().fillna(0)   （交易日=1，否则=0）
      3. 成本 = turnover * cost_rate

    参数
    ----
    cost_rate : 每次交易成本率，默认 0.001 = 0.1% = 10bps

    返回
    ----
    每日成本序列（只有交易日 > 0）
    """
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
    ④ 组装：跑完整个回测，返回一张包含信号/持仓/净收益/净值的表。

    你要填的只有 net_ret 和 nav 两行，其余是复用你写好的函数 + 打包。
    """
    signal = ma_crossover_signal(prices, fast, slow)
    gross_ret = strategy_returns(prices, signal)
    cost = transaction_cost(signal, cost_rate)

    # TODO(你来写):
    #   net_ret = 毛收益 - 成本，然后 .fillna(0)
    #   nav     = (1 + net_ret) 的累计连乘
    net_ret = (gross_ret - cost).fillna(0)
    nav = (1 + net_ret).cumprod()

    return pd.DataFrame(
        {
            "signal": signal,
            "position": signal.shift(1),
            "net_ret": net_ret,
            "nav": nav,
        }
    )


if __name__ == "__main__":
    from data_loader import load_prices
    from metrics import annualized_return, annualized_volatility, sharpe_ratio, max_drawdown

    spy = load_prices()["Close"]
    bt = run_backtest(spy)
    nav = bt["nav"]

    n_trades = int(bt["position"].diff().abs().fillna(0).sum())
    print(f"持有比例: {bt['signal'].mean():.1%}   |   10 年交易次数: {n_trades}\n")

    # 把策略净值当成价格序列，直接复用冲刺2的指标 => 策略体检报告
    print("=== 均线交叉策略 体检报告（已防未来函数 + 扣0.1%成本）===")
    print(f"终值(1元变成): {nav.iloc[-1]:.4f}")
    print(f"年化收益:      {annualized_return(nav):.2%}")
    print(f"年化波动:      {annualized_volatility(nav):.2%}")
    print(f"最大回撤:      {max_drawdown(nav):.2%}")
    print(f"夏普比率:      {sharpe_ratio(nav):.4f}")
