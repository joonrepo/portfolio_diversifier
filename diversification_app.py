import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="The Portfolio Balancer", page_icon="⚖️", layout="wide")

# --- HEADER ---
st.title("⚖️ The Portfolio Balancer")
st.markdown("""
**Don't put all your eggs in one basket.** If you invest everything in one company, a single bad day can hurt your savings. 
Search for the **asset where you invested the most money** below. We will show you how adding a **"Safety Net"** (a different kind of investment) would have protected your money during its worst crash.
""")

# --- 1. THE EMBEDDED DIRECTORY (US First) ---
STOCK_UNIVERSE = {
    # --- USA (S&P 100 Giants + MEME) ---
    "🇺🇸 Apple Inc. (AAPL)": "AAPL",
    "🇺🇸 Microsoft (MSFT)": "MSFT",
    "🇺🇸 Nvidia (NVDA)": "NVDA",
    "🇺🇸 Amazon (AMZN)": "AMZN",
    "🇺🇸 Google (GOOGL)": "GOOGL",
    "🇺🇸 Meta Platforms (META)": "META",
    "🇺🇸 Tesla (TSLA)": "TSLA",
    "🇺🇸 Berkshire Hathaway (BRK-B)": "BRK-B",
    "🇺🇸 JPMorgan Chase (JPM)": "JPM",
    "🇺🇸 Costco (COST)": "COST",
    "🇺🇸 Walmart (WMT)": "WMT",
    "🇺🇸 Coca-Cola (KO)": "KO",
    "🇺🇸 Netflix (NFLX)": "NFLX",
    "🇺🇸 AMD (AMD)": "AMD",
    "🇺🇸 Disney (DIS)": "DIS",
    "🇺🇸 GameStop (GME)": "GME",
    "🇺🇸 AMC Entertainment (AMC)": "AMC",

    # --- CANADA (TSX Giants) ---
    "🇨🇦 Royal Bank of Canada (RY.TO)": "RY.TO",
    "🇨🇦 TD Bank (TD.TO)": "TD.TO",
    "🇨🇦 Shopify Inc. (SHOP.TO)": "SHOP.TO",
    "🇨🇦 Enbridge (ENB.TO)": "ENB.TO",
    "🇨🇦 CP Railway (CP.TO)": "CP.TO",
    "🇨🇦 CN Railway (CNR.TO)": "CNR.TO",
    "🇨🇦 Bank of Montreal (BMO.TO)": "BMO.TO",
    "🇨🇦 Scotiabank (BNS.TO)": "BNS.TO",
    "🇨🇦 Suncor Energy (SU.TO)": "SU.TO",
    "🇨🇦 Constellation Software (CSU.TO)": "CSU.TO",
    "🇨🇦 Barrick Gold (ABX.TO)": "ABX.TO",
    "🇨🇦 Nutrien (NTR.TO)": "NTR.TO",
    "🇨🇦 Loblaw Companies (L.TO)": "L.TO",

    # --- CRYPTO (Top 3) ---
    "🪙 Bitcoin (BTC-USD)": "BTC-USD",
    "🪙 Ethereum (ETH-USD)": "ETH-USD",
    "🪙 Solana (SOL-USD)": "SOL-USD",
}

# --- 2. DEFINING THE BALANCERS ---
BALANCERS_US = {
    'Gold': 'GLD',
    'Everyday Goods (Staples)': 'XLP',
    'Utilities (Power/Water)': 'XLU',
    'Healthcare': 'XLV'
}

BALANCERS_CAD = {
    'Gold': 'CGL.TO',
    'Everyday Goods (Staples)': 'XST.TO',
    'Utilities (Power/Water)': 'XUT.TO',
}

# --- 3. SIDEBAR INPUTS ---
st.sidebar.header("👇 Step 1: Your Investment")

# SINGLE BOX (SEARCHABLE + TOOLTIP)
selected_label = st.sidebar.selectbox(
    "Search for your biggest holding:", 
    options=list(STOCK_UNIVERSE.keys()), 
    index=0,
    help="⚠️ If you can't find your stock, it's not in our prototype list yet. Try 'NVIDIA' or 'SHOPIFY'."
)

user_ticker = STOCK_UNIVERSE[selected_label]

is_canada = user_ticker.endswith(".TO")
currency_symbol = "CAD $" if is_canada else "USD $"
region_name = "Canada 🇨🇦" if is_canada else "USA 🇺🇸"
st.sidebar.caption(f"Detected Region: **{region_name}**")

# --- SELF-FORMATTING INPUT BOX LOGIC ---
if 'invest_val' not in st.session_state:
    st.session_state.invest_val = "5,000"

def format_input():
    val = st.session_state.invest_val.replace(',', '').replace('$', '').strip()
    try:
        st.session_state.invest_val = f"{float(val):,.0f}"
    except ValueError:
        st.session_state.invest_val = "5,000"

amount_input = st.sidebar.text_input(
    f"Amount Invested ({currency_symbol}):", 
    key="invest_val", 
    on_change=format_input
)

investment_amount = float(st.session_state.invest_val.replace(",", ""))

