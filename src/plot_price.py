"""
价格曲线绘图（冲刺 1 · 管道代码）

把收盘价画成时间序列图，并把图保存到 output/。
"""

from pathlib import Path

import matplotlib.pyplot as plt

from data_loader import load_prices, ROOT

OUTPUT_DIR = ROOT / "output"


def plot_close(ticker: str = "SPY") -> None:
    df = load_prices(ticker)

    OUTPUT_DIR.mkdir(exist_ok=True)

    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(df.index, df["Close"], color="steelblue", linewidth=1.2)

    ax.set_title(f"{ticker} Close Price (Adjusted)", fontsize=14, fontweight="bold")
    ax.set_xlabel("Date")
    ax.set_ylabel("Price (USD)")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()

    out = OUTPUT_DIR / f"{ticker}_close_price.png"
    fig.savefig(out, dpi=120)
    print(f"图已保存: {out}")


if __name__ == "__main__":
    plot_close()
