import streamlit as st
import pandas as pd
import yfinance as yf
import plotly.graph_objects as go
import requests
from fpdf import FPDF
import io
import base64

# Financial Ratios 

def calc_liquidity(data):
    try:
        ca = data['ca']
        cl = data['cl']
        inventory = data['inventory']
        casheq = data['casheq']
        opcf = data['opcf']

        cr = ca / cl
        atr = (ca - inventory) / cl
        cashr = casheq / cl
        ocflr = opcf / cl

        return {
            "Current Ratio": round(cr, 2),
            "Acid-Test Ratio": round(atr, 2),
            "Cash Ratio": round(cashr, 2),
            "Operating Cash Flow Ratio": round(ocflr, 2)
        }
    except Exception as e:
        return {"error": str(e)}

def calc_lev(data):
    try:
        td = data['td']
        ta = data['ta']
        te = data['te']
        oi = data['oi']
        ie = data['ie']

        dta = td / ta
        dte = td / te
        icr = oi / ie

        return {
            "Debt to Asset Ratio": round(dta, 2),
            "Debt to Equity Ratio": round(dte, 2),
            "Interest Coverage Ratio": round(icr, 2)
        }
    except Exception as e:
        return {"error": str(e)}

def calc_eff(data):
    try:
        ns = data['ns']
        ata = data['ata']
        cogs = data['cogs']
        ainv = data['ainv']
        ncs = data['ncs']
        aar = data['aar']

        assetturnratio = ns / ata
        itr = cogs / ainv
        rtr = ncs / aar
        dsinv = 365 / itr

        return {
            "Asset Turnover Ratio": round(assetturnratio, 2),
            "Inventory Turnover Ratio": round(itr, 2),
            "Receivables Turnover Ratio": round(rtr, 2),
            "Days Sales in Inventory": round(dsinv, 2)
        }
    except Exception as e:
        return {"error": str(e)}

def calc_prof(data):
    try:
        gp = data['gp']
        ns = data['ns']
        oinc = data['oinc']
        ta = data['ta']
        te = data['te']
        ninc = data['ninc']

        gmr = gp / ns
        omr = oinc / ns
        roar = ninc / ta
        roeq = ninc / te

        return {
            "Gross Margin Ratio": round(gmr, 2),
            "Operating Margin Ratio": round(omr, 2),
            "Return on Assets": round(roar, 2),
            "Return on Equity": round(roeq, 2)
        }
    except Exception as e:
        return {"error": str(e)}

def calc_mav(data):
    try:
        mps = data['mps']
        eps = data['eps']
        dps = data['dps']
        bvps = data['bvps']

        pe = mps / eps
        dpr = dps / eps
        pb = mps / bvps

        return {
            "Price to Earnings Ratio": round(pe, 2),
            "Dividend Payout Ratio": round(dpr, 2),
            "Price to Book Ratio": round(pb, 2)
        }
    except Exception as e:
        return {"error": str(e)}
    
# Business folder functions
from Business.cac import calc_cac
from Business.churn_rate import calc_churn
from Business.cltv import calc_cltv
from Business.revenue_growth_rate import calc_rev_growth_rate

# Investment folder functions
from Investment.EMI import emi_calc
from Investment.irr_npv_roi_bep import calc_bep, calc_irr, calc_npv, calc_roi, payback_calc

# SIP Calculator function   

def calcsip(amount, duration, rate):
    ai = amount * 12 * duration  
    months = duration * 12  
    monthlyrate = rate / 12 / 100  

    fv = amount * (((1 + monthlyrate) ** months - 1) / monthlyrate) * (1 + monthlyrate)
    roi = fv - ai

    return{"Annual Investment": amount * 12, "Total Investment": ai, "Future Value": fv, "Return on Investment": roi}


#Streamlit page 

st.set_page_config(page_title="Finance Tools", layout="wide")
st.title("Finance Tools Dashboard")

menu = st.sidebar.selectbox("Select Tool", ["Stock Portfolio", "Financial Ratios", "SIP Calculator", "Stock Screener", "Stock Search", "Business & Investment Tools"])

