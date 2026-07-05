"""
指标模块（冲刺 2 · 核心逻辑，由用户编写）

本模块把价格序列转换成各种绩效/风险指标。
所有函数都接收 pandas 的价格 Series（通常是收盘价），返回指标结果。
"""

import pandas as pd


def daily_returns(prices: pd.Series) -> pd.Series:
    """
    计算日收益率。

    参数
    ----
    prices : 收盘价序列（index 是日期，值是价格）

    返回
    ----
    每日收益率序列（第一行为 NaN，因为没有前一天可比）

    提示：用 prices 和 prices.shift(1)，或想想 pandas 有没有现成方法。
    """
    # TODO(你来写): 用上面讲的公式实现日收益率
    return prices.pct_change()


def cumulative_returns(prices: pd.Series) -> pd.Series:
    """
    计算累计收益率（从第一天到每一天，总共涨跌了多少）。

    思路（对应上面讲的连乘）：
      1. 先拿到日收益率（复用 daily_returns）
      2. 把第一行的 NaN 用 .fillna(0) 填成 0（第一天没涨没跌）
      3. 变成增长因子 (1 + r)，再 .cumprod() 一路连乘 → 净值曲线
      4. 净值 - 1 就是累计收益率

    返回
    ----
    累计收益率序列（第一行为 0）
    """
    r = daily_returns(prices)
    r = r.fillna(0)
    return (1+r).cumprod()-1


def annualized_return(prices: pd.Series, periods_per_year: int = 252) -> float:
    """
    计算年化收益率（CAGR）——把整段经历折算成平均每年涨跌几个点。

    思路（对应上面 3 步公式）：
      1. 总增长倍数 = 最后价格 / 第一个价格   （用 .iloc[-1] 和 .iloc[0]）
      2. 年数 = 交易日数 / periods_per_year   （交易日数 = len(prices) - 1）
      3. 年化 = 总增长倍数 ** (1 / 年数) - 1

    参数
    ----
    periods_per_year : 一年多少个交易日，日频默认 252

    返回
    ----
    一个数（float），如 0.134 表示年化 13.4%
    """
    total = prices.iloc[-1]/prices.iloc[0]
    years = (len(prices)-1)/periods_per_year
    pct_year = total ** (1/years) - 1
    return pct_year


def annualized_volatility(prices: pd.Series, periods_per_year: int = 252) -> float:
    """
    计算年化波动率——日收益率的标准差，再按时间平方根法则放大到年。

    思路：
      1. 先拿到日收益率（复用 daily_returns；.std() 会自动跳过第一行 NaN）
      2. 日波动率 = 日收益率的标准差 .std()
      3. 年化波动率 = 日波动率 * (periods_per_year ** 0.5)

    返回
    ----
    一个数（float），如 0.18 表示年化波动率 18%
    """
    rwave = daily_returns(prices).std()
    ywave = rwave * (periods_per_year ** 0.5)
    return ywave


def max_drawdown(prices: pd.Series) -> float:
    """
    计算最大回撤——从历史最高点起算，中途最深跌了多少（负数）。

    思路（对应上面 3 步）：
      1. 历史最高水位 = prices.cummax()
      2. 每日回撤 = prices / 历史最高水位 - 1   （<=0）
      3. 最大回撤 = 每日回撤.min()

    返回
    ----
    一个负数（float），如 -0.337 表示最惨跌了 33.7%
    """
    peak = prices.cummax()
    drawdown = prices/peak - 1
    return drawdown.min()


def drawdown_series(prices: pd.Series) -> pd.Series:
    """
    每日回撤序列——每一天相对“历史最高水位”跌了多少（<=0）。
    这就是 max_drawdown 里“取 min 之前”的那一整条曲线，用来画回撤图。

    思路（和 max_drawdown 的前两步一模一样，只是不取 min）：
      1. 历史最高水位 = prices.cummax()
      2. 返回 prices / 历史最高水位 - 1

    返回
    ----
    每日回撤序列（在历史新高那天 = 0，其余为负）
    """
    # TODO(你来写): 两行，返回整条回撤曲线（别取 min）
    peak = prices.cummax()
    return prices/peak - 1


