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


def buy_and_hold_nav(prices: pd.Series) -> pd.Series:
    """
    ① 买入持有基准：第一天全仓买入后一直持有，净值 = 价格 / 第一天价格。

    返回
    ----
    净值序列（第一天 = 1.0）
    """
    return prices/prices.iloc[0]


def split_sample(prices: pd.Series, split_date: str):
    """
    ② 样本内/外划分：以 split_date 为界，把价格切成两段。

    思路（用 .loc 按日期切片）：
      in_sample  = split_date 之前（不含）的数据
      out_sample = split_date 及之后的数据

    返回
    ----
    (in_sample, out_sample) 两个 Series
    """
    # TODO(你来写): 用 prices.loc[...] 切出两段并返回
    #   提示：in_sample 到 split_date 前一刻，out_sample 从 split_date 开始
    in_sample = prices[prices.index < split_date]
    out_sample = prices[prices.index >= split_date]
    return in_sample,out_sample


def report(name: str, nav: pd.Series) -> None:
    """打印一份净值的体检报告（管道，已写好）。"""
    from metrics import annualized_return, annualized_volatility, sharpe_ratio, max_drawdown
    print(f"[{name}] 终值 {nav.iloc[-1]:.3f} | 年化 {annualized_return(nav):.2%} | "
          f"波动 {annualized_volatility(nav):.2%} | 回撤 {max_drawdown(nav):.2%} | "
          f"夏普 {sharpe_ratio(nav):.3f}")


if __name__ == "__main__":
    from data_loader import load_prices

    spy = load_prices()["Close"]

    # 全期
    print("===== 全期 2015-2024 =====")
    report("策略  ", run_backtest(spy)["nav"])
    report("买入持有", buy_and_hold_nav(spy))

    # 样本内 vs 样本外：以 2020-01-01 为界
    in_spy, out_spy = split_sample(spy, "2020-01-01")

    print("\n===== 样本内 2015-2019（用来开发/调参）=====")
    report("策略  ", run_backtest(in_spy)["nav"])
    report("买入持有", buy_and_hold_nav(in_spy))

    print("\n===== 样本外 2020-2024（考试，只跑一次）=====")
    report("策略  ", run_backtest(out_spy)["nav"])
    report("买入持有", buy_and_hold_nav(out_spy))