if menu == "Stock Portfolio":
    st.header("Stock Portfolio Dashboard")

    # Initialize session state for portfolio
    if 'portfolio_data' not in st.session_state:
        st.session_state.portfolio_data = pd.DataFrame(columns=['Ticker', 'Quantity', 'Buy Price'])

    # Portfolio Management in Sidebar
    st.sidebar.header("Portfolio Management")

    # Add New Stock
    with st.sidebar.expander("Add New Stock", expanded=False):
        with st.form("add_stock_form"):
            new_ticker = st.text_input("Stock Ticker").upper()
            new_qty = st.number_input("Quantity", min_value=1, step=1)
            new_price = st.number_input("Buy Price ($)", min_value=0.01, step=0.01, format="%.2f")
            submit_button = st.form_submit_button("Add Stock")
            
            if submit_button and new_ticker:
                # Add new stock to portfolio
                new_stock = pd.DataFrame({
                    'Ticker': [new_ticker],
                    'Quantity': [new_qty],
                    'Buy Price': [new_price]
                })
                st.session_state.portfolio_data = pd.concat([st.session_state.portfolio_data, new_stock], ignore_index=True)
                st.success(f"Added {new_qty} shares of {new_ticker} at ${new_price}")

    # Edit Portfolio
    with st.sidebar.expander("Manage Portfolio", expanded=True):
        edited_df = st.data_editor(
            st.session_state.portfolio_data, num_rows="dynamic", key="portfolio_editor", use_container_width=True, column_config={
                "Ticker": st.column_config.TextColumn("Ticker", help="Stock ticker symbol"),
                "Quantity": st.column_config.NumberColumn("Quantity", help="Number of shares", min_value=0, step=1),
                "Buy Price": st.column_config.NumberColumn("Buy Price ($)", help="Purchase price per share", min_value=0.0, format="$%.2f")})
        st.session_state.portfolio_data = edited_df

    # Convert portfolio data to lists for processing
    if not st.session_state.portfolio_data.empty:
        tickers = st.session_state.portfolio_data['Ticker'].tolist()
        qty = st.session_state.portfolio_data['Quantity'].tolist()
        bp = st.session_state.portfolio_data['Buy Price'].tolist()
    else:
        st.info("Please add stocks to your portfolio using the sidebar.")
        st.stop()

    try:
        qty = list(map(int, qty))
        bp = list(map(float, bp))
    except:
        st.error("Please enter valid numbers for quantity and buy prices.")
        st.stop()

    if len(tickers) != len(qty) or len(tickers) != len(bp):
        st.error("Number of tickers, qty, and buy prices must match.")
        st.stop()

    data = []
    totalval = 0

    for ticker, qty_, buy in zip(tickers, qty, bp):
        try:
            stock = yf.Ticker(ticker.strip())
            cp = stock.info.get("regularMarketPrice")
            if cp is None:
                st.warning(f"Price not found for {ticker}")
                continue
            name = stock.info.get("shortName", ticker.strip())

            value = cp * qty_
            cost = buy * qty_
            pl = value - cost
            plpct = (pl / cost) * 100 if cost != 0 else 0
            totalval += value

            data.append({
                "Ticker": ticker.strip(),
                "Name": name,
                "Quantity": qty_,
                "Buy Price": buy,
                "Current Price": round(cp, 2),
                "Value": round(value, 2),
                "Gain/Loss": round(pl, 2),
                "Gain/Loss %": round(plpct, 2)
            })

        except Exception as e:
            st.warning(f"Could not fetch data for {ticker}: {e}")

    df = pd.DataFrame(data)

    if not df.empty:
        # Display total portfolio value at the top
        st.markdown(f"### 💼 Total Portfolio Value: ${round(totalval, 2):,.2f}")
        
        # Portfolio Summary Table
        st.subheader("Portfolio Summary")
        styled_df = df.style.applymap(
            lambda x: 'color: red' if isinstance(x, float) and x < 0 else 'color: green',
            subset=["Gain/Loss", "Gain/Loss %"]
        ).format({
            'Buy Price': '${:,.2f}',
            'Current Price': '${:,.2f}',
            'Value': '${:,.2f}',
            'Gain/Loss': '${:,.2f}',
            'Gain/Loss %': '{:,.2f}%'
        })
        st.dataframe(styled_df, use_container_width=True)

        # Portfolio Allocation 
        st.subheader("Portfolio Allocation")
        col1, col2 = st.columns([2, 1])  # Adjust ratio for pie chart and table

        with col1:
            # Pie
            fig1 = go.Figure(data=[go.Pie(
                labels=df["Name"],  # Using company names instead of tickers
                values=df["Value"],
                hole=.4,
                hovertemplate="<b>%{label}</b><br>" +
                            "Value: $%{value:,.2f}<br>" +
                            "Allocation: %{percent}<br>" +
                            "<extra></extra>"
            )])
            fig1.update_layout(
                title="Portfolio Allocation Chart",
                showlegend=True
            )
            st.plotly_chart(fig1, use_container_width=True)

        with col2:
            # Allocation tab
            allocation_df = pd.DataFrame({
                'Stock': df['Name'],
                'Value': df['Value'],
                'Allocation %': (df['Value'] / df['Value'].sum() * 100).round(2)
            }).sort_values('Allocation %', ascending=False)

            st.markdown("Allocation Breakdown")
            st.dataframe(
                allocation_df.style.format({
                    'Value': '${:,.2f}',
                    'Allocation %': '{:,.2f}%'
                }),
                use_container_width=True,
                height=400  # Fixed height to match pie chart
            )

        # Stock Price History
        st.subheader("Stock Price History")
        selected_stock = st.selectbox("Select Stock", tickers)
        if selected_stock:
            hist = yf.download(selected_stock, period="6mo", interval="1d")
            # Using candlestick chart instead of line chart
            fig2 = go.Figure(data=[go.Candlestick(
                x=hist.index,
                open=hist['Open'],
                high=hist['High'],
                low=hist['Low'],
                close=hist['Close'],
                name=selected_stock)])
            fig2.update_layout(
                title=f"{selected_stock} Price History (6 months)",
                yaxis_title="Price (USD)",
                xaxis_title="Date",
                template="plotly_dark")
            st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("No valid stock data to display.")

