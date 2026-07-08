"""
数据加载模块。

从 yfinance 拉取行情并缓存到本地 CSV，之后直接读缓存：
避免重复联网，且保证各环节读到同一份数据、结果可复现。
"""

from pathlib import Path

import pandas as pd
import yfinance as yf

# 项目根目录 = 本文件的上一级（src/ 的父目录）
ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"


def load_prices(
    ticker: str = "SPY",
    start: str = "2015-01-01",
    end: str = "2024-12-31",
    refresh: bool = False,
) -> pd.DataFrame:
    """
    加载某支标的的日频 OHLCV 数据。

    参数
    ----
    ticker : 标的代码，如 "SPY"（美股/ETF，走 yfinance）
    start / end : 起止日期，字符串 "YYYY-MM-DD"
    refresh : True 时强制重新联网下载，覆盖本地缓存

    返回
    ----
    DataFrame，index 是日期(DatetimeIndex)，列为 Open/High/Low/Close/Volume
    """
    DATA_DIR.mkdir(exist_ok=True)
    cache = DATA_DIR / f"{ticker}_{start}_{end}.csv"

    # 有缓存且不强制刷新 → 直接读本地
    if cache.exists() and not refresh:
        df = pd.read_csv(cache, index_col=0, parse_dates=True)
        return df

    # 否则联网下载
    #   auto_adjust=True：用“复权价”，把分红和拆股的影响抹平，
    #   这样价格曲线连续、算收益率才不会因为分红那天“凭空跳一下”而失真。
    raw = yf.download(
        ticker,
        start=start,
        end=end,
        auto_adjust=True,
        progress=False,
    )

    if raw.empty:
        raise ValueError(f"没拉到 {ticker} 的数据，检查代码或网络。")

    # yfinance 新版返回的是 MultiIndex 列（('Close','SPY') 这种），
    # 单支标的我们把它压平成普通列名 Open/High/Low/Close/Volume。
    if isinstance(raw.columns, pd.MultiIndex):
        raw.columns = raw.columns.get_level_values(0)

    df = raw[["Open", "High", "Low", "Close", "Volume"]].copy()
    df.index.name = "Date"

    df.to_csv(cache)
    return df


if __name__ == "__main__":
    df = load_prices()
    print(f"标的: SPY")
    print(f"行数: {len(df)}  (每行一个交易日)")
    print(f"时间范围: {df.index.min().date()} → {df.index.max().date()}")
    print("\n前 3 行:")
    print(df.head(3))
    print("\n统计概况:")
    print(df.describe().round(2))
