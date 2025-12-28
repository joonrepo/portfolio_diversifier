# ⚖️ The Portfolio Balancer

**Don't put all your eggs in one basket.**

The Portfolio Balancer is an interactive financial tool designed for beginners. It visually demonstrates the power of **diversification** by simulating how a "Balanced Portfolio" performs during market crashes compared to holding a single risky stock.

## 🎯 The Problem
New investors often put most of their money into a single popular stock (e.g., Tesla, Nvidia, or Bitcoin). When that stock crashes, they panic.

## 🛡️ The Solution
This app uses 3 years of historical data to:
1.  **Find the "Safety Net":** It scans assets like Gold, Utilities, and Consumer Staples to find the one that historically moves *opposite* to your stock.
2.  **Simulate the Crash:** It finds the single worst drawdown period for your stock.
3.  **Prove the Savings:** It visualizes exactly how much money a 70/30 balanced split would have saved you compared to going "All In."

## 🚀 Features
* **Smart Search:** Supports major US Stocks (from S&P 100), Canadian Stocks (from TSX 60), and Top Cryptocurrencies.
* **Correlation Engine:** Uses a rolling 30-day window over 3 years to find the best hedging asset.
* **Crash Simulator:** Automatically detects the worst "buying at the top" scenario.
* **Interactive Charts:** Built with Plotly for detailed zooming and inspection.

## 🛠️ How to Run Locally

1.  **Clone the repository**
    ```bash
    git clone [https://github.com/YOUR_USERNAME/portfolio-balancer.git](https://github.com/YOUR_USERNAME/portfolio-balancer.git)
    cd portfolio-balancer
    ```

2.  **Install dependencies**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Run the app**
    ```bash
    streamlit run diversification_app.py
    ```

## 📦 Tech Stack
* **Python**
* **Streamlit** (Frontend)
* **yfinance** (Market Data)
* **Plotly** (Visualization)
* **Pandas** (Data Analysis)

## ⚠️ Disclaimer
This tool is for educational purposes only. It uses historical data to demonstrate mathematical concepts of diversification. Past performance is not indicative of future results. Not financial advice.