elif menu == "Financial Ratios":
    st.header("Financial Ratios Calculator")

    category = st.selectbox("Select ratio category:", ["Liquidity", "Leverage", "Efficiency", "Profitability", "Market Value"])

    if category == "Liquidity":
        ca = st.number_input("Current Assets (ca)", min_value=0)
        cl = st.number_input("Current Liabilities (cl)", min_value=0)
        inventory = st.number_input("Inventory", min_value=0)
        casheq = st.number_input("Cash & Equivalents", min_value=0)
        opcf = st.number_input("Operating Cash Flow", min_value=0)

        if st.button("Calculate Liquidity Ratios"):
            data = {'ca': ca, 'cl': cl, 'inventory': inventory, 'casheq': casheq, 'opcf': opcf}
            res = calc_liquidity(data)
            if "error" in res:
                st.error(res["error"])
            else:
                for k, v in res.items():
                    st.write(f"**{k}:** {v}")

    elif category == "Leverage":
        td = st.number_input("Total Debt (td)", min_value=0)
        ta = st.number_input("Total Assets (ta)", min_value=0)
        te = st.number_input("Total Equity (te)", min_value=0)
        oi = st.number_input("Operating Income (oi)", min_value=0)
        ie = st.number_input("Interest Expense (ie)", min_value=0)

        if st.button("Calculate Leverage Ratios"):
            data = {'td': td, 'ta': ta, 'te': te, 'oi': oi, 'ie': ie}
            res = calc_lev(data)
            if "error" in res:
                st.error(res["error"])
            else:
                for k, v in res.items():
                    st.write(f"{k}:{v}")

    elif category == "Efficiency":
        ns = st.number_input("Net Sales (ns)", min_value=0)
        ata = st.number_input("Average Total Assets (ata)", min_value=0)
        cogs = st.number_input("Cost of Goods Sold (cogs)", min_value=0)
        ainv = st.number_input("Average Inventory (ainv)", min_value=0)
        ncs = st.number_input("Net Credit Sales (ncs)", min_value=0)
        aar = st.number_input("Average Accounts Receivable (aar)", min_value=0)

        if st.button("Calculate Efficiency Ratios"):
            data = {'ns': ns, 'ata': ata, 'cogs': cogs, 'ainv': ainv, 'ncs': ncs, 'aar': aar}
            res = calc_eff(data)
            if "error" in res:
                st.error(res["error"])
            else:
                for k, v in res.items():
                    st.write(f" {k}:  {v}")

    elif category == "Profitability":
        gp = st.number_input("Gross Profit (gp)", min_value=0)
        ns = st.number_input("Net Sales (ns)", min_value=0)
        oinc = st.number_input("Operating Income (oinc)", min_value=0)
        ta = st.number_input("Total Assets (ta)", min_value=0)
        te = st.number_input("Total Equity (te)", min_value=0)
        ninc = st.number_input("Net Income (ninc)", min_value=0)

        if st.button("Calculate Profitability Ratios"):
            data = {'gp': gp, 'ns': ns, 'oinc': oinc, 'ta': ta, 'te': te, 'ninc': ninc}
            res = calc_prof(data)
            if "error" in res:
                st.error(res["error"])
            else:
                for k, v in res.items():
                    st.write(f" {k}:  {v}")

    elif category == "Market Value":
        mps = st.number_input("Market Price per Share (mps)", min_value=0.0)
        eps = st.number_input("Earnings per Share (eps)", min_value=0.0)
        dps = st.number_input("Dividends per Share (dps)", min_value=0.0)
        bvps = st.number_input("Book Value per Share (bvps)", min_value=0.0)

        if st.button("Calculate Market Value Ratios"):
            data = {'mps': mps, 'eps': eps, 'dps': dps, 'bvps': bvps}
            res = calc_mav(data)
            if "error" in res:
                st.error(res["error"])
            else:
                for k, v in res.items():
                    st.write(f" {k}:  {v}")