# --- 4. THE ENGINE ---
@st.cache_data
def analyze_portfolio(stock_ticker, is_cad_region):
    balancers = BALANCERS_CAD if is_cad_region else BALANCERS_US
    tickers = [stock_ticker] + list(balancers.values())
    
    # Download 3 Years
    data = yf.download(tickers, period="3y", auto_adjust=True, threads=False)['Close']
    data = data.dropna(axis=1, how='all')
    data = data.ffill().bfill()
    
    best_name, best_ticker = None, None
    lowest_correlation = 1.0 
    returns = data.pct_change().dropna()
    
    for name, ticker in balancers.items():
        if ticker in returns.columns:
            # 30-Day Rolling Correlation (Daily returns)
            avg_corr = returns[stock_ticker].rolling(30).corr(returns[ticker]).mean()
            if avg_corr < lowest_correlation:
                lowest_correlation = avg_corr
                best_name = name
                best_ticker = ticker
                
    return data, best_name, best_ticker, lowest_correlation

# --- RUN ANALYSIS ---
if st.sidebar.button("Analyze Portfolio", type="primary"):
    
    with st.spinner(f"Running stress tests on {user_ticker}..."):
        try:
            df, best_name, best_ticker, corr_score = analyze_portfolio(user_ticker, is_canada)
            
            if user_ticker not in df.columns or best_ticker is None:
                st.error("Data error. Please try another stock.")
                st.stop()

            # --- CALCULATIONS ---
            raw_user_curve = df[user_ticker] / df[user_ticker].iloc[0]
            
            running_max = raw_user_curve.cummax()
            drawdown = (raw_user_curve - running_max) / running_max
            bottom_date = drawdown.idxmin()
            
            subset = drawdown[:bottom_date]
            peak_date = subset[subset == 0].index[-1]
            
            try:
                end_loc = min(len(df), df.index.get_loc(bottom_date) + 5)
                end_date = df.index[end_loc]
            except:
                end_date = bottom_date
                
            crash_user_prices = df[user_ticker].loc[peak_date:end_date]
            crash_balancer_prices = df[best_ticker].loc[peak_date:end_date]
            
            sim_user_curve = (crash_user_prices / crash_user_prices.iloc[0]) * investment_amount
            
            part_stock = (crash_user_prices / crash_user_prices.iloc[0]) * (investment_amount * 0.70)
            part_balancer = (crash_balancer_prices / crash_balancer_prices.iloc[0]) * (investment_amount * 0.30)
            sim_div_curve = part_stock + part_balancer
            
            val_at_bottom_user = sim_user_curve.loc[bottom_date]
            val_at_bottom_div = sim_div_curve.loc[bottom_date]
            saved = val_at_bottom_div - val_at_bottom_user
            
            # --- DISPLAY RESULTS ---
            clean_company_name = selected_label.split('(')[0].replace("🇨🇦", "").replace("🇺🇸", "").replace("🪙", "").strip()
            
            st.success(f"**Recommendation:** We paired **{clean_company_name}** with **{best_name}**.")

            st.subheader(f"📉 The Worst Case Scenario: Buying at the Top")
            
            split_stock_amt = investment_amount * 0.70
            split_balance_amt = investment_amount * 0.30
            
            st.markdown(f"""
Imagine you invested **\${investment_amount:,.0f}** in **{clean_company_name}** on **{peak_date.strftime('%b %d, %Y')}** (the peak), just before it crashed.

Instead of putting all **\${investment_amount:,.0f}** in {clean_company_name}, let's put **\${split_stock_amt:,.0f} (70%)** in {clean_company_name} and **\${split_balance_amt:,.0f} (30%)** in **{best_name}**.
""")

            # --- DYNAMIC METRICS ---
            c1, c2 = st.columns(2)
            c1.metric(
                label=f"Value of 100% {clean_company_name}", 
                value=f"${val_at_bottom_user:,.0f}", 
                delta=f"-${investment_amount - val_at_bottom_user:,.0f} Loss", 
                delta_color="normal"
            )
            c2.metric(
                label=f"Value of {clean_company_name} + {best_name}", 
                value=f"${val_at_bottom_div:,.0f}", 
                delta=f"Saved ${saved:,.0f}", 
                delta_color="normal"
            )

            st.divider()

            st.caption(f"**Your Account Balance Over Time** (Higher is Better)")
            
            fig = go.Figure()
            
            fig.add_trace(go.Scatter(
                x=sim_user_curve.index, y=sim_user_curve, name=f"100% {clean_company_name}", 
                line=dict(color='#FF4B4B', width=3),
                fill='tozeroy', fillcolor='rgba(255, 75, 75, 0.1)'
            ))
            
            fig.add_trace(go.Scatter(
                x=sim_div_curve.index, y=sim_div_curve, name=f"{clean_company_name} + {best_name}", 
                line=dict(color='#00CC96', width=3),
                fill='tozeroy', fillcolor='rgba(0, 204, 150, 0.1)' 
            ))
            
            fig.update_layout(
                yaxis_title=f"Account Value ({currency_symbol})", 
                height=450, margin=dict(t=20, b=0, l=0, r=0), 
                hovermode="x unified",
                legend=dict(yanchor="bottom", y=0.01, xanchor="left", x=0.01)
            )
            fig.update_yaxes(range=[0, investment_amount * 1.1])
            st.plotly_chart(fig, use_container_width=True)
            
            st.info(f"💡 **Insight:** The balanced portfolio stays higher. That gap represents the **${saved:,.0f}** you kept by not putting all your eggs in one basket.")

        except Exception as e:
            st.error(f"An error occurred: {e}")

else:
    st.info("👈 Select a stock in the sidebar and click **Analyze Portfolio**.")