def sharpe_ratio(
    prices: pd.Series,
    risk_free_rate: float = 0.0,
    periods_per_year: int = 252,
) -> float:
    """
    计算夏普比率——每单位风险换回多少超额收益。

    思路（直接复用前面两个函数）：
      1. 年化收益率 = annualized_return(prices, periods_per_year)
      2. 年化波动率 = annualized_volatility(prices, periods_per_year)
      3. 夏普 = (年化收益率 - risk_free_rate) / 年化波动率

    参数
    ----
    risk_free_rate : 无风险年化利率，默认 0（低利率年代常这么简化）

    返回
    ----
    一个数（float），如 0.74
    """
    return (annualized_return(prices, periods_per_year)-risk_free_rate)/annualized_volatility(prices, periods_per_year)


if __name__ == "__main__":
    # 小测试：价格 100 -> 110 -> 99
    test = pd.Series([100.0, 110.0, 99.0])

    print("=== 日收益率 ===")
    r = daily_returns(test)
    print("你的结果:", r.round(4).tolist())
    print("期望:     [nan, 0.1, -0.1]")

    print("\n=== 累计收益率 ===")
    c = cumulative_returns(test)
    print("你的结果:", c.round(4).tolist())
    print("期望:     [0.0, 0.1, -0.01]   # 注意最后是 -1%，不是 0%！")

    # 年化收益率的精确测试：构造一段“正好 252 个交易日、价格从 100 翻倍到 200”的序列
    # 一年正好翻倍 => 年化收益率应当正好 = 100% (1.0)
    doubling = pd.Series([100 * 2 ** (i / 252) for i in range(253)])
    print("\n=== 年化收益率（合成测试）===")
    print("你的结果:", round(annualized_return(doubling), 4))
    print("期望:     1.0   # 一年翻倍 = 年化 100%")

    # 真实 SPY：跑一下看看合不合理（2015-2024 是强劲的十年，年化大概 12%~14%）
    from data_loader import load_prices
    spy = load_prices()["Close"]
    print("\n=== 年化收益率（真实 SPY 2015-2024）===")
    print("SPY 年化:", f"{annualized_return(spy):.2%}")

    # 波动率合成测试：doubling 每天涨幅完全一样 => 一点不抖 => 波动率应当 ≈ 0
    print("\n=== 年化波动率（合成测试：匀速上涨）===")
    print("你的结果:", round(annualized_volatility(doubling), 6))
    print("期望:     0.0   # 每天涨幅相同，毫无波动")

    # 真实 SPY：股票型资产年化波动率通常在 15%~20%
    print("\n=== 年化波动率（真实 SPY 2015-2024）===")
    print("SPY 年化波动率:", f"{annualized_volatility(spy):.2%}")

    # 最大回撤合成测试：100 -> 120 -> 90 -> 110
    #   历史最高: 100,120,120,120 ; 回撤: 0, 0, 90/120-1=-0.25, 110/120-1≈-0.083
    #   最深那次是 -0.25
    dd_test = pd.Series([100.0, 120.0, 90.0, 110.0])
    print("\n=== 最大回撤（合成测试）===")
    print("你的结果:", round(max_drawdown(dd_test), 4))
    print("期望:     -0.25   # 从高点120跌到90")

    # 真实 SPY：2015-2024 最深的一跌就是 2020 新冠崩盘
    print("\n=== 最大回撤（真实 SPY 2015-2024）===")
    print("SPY 最大回撤:", f"{max_drawdown(spy):.2%}")

    # 夏普比率（真实 SPY，无风险利率取 0）
    #   手算核对: 年化收益 13.08% / 年化波动 17.62% ≈ 0.74
    print("\n=== 夏普比率（真实 SPY 2015-2024, rf=0）===")
    print("SPY 夏普:", round(sharpe_ratio(spy), 4))
    print("期望:     约 0.74   # = 13.08% / 17.62%")

    # 传入 3% 无风险利率，夏普会下降（因为门槛提高了）
    print("SPY 夏普 (rf=3%):", round(sharpe_ratio(spy, risk_free_rate=0.03), 4))