elif menu == "SIP Calculator":
    st.header("SIP Calculator")
    
    # Description Section
    with st.expander("What is SIP?", expanded=True):
        st.markdown(""" SIP or Systematic Investment Plan, is method of investing in mutual funds where a fixed amount is regularly invested at specific intervals, usually they are monthly or quarterly. 
                    It is well disciplied approach to invest allowing investors to accumulate wealth over time by regular small amount of investment""")
    
    st.markdown("---")  #section separation
    
    amount = st.number_input("Monthly Investment Amount (₹)", min_value=0.0)
    duration = st.number_input("Duration (Years)", min_value=1, step=1)
    rate = st.number_input("Expected Annual Rate of Return (%)", min_value=0.0)

    if st.button("Calculate SIP"):
        results = calcsip(amount, duration, rate)
        
        # Display yexted res
        st.write(f"Annual Investment:  ₹{results['Annual Investment']}")
        st.write(f"Total Investment: ₹{results['Total Investment']}")
        st.write(f"Future Value: ₹{round(results['Future Value'], 2)}")
        st.write(f"Return on Investment: ₹{round(results['Return on Investment'], 2)}")
        
        # Create a pie chart to visualize investment vs returns
        fig = go.Figure(data=[go.Pie(
            labels=['Total Investment', 'Returns'],
            values=[results['Total Investment'], results['Return on Investment']],
            hole=.4,
            marker_colors=["#0fa2dc", "#fc0000"],
            hovertemplate="<b>%{label}</b><br>" +
                         "Amount: ₹%{value:,.2f}<br>" +
                         "Percentage: %{percent}<br>" +
                         "<extra></extra>"
        )])
        
        fig.update_layout(
            title="Investment and Returns Breakdown", showlegend=True, annotations=[dict(text=f"Total<br>₹{round(results['Future Value'], 2):,}", x=0.5, y=0.5, font_size=15, showarrow=False)])
        
        st.plotly_chart(fig, use_container_width=True)

        # Gen PDF
        if st.button("Generate PDF Report"):
            pdf = FPDF()
            pdf.add_page()
            pdf.set_font("Arial", "B", 16)
            pdf.cell(0, 10, "SIP Calculator Results", ln=True, align='C')
            pdf.ln(10)
            
            # Add params
            pdf.set_font("Arial", "B", 12)
            pdf.cell(0, 10, "Input Parameters:", ln=True)
            pdf.set_font("Arial", "", 12)
            pdf.cell(0, 10, f"Monthly Investment: Rs.{amount}", ln=True)
            pdf.cell(0, 10, f"Duration: {duration} years", ln=True)
            pdf.cell(0, 10, f"Expected Annual Return: {rate}%", ln=True)
            pdf.ln(10)
            
            # Add res
            pdf.set_font("Arial", "B", 12)
            pdf.cell(0, 10, "Results:", ln=True)
            pdf.set_font("Arial", "", 12)
            pdf.cell(0, 10, f"Annual Investment: Rs.{results['Annual Investment']:,.2f}", ln=True)
            pdf.cell(0, 10, f"Total Investment: Rs.{results['Total Investment']:,.2f}", ln=True)
            pdf.cell(0, 10, f"Future Value: Rs.{results['Future Value']:,.2f}", ln=True)
            pdf.cell(0, 10, f"Return on Investment: Rs.{results['Return on Investment']:,.2f}", ln=True)
            
            pdf.output("sip_calculation_results.pdf")
            st.success("PDF has been generated! Check your workspace folder for 'sip_calculation_results.pdf'")

elif menu == "Stock Screener":
    st.header("Stock Screener Tool")
    st.write("Filter stocks using key financial and technical indicators.")

    screener_tickers = st.text_area("Enter stock tickers (comma-separated)", "AAPL, MSFT, TSLA, AMZN, NVDA, GOOG, META, BRK-B, JPM, WMT, ORCL, UNH, JNJ, IBM, GE, ABT, MCD, PEP, CAT, BA").upper().split(",")

    selected_indicators = st.multiselect(
        "Choose indicators to display",["P/E Ratio", "PEG Ratio", "ROE", "EPS", "Debt to Equity", "Current Ratio","Dividend Yield", "Price to Book", "Price to Sales", "50 MA", "200 MA", "RSI"])

    data = []
    for ticker in screener_tickers:
        try:
            ticker = ticker.strip()
            stock = yf.Ticker(ticker)
            info = stock.info
            hist = stock.history(period="6mo")

            row = {"Ticker": ticker}
            if "P/E Ratio" in selected_indicators:
                row["P/E Ratio"] = round(info.get("trailingPE", 0), 2)
            if "PEG Ratio" in selected_indicators:
                row["PEG Ratio"] = round(info.get("pegRatio", 0), 2)
            if "ROE" in selected_indicators:
                row["ROE"] = round(info.get("returnOnEquity", 0) * 100, 2)
            if "EPS" in selected_indicators:
                row["EPS"] = round(info.get("trailingEps", 0), 2)
            if "Debt to Equity" in selected_indicators:
                row["Debt to Equity"] = round(info.get("debtToEquity", 0), 2)
            if "Current Ratio" in selected_indicators:
                row["Current Ratio"] = round(info.get("currentRatio", 0), 2)
            if "Dividend Yield" in selected_indicators:
                row["Dividend Yield (%)"] = round(info.get("dividendYield", 0) * 100, 2)
            if "Price to Book" in selected_indicators:
                row["Price to Book"] = round(info.get("priceToBook", 0), 2)
            if "Price to Sales" in selected_indicators:
                row["Price to Sales"] = round(info.get("priceToSalesTrailing12Months", 0), 2)
            if "50 MA" in selected_indicators:
                row["50 MA"] = round(hist["Close"].rolling(window=50).mean().iloc[-1], 2)
            if "200 MA" in selected_indicators:
                row["200 MA"] = round(hist["Close"].rolling(window=200).mean().iloc[-1], 2)
            if "RSI" in selected_indicators:
                delta = hist["Close"].diff()
                gain = delta.where(delta > 0, 0)
                loss = -delta.where(delta < 0, 0)
                avg_gain = gain.rolling(window=14).mean().iloc[-1]
                avg_loss = loss.rolling(window=14).mean().iloc[-1]
                rs = avg_gain / avg_loss if avg_loss != 0 else 0
                rsi = 100 - (100 / (1 + rs))
                row["RSI"] = round(rsi, 2)

            data.append(row)

        except Exception as e:
            st.warning(f"{ticker}: {e}")

    if data:
        df_screen = pd.DataFrame(data)
        st.dataframe(df_screen)

elif menu == "Stock Search":
    st.header("Stock Search")
    
    # Search input
    search_query = st.text_input("Enter Stock Symbol").upper()
    
    if search_query:
        try:
            # Get stock info
            stock = yf.Ticker(search_query)
            info = stock.info
            
            # Company Profile
            st.subheader("Company Profile")
            col1, col2 = st.columns([1, 2])
            
            with col1:
                if "logo_url" in info:
                    st.image(info["logo_url"], width=100)
                st.write(f"Symbol: {search_query}")
                st.write(f"Sector: {info.get('sector', 'N/A')}")
                st.write(f"Industry: {info.get('industry', 'N/A')}")
            
            with col2:
                st.write(f" Company Name:  {info.get('longName', 'N/A')}")
                st.write(f" Country:  {info.get('country', 'N/A')}")
                st.write(f" Website:  {info.get('website', 'N/A')}")
                if "longBusinessSummary" in info:
                    st.write(" Business Summary: ")
                    st.write(info["longBusinessSummary"])
            
            # Key Statistics
            st.subheader("Key Statistics")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Current Price", f"${info.get('currentPrice', 'N/A')}")
                st.metric("Market Cap", f"${info.get('marketCap', 'N/A'):,}")
                st.metric("P/E Ratio", round(info.get('trailingPE', 0), 2))
            
            with col2:
                st.metric("52 Week High", f"${info.get('fiftyTwoWeekHigh', 'N')}")
                st.metric("52 Week Low", f"${info.get('fiftyTwoWeekLow', 'N')}")
                st.metric("Volume", f"{info.get('volume', 'N/A'):,}")
            
            with col3:
                st.metric("Dividend Yield", f"{info.get('dividendYield', 0) * 100:.2f}%")
                st.metric("Beta", round(info.get('beta', 0), 2))
                st.metric("EPS", f"${info.get('trailingEps', 0):.2f}")
            
            # Stock Price Hist
            st.subheader("Price History (6 mo)")
            hist = stock.history(period="6mo")
            fig = go.Figure(data=[go.Candlestick(
x=hist.index, open=hist['Open'],
high=hist['High'],
low=hist['Low'],
close=hist['Close']
            )])
            
            fig.update_layout(
                title=f"{search_query} Stock Price",
                yaxis_title="Price (USD)",
                xaxis_title="Date",
                template="plotly_dark"
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Additional Analysis
            if not hist.empty:
                st.subheader("Technical Indicators")
                col1, col2 = st.columns(2)
                
                with col1:
                    # Calc
                    ma50 = hist['Close'].rolling(window=50).mean().iloc[-1]
                    ma200 = hist['Close'].rolling(window=200).mean().iloc[-1]
                    current_price = hist['Close'].iloc[-1]
                    
                    st.metric("50-Day MA", f"${ma50:.2f}")
                    st.metric("200-Day MA", f"${ma200:.2f}")
                
                with col2:
                    # Calc RSI
                    delta = hist['Close'].diff()
                    gain = delta.where(delta > 0, 0)
                    loss = -delta.where(delta < 0, 0)
                    avg_gain = gain.rolling(window=14).mean().iloc[-1]
                    avg_loss = loss.rolling(window=14).mean().iloc[-1]
                    rs = avg_gain / avg_loss if avg_loss != 0 else 0
                    rsi = 100 - (100 / (1 + rs))
                    
                    st.metric("RSI (14-day)", f"{rsi:.2f}")
                    st.metric("Volume (Avg)", f"{hist['Volume'].mean():,.0f}")
        
        except Exception as e:
            st.error(f"Error fetching data for {search_query}: {str(e)}")
            st.info("Please ensure you've entered a valid stock symbol.")

elif menu == "Business & Investment Tools":
    st.header("Business & Investment Tools")
    
    tool_category = st.selectbox("Select Tool Category", ["Business Metrics", "Investment Analysis"])
    
    if tool_category == "Business Metrics":
        st.subheader("Business Metrics Calculator")
        
        metric_type = st.selectbox("Select Metric", ["Customer Acquisition Cost (CAC)", 
                                                    "Customer Lifetime Value (CLTV)", 
                                                    "Churn Rate",
                                                    "Revenue Growth Rate"])
        
        if metric_type == "Customer Acquisition Cost (CAC)":
            sale_mrkt_cost = st.number_input("Sales and Marketing Cost", min_value=0.0)
            new_cust = st.number_input("Number of New Customers", min_value=1)
            
            if st.button("Calculate CAC"):
                cac = calc_cac(sale_mrkt_cost, new_cust)
                st.success(f"Customer Acquisition Cost: ${round(cac, 2)}")
                
                # Visualization
                fig = go.Figure(data=[go.Indicator(
                    mode="number+delta",
                    value=cac,
                    number={'prefix': "$"},
                    delta={'position': "top", 'reference': sale_mrkt_cost/new_cust},
                    domain={'x': [0, 1], 'y': [0, 1]}
                )])
                st.plotly_chart(fig, use_container_width=True)
        
        elif metric_type == "Customer Lifetime Value (CLTV)":
            avg_pur_val = st.number_input("Average Purchase Value ($)", min_value=0.0)
            pur_freq = st.number_input("Purchase Frequency (per year)", min_value=0.0)
            cust_lifespan = st.number_input("Customer Lifespan (years)", min_value=0.0)
            
            if st.button("Calculate CLTV"):
                cltv = calc_cltv(avg_pur_val, pur_freq, cust_lifespan)
                st.success(f"Customer Lifetime Value: ${round(cltv, 2)}")
                
                # Visualization
                fig = go.Figure(data=[go.Indicator(
                    mode="number+delta",
                    value=cltv,
                    number={'prefix': "$"},
                    delta={'position': "top", 'reference': avg_pur_val},
                    domain={'x': [0, 1], 'y': [0, 1]}
                )])
                st.plotly_chart(fig, use_container_width=True)
        
        elif metric_type == "Churn Rate":
            cust_lost = st.number_input("Number of Customers Lost", min_value=0)
            cust_at_beginning = st.number_input("Number of Customers at Start", min_value=1)
            
            if st.button("Calculate Churn Rate"):
                churn = calc_churn(cust_lost, cust_at_beginning)
                st.success(f"Churn Rate: {round(churn * 100, 2)}%")
                
                # Visualise
                fig = go.Figure(data=[go.Indicator(
                    mode="gauge+number",
                    value=churn * 100,
                    title={'text': "Churn Rate"},
                    domain={'x': [0, 1], 'y': [0, 1]},
                    gauge={
                        'axis': {'range': [None, 100]},
                        'bar': {'color': "#FF4B4B" if churn > 0.2 else "#2ECC71"},
                        'steps': [
                            {'range': [0, 20], 'color': "lightgray"},
                            {'range': [20, 100], 'color': "gray"}
                        ]
                    }
                )])
                st.plotly_chart(fig, use_container_width=True)
        
        elif metric_type == "Revenue Growth Rate":
            cur_rev = st.number_input("Current Period Revenue ($)", min_value=0.0)
            prev_rev = st.number_input("Previous Period Revenue ($)", min_value=0.0)
            
            if st.button("Calculate Growth Rate"):
                growth_rate = calc_rev_growth_rate(cur_rev, prev_rev)
                st.success(f"Revenue Growth Rate: {round(growth_rate * 100, 2)}%")
                
                # Visualization
                fig = go.Figure(data=[go.Indicator(
                    mode="delta",
                    value=cur_rev,
                    delta={'reference': prev_rev, 'relative': True, 'position': "top"},
                    domain={'x': [0, 1], 'y': [0, 1]}
                )])
                st.plotly_chart(fig, use_container_width=True)
    
    else:  # Investment 
        st.subheader("Investment Analysis Tools")
        
        analysis_type = st.selectbox("Select Analysis Type", 
                                   ["EMI Calculator", "IRR Calculator", "NPV Calculator", "ROI Calculator", "Break-Even Point", "Payback Period"])
        
        if analysis_type == "EMI Calculator":
            principal = st.number_input("Principal Amount ($)", min_value=0.0)
            rate = st.number_input("Annual Interest Rate (%)", min_value=0.0)
            time = st.number_input("Loan Term (Years)", min_value=1)
            
            if st.button("Calculate EMI"):
                emi = emi_calc(principal, rate, time)
                total_payment = emi * 12 * time
                interest_paid = total_payment - principal
                
                st.success(f"Monthly EMI: {round(emi, 2)}")
                st.info(f"Total Payment: {round(total_payment, 2)}")
                st.info(f"Total Interest: {round(interest_paid, 2)}")
                
                # Visualize
                fig = go.Figure(data=[go.Pie(
                    labels=['Principal', 'Interest'],
                    values=[principal, interest_paid],
                    hole=.4,
                    marker_colors=["#188bde", "#f4780b"])])
                fig.update_layout(title="Loan Breakdown")
                st.plotly_chart(fig, use_container_width=True,)

        elif analysis_type in ["IRR Calculator", "NPV Calculator", "ROI Calculator"]:
            cashflows = []
            initial_investment = st.number_input("Initial Investment ($)", min_value=0.0)
            cashflows.append(-initial_investment)
            
            num_periods = st.number_input("Number of Periods", min_value=1, max_value=10, value=5)
            
            for i in range(num_periods):
                cf = st.number_input(f"Cash Flow for Period {i+1} ($)", key=f"cf_{i}")
                cashflows.append(cf)
            
            if analysis_type == "IRR Calculator":
                if st.button("Calculate IRR"):
                    irr = calc_irr(cashflows)
                    st.success(f"Internal Rate of Return (IRR): {round(irr * 100, 2)}%")
            
            elif analysis_type == "NPV Calculator":
                discount_rate = st.number_input("Discount Rate (%)", min_value=0.0)
                if st.button("Calculate NPV"):
                    npv = calc_npv(cashflows, discount_rate/100)
                    st.success(f"Net Present Value (NPV): ${round(npv, 2)}")
            
            else:  # ROI Calc
                if st.button("Calculate ROI"):
                    roi = calc_roi(cashflows)
                    st.success(f"Return on Investment (ROI): {round(roi * 100, 2)}%")
        
        elif analysis_type == "Break-Even Point":
            fixed_costs = st.number_input("Fixed Costs ($)", min_value=0.0)
            price = st.number_input("Price per Unit ($)", min_value=0.0)
            variable_cost = st.number_input("Variable Cost per Unit ($)", min_value=0.0)
            
            if st.button("Calculate Break-Even Point"):
                bep = calc_bep(fixed_costs, price, variable_cost)
                st.success(f"Break-Even Point: {round(bep)} units")
                
                # Visualize
                units = range(0, int(bep*2))
                total_costs = [fixed_costs + (variable_cost * x) for x in units]
                total_revenue = [price * x for x in units]
                
                fig = go.Figure()
                fig.add_trace(go.Scatter(x=units, y=total_costs, name="Total Costs"))
                fig.add_trace(go.Scatter(x=units, y=total_revenue, name="Total Revenue"))
                fig.update_layout(title="Break-Even Analysis",
                                xaxis_title="Units",
                                yaxis_title="Amount ($)")
                st.plotly_chart(fig, use_container_width=True)
        
        elif analysis_type == "Payback Period":
            initial_investment = st.number_input("Initial Investment ($)", min_value=0.0)
            annual_cashflow = st.number_input("Annual Cash Flow ($)", min_value=0.0)
            
            if st.button("Calculate Payback Period"):
                payback = payback_calc(initial_investment, annual_cashflow)
                st.success(f"Payback Period: {round(payback, 2)} years")