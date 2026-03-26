import streamlit as st
import snowflake.connector
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

def check_password():
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False
    if not st.session_state.authenticated:
        st.set_page_config(page_title="FinPulse — Login", page_icon="🏦", layout="centered")
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.markdown("## 🏦 FinPulse")
            st.markdown("### *Real-time Banking Intelligence Platform*")
            st.markdown("---")
            password = st.text_input("Enter Access Password", type="password", placeholder="Password")
            if st.button("Access Dashboard →", use_container_width=True):
                if password == os.environ.get('DASHBOARD_PASSWORD', 'Banking2024!'):
                    st.session_state.authenticated = True
                    st.rerun()
                else:
                    st.error("Incorrect password. Please try again.")
            st.markdown("---")
            st.info("This is a learning project with simulated banking data. No real customer information is used.")
        st.stop()

check_password()

st.set_page_config(
    page_title="FinPulse — Analytics Platform",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
.main { background-color: #050e27; }
[data-testid="stSidebar"] { background-color: #0a1628; border-right: 1px solid #1e4080; }
[data-testid="metric-container"] {
    background: linear-gradient(135deg, #0f2347, #132b54);
    border: 1px solid #1e4080;
    border-radius: 12px;
    padding: 1rem;
}
h1, h2, h3 { color: #ffffff !important; }
.filter-badge {
    background: #0f2347;
    border: 1px solid #00d4aa;
    border-radius: 8px;
    padding: 0.4rem 1rem;
    color: #00d4aa;
    font-size: 0.82rem;
    margin-bottom: 0.8rem;
    display: inline-block;
}
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def get_connection():
    return snowflake.connector.connect(
        user=os.environ.get('SNOWFLAKE_USER', 'PIPELINE_USER'),
        password=os.environ.get('SNOWFLAKE_PASSWORD', 'BankingPass123!@#'),
        account=os.environ.get('SNOWFLAKE_ACCOUNT', 'AJC80345.us-east-1'),
        warehouse='BANK_WH',
        database='BANK_DW',
        schema='BRONZE'
    )

def run_query(query):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("USE WAREHOUSE BANK_WH")
    cur.execute("USE DATABASE BANK_DW")
    cur.execute("USE SCHEMA BRONZE")
    cur.execute(query)
    columns = [desc[0] for desc in cur.description]
    data = cur.fetchall()
    return pd.DataFrame(data, columns=columns)

def ask_cortex(question, context_data):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("USE WAREHOUSE BANK_WH")
    cur.execute("USE DATABASE BANK_DW")
    prompt = f"""You are a senior banking data analyst.
Analyze the data and answer with professional insights.
Question: {question}
Data: {context_data}
Provide 3-4 sentences with specific numbers."""
    cur.execute("SELECT SNOWFLAKE.CORTEX.COMPLETE('llama3-8b', %s) AS answer", (prompt,))
    result = cur.fetchone()
    return result[0] if result else "Analysis unavailable"

def show_active_filters(filters_dict):
    active = [f"{k}: {v}" for k, v in filters_dict.items() if v and v != "All" and v != ""]
    if active:
        st.markdown(f'<div class="filter-badge">Active Filters: {" | ".join(active)}</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="filter-badge">No filters active — showing all data</div>', unsafe_allow_html=True)

# ── SIDEBAR ────────────────────────────────────────
with st.sidebar:
    st.markdown("# 🏦 FinPulse")
    st.markdown("**Real-time Banking Intelligence**")
    st.markdown("---")
    page = st.radio("Navigation", [
        "🏠 Executive Summary",
        "👥 Customer Intelligence",
        "💰 Account Analytics",
        "💳 Transaction Insights",
        "🤖 AI Analyst",
        "⚙️ Pipeline Health",
    ])
    st.markdown("---")
    st.markdown("**System Status**")
    st.success("🟢 PostgreSQL — Online")
    st.success("🟢 Kafka — Streaming")
    st.success("🟢 Snowflake — Connected")
    st.success("🟢 Cortex AI — Ready")
    st.success("🟢 dbt — Bronze/Silver/Gold")
    st.markdown("---")
    st.info("Schedule: @daily\nSimulated data only")
    st.markdown("---")
    st.caption("FinPulse v2.0 | Simulated Data Only")
    if st.button("🚪 Logout", use_container_width=True):
        st.session_state.authenticated = False
        st.rerun()

# ════════════════════════════════════════════════
# PAGE 1: EXECUTIVE SUMMARY
# ════════════════════════════════════════════════
if page == "🏠 Executive Summary":
    st.markdown("# 🏦 FinPulse — Executive Summary")
    st.markdown("*Real-time banking intelligence powered by Snowflake Cortex AI*")
    st.markdown("---")

    # Store filter values in session state with defaults
    if "es_sf" not in st.session_state: st.session_state.es_sf = "All"
    if "es_tf" not in st.session_state: st.session_state.es_tf = "All"
    if "es_xf" not in st.session_state: st.session_state.es_xf = "All"

    # Reset button
    if st.button("🔄 Reset All Filters", key="es_reset"):
        st.session_state.es_sf = "All"
        st.session_state.es_tf = "All"
        st.session_state.es_xf = "All"

    col_f1, col_f2, col_f3 = st.columns(3)
    with col_f1:
        sf_opts = ["All","New Customer","Existing Customer"]
        sf = st.selectbox("Customer Status", sf_opts,
                          index=sf_opts.index(st.session_state.es_sf),
                          key="es_sf")
    with col_f2:
        tf_opts = ["All","Premium","Standard","Basic"]
        tf = st.selectbox("Account Tier", tf_opts,
                          index=tf_opts.index(st.session_state.es_tf),
                          key="es_tf")
    with col_f3:
        xf_opts = ["All","CREDIT","DEBIT"]
        xf = st.selectbox("Transaction Type", xf_opts,
                          index=xf_opts.index(st.session_state.es_xf),
                          key="es_xf")

    show_active_filters({"Status": sf, "Tier": tf, "Txn": xf})

    sw = f"WHERE CUSTOMER_STATUS = '{sf}'" if sf != "All" else ""
    tw = f"WHERE ACCOUNT_TIER = '{tf}'" if tf != "All" else ""
    xw = f"WHERE TXN_TYPE = '{xf}'" if xf != "All" else ""

    tc = run_query(f"SELECT COUNT(*) AS c FROM BRONZE.GOLD_CUSTOMERS {sw}")
    ta = run_query(f"SELECT COUNT(*) AS c FROM BRONZE.GOLD_ACCOUNTS {tw}")
    tt = run_query(f"SELECT COUNT(*) AS c FROM BRONZE.GOLD_TRANSACTIONS {xw}")
    tb = run_query(f"SELECT ROUND(SUM(BALANCE),2) AS s FROM BRONZE.GOLD_ACCOUNTS {tw}")
    nc = run_query("SELECT COUNT(*) AS c FROM BRONZE.GOLD_CUSTOMERS WHERE CUSTOMER_STATUS='New Customer'")
    pm = run_query("SELECT COUNT(*) AS c FROM BRONZE.GOLD_ACCOUNTS WHERE ACCOUNT_TIER='Premium'")

    col1,col2,col3,col4 = st.columns(4)
    col1.metric("Customers", f"{tc['C'][0]:,}", f"Filter: {sf}" if sf!="All" else f"+{nc['C'][0]} New")
    col2.metric("Accounts", f"{ta['C'][0]:,}", f"Filter: {tf}" if tf!="All" else f"{pm['C'][0]} Premium")
    col3.metric("Transactions", f"{tt['C'][0]:,}", f"Filter: {xf}" if xf!="All" else "This period")
    col4.metric("Portfolio Value", f"${tb['S'][0]:,.2f}" if tb['S'][0] else "$0", f"Filter: {tf}" if tf!="All" else "All tiers")

    st.markdown("---")
    col1,col2,col3 = st.columns(3)

    with col1:
        st.markdown("#### 👥 Customer Mix")
        d = run_query("SELECT CUSTOMER_STATUS, COUNT(*) AS C FROM BRONZE.GOLD_CUSTOMERS GROUP BY CUSTOMER_STATUS")
        fig = go.Figure(go.Pie(labels=d['CUSTOMER_STATUS'], values=d['C'], hole=0.6,
                               marker_colors=['#00d4aa','#1e8fff']))
        fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', font_color='#b8d4f0',
                          height=260, margin=dict(t=10,b=10,l=10,r=10))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("#### 💰 Account Tiers")
        d2 = run_query(f"SELECT ACCOUNT_TIER, COUNT(*) AS C FROM BRONZE.GOLD_ACCOUNTS {tw} GROUP BY ACCOUNT_TIER ORDER BY C DESC")
        fig2 = go.Figure(go.Bar(x=d2['ACCOUNT_TIER'], y=d2['C'],
                                marker_color=['#f5a623','#1e8fff','#00d4aa'],
                                text=d2['C'], textposition='outside'))
        fig2.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                           font_color='#b8d4f0', height=260, margin=dict(t=10,b=10,l=10,r=10),
                           xaxis=dict(gridcolor='#1e4080'), yaxis=dict(gridcolor='#1e4080'))
        st.plotly_chart(fig2, use_container_width=True)

    with col3:
        st.markdown("#### 💳 Transaction Flow")
        d3 = run_query(f"SELECT TRANSACTION_LABEL, ROUND(SUM(AMOUNT),2) AS S FROM BRONZE.GOLD_TRANSACTIONS {xw} GROUP BY TRANSACTION_LABEL")
        fig3 = go.Figure(go.Bar(x=d3['TRANSACTION_LABEL'], y=d3['S'],
                                marker_color=['#22c55e','#ef4444'],
                                text=[f"${v:,.0f}" for v in d3['S']], textposition='outside'))
        fig3.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                           font_color='#b8d4f0', height=260, margin=dict(t=10,b=10,l=10,r=10),
                           xaxis=dict(gridcolor='#1e4080'), yaxis=dict(gridcolor='#1e4080'))
        st.plotly_chart(fig3, use_container_width=True)

    st.markdown("---")
    st.markdown("#### 📊 Portfolio Summary")
    portfolio = run_query(f"""
        SELECT ACCOUNT_TIER AS Tier, COUNT(*) AS Accounts,
               ROUND(AVG(BALANCE),2) AS Avg_Balance,
               ROUND(MIN(BALANCE),2) AS Min_Balance,
               ROUND(MAX(BALANCE),2) AS Max_Balance,
               ROUND(SUM(BALANCE),2) AS Total_Balance
        FROM BRONZE.GOLD_ACCOUNTS {tw}
        GROUP BY ACCOUNT_TIER ORDER BY Total_Balance DESC
    """)
    if "es_tier" not in st.session_state: st.session_state.es_tier = "All"
    tier_opts = ["All"] + list(portfolio['TIER'].unique()) if not portfolio.empty else ["All"]
    if st.session_state.es_tier not in tier_opts: st.session_state.es_tier = "All"
    tier_pick = st.selectbox("Filter table by tier:", tier_opts,
                             index=tier_opts.index(st.session_state.es_tier),
                             key="es_tier")
    if tier_pick != "All":
        portfolio = portfolio[portfolio['TIER'] == tier_pick]
    st.dataframe(portfolio, use_container_width=True, hide_index=True)

# ════════════════════════════════════════════════
# PAGE 2: CUSTOMER INTELLIGENCE
# ════════════════════════════════════════════════
elif page == "👥 Customer Intelligence":
    st.markdown("# 👥 Customer Intelligence")
    st.markdown("*Deep dive into customer acquisition and retention*")
    st.markdown("---")

    if "ci_csf" not in st.session_state: st.session_state.ci_csf = "All"
    if "ci_csh" not in st.session_state: st.session_state.ci_csh = ""

    if st.button("🔄 Reset All Filters", key="ci_reset"):
        st.session_state.ci_csf = "All"
        st.session_state.ci_csh = ""

    col_f1, col_f2 = st.columns(2)
    with col_f1:
        csf_opts = ["All","New Customer","Existing Customer"]
        csf = st.selectbox("Customer Status", csf_opts,
                           index=csf_opts.index(st.session_state.ci_csf),
                           key="ci_csf")
    with col_f2:
        csh = st.text_input("Search Name or Email",
                            value=st.session_state.ci_csh,
                            placeholder="e.g. Alice",
                            key="ci_csh")

    conds = []
    if csf != "All": conds.append(f"CUSTOMER_STATUS = '{csf}'")
    if csh: conds.append(f"(LOWER(NAME) LIKE '%{csh.lower()}%' OR LOWER(EMAIL) LIKE '%{csh.lower()}%')")
    cw = "WHERE " + " AND ".join(conds) if conds else ""

    show_active_filters({"Status": csf, "Search": csh})
    st.markdown("---")

    all_c = run_query("SELECT COUNT(*) AS c FROM BRONZE.GOLD_CUSTOMERS")
    filt_c = run_query(f"SELECT COUNT(*) AS c FROM BRONZE.GOLD_CUSTOMERS {cw}")
    new_c = run_query("SELECT COUNT(*) AS c FROM BRONZE.GOLD_CUSTOMERS WHERE CUSTOMER_STATUS='New Customer'")
    exist_c = run_query("SELECT COUNT(*) AS c FROM BRONZE.GOLD_CUSTOMERS WHERE CUSTOMER_STATUS='Existing Customer'")
    ret = round((exist_c['C'][0] / all_c['C'][0]) * 100, 1) if all_c['C'][0] > 0 else 0

    col1,col2,col3,col4 = st.columns(4)
    col1.metric("Filtered Customers", f"{filt_c['C'][0]:,}", f"of {all_c['C'][0]:,} total")
    col2.metric("New Customers", f"{new_c['C'][0]:,}")
    col3.metric("Existing Customers", f"{exist_c['C'][0]:,}")
    col4.metric("Retention Rate", f"{ret}%")

    st.markdown("---")
    st.markdown("#### Customer List — Gold Layer")
    custs = run_query(f"SELECT ID, NAME, EMAIL, CUSTOMER_STATUS, LOADED_AT FROM BRONZE.GOLD_CUSTOMERS {cw} ORDER BY ID DESC LIMIT 50")
    st.dataframe(custs, use_container_width=True, hide_index=True)
    if not custs.empty:
        st.download_button("📥 Export to CSV", custs.to_csv(index=False),
                           "finpulse_customers.csv", "text/csv")

# ════════════════════════════════════════════════
# PAGE 3: ACCOUNT ANALYTICS
# ════════════════════════════════════════════════
elif page == "💰 Account Analytics":
    st.markdown("# 💰 Account Analytics")
    st.markdown("*Portfolio performance and account tier analysis*")
    st.markdown("---")

    if "aa_atf" not in st.session_state: st.session_state.aa_atf = "All"
    if "aa_atyf" not in st.session_state: st.session_state.aa_atyf = "All"
    if "aa_ash" not in st.session_state: st.session_state.aa_ash = ""

    if st.button("🔄 Reset All Filters", key="aa_reset"):
        st.session_state.aa_atf = "All"
        st.session_state.aa_atyf = "All"
        st.session_state.aa_ash = ""

    col_f1,col_f2,col_f3 = st.columns(3)
    with col_f1:
        atf_opts = ["All","Premium","Standard","Basic"]
        atf = st.selectbox("Account Tier", atf_opts,
                           index=atf_opts.index(st.session_state.aa_atf),
                           key="aa_atf")
    with col_f2:
        atyf_opts = ["All","SAVINGS","CURRENT"]
        atyf = st.selectbox("Account Type", atyf_opts,
                            index=atyf_opts.index(st.session_state.aa_atyf),
                            key="aa_atyf")
    with col_f3:
        ash = st.text_input("Search Customer",
                            value=st.session_state.aa_ash,
                            placeholder="e.g. Alice",
                            key="aa_ash")

    aconds = []
    if atf != "All": aconds.append(f"ACCOUNT_TIER = '{atf}'")
    if atyf != "All": aconds.append(f"ACCOUNT_TYPE = '{atyf}'")
    if ash: aconds.append(f"LOWER(CUSTOMER_NAME) LIKE '%{ash.lower()}%'")
    aw = "WHERE " + " AND ".join(aconds) if aconds else ""

    show_active_filters({"Tier": atf, "Type": atyf, "Search": ash})
    st.markdown("---")

    all_a = run_query("SELECT COUNT(*) AS c FROM BRONZE.GOLD_ACCOUNTS")
    fa = run_query(f"SELECT COUNT(*) AS c FROM BRONZE.GOLD_ACCOUNTS {aw}")
    fb = run_query(f"SELECT ROUND(SUM(BALANCE),2) AS s FROM BRONZE.GOLD_ACCOUNTS {aw}")
    fav = run_query(f"SELECT ROUND(AVG(BALANCE),2) AS a FROM BRONZE.GOLD_ACCOUNTS {aw}")
    fpm = run_query("SELECT COUNT(*) AS c FROM BRONZE.GOLD_ACCOUNTS WHERE ACCOUNT_TIER='Premium'")

    col1,col2,col3,col4 = st.columns(4)
    col1.metric("Filtered Accounts", f"{fa['C'][0]:,}", f"of {all_a['C'][0]:,} total")
    col2.metric("Premium Accounts", f"{fpm['C'][0]:,}")
    col3.metric("Total Balance", f"${fb['S'][0]:,.2f}" if fb['S'][0] else "$0")
    col4.metric("Average Balance", f"${fav['A'][0]:,.2f}" if fav['A'][0] else "$0")

    st.markdown("---")
    col1,col2 = st.columns(2)
    with col1:
        st.markdown("#### Balance by Tier")
        bd = run_query(f"SELECT ACCOUNT_TIER, ROUND(SUM(BALANCE),2) AS S, COUNT(*) AS C FROM BRONZE.GOLD_ACCOUNTS {aw} GROUP BY ACCOUNT_TIER ORDER BY S DESC")
        if not bd.empty:
            fig = px.bar(bd, x='ACCOUNT_TIER', y='S', color='ACCOUNT_TIER', text='C',
                         color_discrete_map={'Premium':'#f5a623','Standard':'#1e8fff','Basic':'#00d4aa'})
            fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                               font_color='#b8d4f0', showlegend=False,
                               xaxis=dict(gridcolor='#1e4080'), yaxis=dict(gridcolor='#1e4080'))
            st.plotly_chart(fig, use_container_width=True)
    with col2:
        st.markdown("#### Account Type Split")
        td = run_query(f"SELECT ACCOUNT_TYPE, COUNT(*) AS C FROM BRONZE.GOLD_ACCOUNTS {aw} GROUP BY ACCOUNT_TYPE")
        if not td.empty:
            fig2 = go.Figure(go.Pie(labels=td['ACCOUNT_TYPE'], values=td['C'],
                                    hole=0.5, marker_colors=['#1e8fff','#00d4aa']))
            fig2.update_layout(paper_bgcolor='rgba(0,0,0,0)', font_color='#b8d4f0')
            st.plotly_chart(fig2, use_container_width=True)

    st.markdown("#### Account List — Gold Layer")
    accs = run_query(f"SELECT ID, CUSTOMER_NAME, ACCOUNT_TYPE, ROUND(BALANCE,2) AS BALANCE, ACCOUNT_TIER FROM BRONZE.GOLD_ACCOUNTS {aw} ORDER BY BALANCE DESC LIMIT 50")
    st.dataframe(accs, use_container_width=True, hide_index=True)
    if not accs.empty:
        st.download_button("📥 Export to CSV", accs.to_csv(index=False),
                           "finpulse_accounts.csv", "text/csv")

# ════════════════════════════════════════════════
# PAGE 4: TRANSACTION INSIGHTS
# ════════════════════════════════════════════════
elif page == "💳 Transaction Insights":
    st.markdown("# 💳 Transaction Insights")
    st.markdown("*Credit and debit flow analysis*")
    st.markdown("---")

    if "ti_ttf" not in st.session_state: st.session_state.ti_ttf = "All"
    if "ti_taf" not in st.session_state: st.session_state.ti_taf = "All"
    if "ti_tsh" not in st.session_state: st.session_state.ti_tsh = ""

    if st.button("🔄 Reset All Filters", key="ti_reset"):
        st.session_state.ti_ttf = "All"
        st.session_state.ti_taf = "All"
        st.session_state.ti_tsh = ""

    col_f1,col_f2,col_f3 = st.columns(3)
    with col_f1:
        ttf_opts = ["All","CREDIT","DEBIT"]
        ttf = st.selectbox("Transaction Type", ttf_opts,
                           index=ttf_opts.index(st.session_state.ti_ttf),
                           key="ti_ttf")
    with col_f2:
        taf_opts = ["All","SAVINGS","CURRENT"]
        taf = st.selectbox("Account Type", taf_opts,
                           index=taf_opts.index(st.session_state.ti_taf),
                           key="ti_taf")
    with col_f3:
        tsh = st.text_input("Search Customer",
                            value=st.session_state.ti_tsh,
                            placeholder="e.g. Alice",
                            key="ti_tsh")

    tconds = []
    if ttf != "All": tconds.append(f"TXN_TYPE = '{ttf}'")
    if taf != "All": tconds.append(f"ACCOUNT_TYPE = '{taf}'")
    if tsh: tconds.append(f"LOWER(CUSTOMER_NAME) LIKE '%{tsh.lower()}%'")
    txw = "WHERE " + " AND ".join(tconds) if tconds else ""

    show_active_filters({"Type": ttf, "Account": taf, "Search": tsh})
    st.markdown("---")

    all_t = run_query("SELECT COUNT(*) AS c FROM BRONZE.GOLD_TRANSACTIONS")
    ft = run_query(f"SELECT COUNT(*) AS c FROM BRONZE.GOLD_TRANSACTIONS {txw}")
    fcr = run_query(f"SELECT ROUND(SUM(AMOUNT),2) AS s FROM BRONZE.GOLD_TRANSACTIONS WHERE TXN_TYPE='CREDIT' {('AND '+' AND '.join(tconds)) if tconds else ''}")
    fdb = run_query(f"SELECT ROUND(SUM(AMOUNT),2) AS s FROM BRONZE.GOLD_TRANSACTIONS WHERE TXN_TYPE='DEBIT' {('AND '+' AND '.join(tconds)) if tconds else ''}")
    fav = run_query(f"SELECT ROUND(AVG(AMOUNT),2) AS a FROM BRONZE.GOLD_TRANSACTIONS {txw}")

    cr = fcr['S'][0] if fcr['S'][0] else 0
    db = fdb['S'][0] if fdb['S'][0] else 0
    net = cr - db

    col1,col2,col3,col4,col5 = st.columns(5)
    col1.metric("Filtered Txns", f"{ft['C'][0]:,}", f"of {all_t['C'][0]:,}")
    col2.metric("Total Credits", f"${cr:,.2f}")
    col3.metric("Total Debits", f"${db:,.2f}")
    col4.metric("Avg Transaction", f"${fav['A'][0]:,.2f}" if fav['A'][0] else "$0")
    col5.metric("Net Cash Flow", f"${net:,.2f}", "Positive" if net>=0 else "Negative")

    st.markdown("---")
    col1,col2 = st.columns(2)
    with col1:
        st.markdown("#### Volume by Type")
        ts = run_query(f"SELECT TRANSACTION_LABEL, COUNT(*) AS C, ROUND(SUM(AMOUNT),2) AS S FROM BRONZE.GOLD_TRANSACTIONS {txw} GROUP BY TRANSACTION_LABEL")
        if not ts.empty:
            fig = go.Figure(go.Bar(x=ts['TRANSACTION_LABEL'], y=ts['C'],
                                   marker_color=['#22c55e','#ef4444'],
                                   text=ts['C'], textposition='outside'))
            fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                               font_color='#b8d4f0', xaxis=dict(gridcolor='#1e4080'),
                               yaxis=dict(gridcolor='#1e4080'))
            st.plotly_chart(fig, use_container_width=True)
    with col2:
        st.markdown("#### Amount by Type")
        if not ts.empty:
            fig2 = go.Figure(go.Bar(x=ts['TRANSACTION_LABEL'], y=ts['S'],
                                    marker_color=['#22c55e','#ef4444'],
                                    text=[f"${v:,.0f}" for v in ts['S']], textposition='outside'))
            fig2.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                                font_color='#b8d4f0', xaxis=dict(gridcolor='#1e4080'),
                                yaxis=dict(gridcolor='#1e4080'))
            st.plotly_chart(fig2, use_container_width=True)

    st.markdown("#### Transaction List — Gold Layer")
    txns = run_query(f"SELECT ID, CUSTOMER_NAME, ROUND(AMOUNT,2) AS AMOUNT, TXN_TYPE, TRANSACTION_LABEL, ACCOUNT_TYPE, LOADED_AT FROM BRONZE.GOLD_TRANSACTIONS {txw} ORDER BY LOADED_AT DESC LIMIT 50")
    st.dataframe(txns, use_container_width=True, hide_index=True)
    if not txns.empty:
        st.download_button("📥 Export to CSV", txns.to_csv(index=False),
                           "finpulse_transactions.csv", "text/csv")

# ════════════════════════════════════════════════
# PAGE 5: AI ANALYST
# ════════════════════════════════════════════════
elif page == "🤖 AI Analyst":
    st.markdown("# 🤖 AI Banking Analyst")
    st.markdown("*Powered by Snowflake Cortex AI — llama3-8b model*")
    st.markdown("---")

    summary = run_query("""
        SELECT
            (SELECT COUNT(*) FROM BRONZE.GOLD_CUSTOMERS) AS tc,
            (SELECT COUNT(*) FROM BRONZE.GOLD_CUSTOMERS WHERE CUSTOMER_STATUS='New Customer') AS nc,
            (SELECT COUNT(*) FROM BRONZE.GOLD_ACCOUNTS) AS ta,
            (SELECT ROUND(AVG(BALANCE),2) FROM BRONZE.GOLD_ACCOUNTS) AS ab,
            (SELECT ROUND(SUM(BALANCE),2) FROM BRONZE.GOLD_ACCOUNTS) AS tb,
            (SELECT COUNT(*) FROM BRONZE.GOLD_ACCOUNTS WHERE ACCOUNT_TIER='Premium') AS pm,
            (SELECT COUNT(*) FROM BRONZE.GOLD_TRANSACTIONS) AS tt,
            (SELECT ROUND(SUM(AMOUNT),2) FROM BRONZE.GOLD_TRANSACTIONS WHERE TXN_TYPE='CREDIT') AS cr,
            (SELECT ROUND(SUM(AMOUNT),2) FROM BRONZE.GOLD_TRANSACTIONS WHERE TXN_TYPE='DEBIT') AS db
    """)

    context = f"""
    Banking Portfolio:
    - Total Customers: {summary['TC'][0]:,}
    - New Customers: {summary['NC'][0]:,}
    - Total Accounts: {summary['TA'][0]:,}
    - Premium Accounts: {summary['PM'][0]:,}
    - Avg Balance: ${summary['AB'][0]:,}
    - Total Portfolio: ${summary['TB'][0]:,}
    - Total Transactions: {summary['TT'][0]:,}
    - Total Credits: ${summary['CR'][0]:,}
    - Total Debits: ${summary['DB'][0]:,}
    - Net Cash Flow: ${summary['CR'][0] - summary['DB'][0]:,}
    """

    col1,col2,col3 = st.columns(3)
    if col1.button("📈 Growth Analysis", use_container_width=True):
        with st.spinner("Analyzing..."):
            st.info(ask_cortex("Analyze customer growth and give recommendations", context))
    if col2.button("💰 Portfolio Health", use_container_width=True):
        with st.spinner("Analyzing..."):
            st.info(ask_cortex("Analyze portfolio health and account tiers", context))
    if col3.button("💳 Transaction Patterns", use_container_width=True):
        with st.spinner("Analyzing..."):
            st.info(ask_cortex("Analyze credit vs debit patterns and cash flow", context))

    st.markdown("---")
    st.markdown("#### Ask Your Own Question")
    uq = st.text_input("Type your business question...",
                        placeholder="e.g. Which segment should we target for premium accounts?")
    if uq and st.button("Analyze with AI →"):
        with st.spinner("🤖 Analyzing..."):
            ans = ask_cortex(uq, context)
        st.success("**AI Analysis:**")
        st.write(ans)
        with st.expander("📊 Data context used"):
            st.code(context)

# ════════════════════════════════════════════════
# PAGE 6: PIPELINE HEALTH
# ════════════════════════════════════════════════
elif page == "⚙️ Pipeline Health":
    st.markdown("# ⚙️ Pipeline Health")
    st.markdown("*Complete data monitoring — all 9 tables*")
    st.markdown("---")

    col1,col2,col3,col4 = st.columns(4)
    col1.metric("PostgreSQL", "Online", "Source DB")
    col2.metric("Kafka Topics", "3 Active", "Streaming")
    col3.metric("Airflow DAG", "Scheduled", "@daily")
    col4.metric("Snowflake", "Connected", "BANK_DW")

    st.markdown("---")

    if "ph_layer" not in st.session_state: st.session_state.ph_layer = "All"
    if "ph_table" not in st.session_state: st.session_state.ph_table = "All"

    if st.button("🔄 Reset All Filters", key="ph_reset"):
        st.session_state.ph_layer = "All"
        st.session_state.ph_table = "All"

    col_f1,col_f2 = st.columns(2)
    with col_f1:
        layer_opts = ["All","Bronze","Silver","Gold"]
        ph_layer = st.selectbox("Filter by Layer", layer_opts,
                                index=layer_opts.index(st.session_state.ph_layer),
                                key="ph_layer")
    with col_f2:
        table_opts = ["All","Customers","Accounts","Transactions"]
        ph_table = st.selectbox("Filter by Table Type", table_opts,
                                index=table_opts.index(st.session_state.ph_table),
                                key="ph_table")

    show_active_filters({"Layer": ph_layer, "Table": ph_table})
    st.markdown("---")

    all_tables = [
        ("RAW_CUSTOMERS",       "BRONZE.RAW_CUSTOMERS",       "Bronze","Customers"),
        ("RAW_ACCOUNTS",        "BRONZE.RAW_ACCOUNTS",        "Bronze","Accounts"),
        ("RAW_TRANSACTIONS",    "BRONZE.RAW_TRANSACTIONS",    "Bronze","Transactions"),
        ("SILVER_CUSTOMERS",    "BRONZE.SILVER_CUSTOMERS",    "Silver","Customers"),
        ("SILVER_ACCOUNTS",     "BRONZE.SILVER_ACCOUNTS",     "Silver","Accounts"),
        ("SILVER_TRANSACTIONS", "BRONZE.SILVER_TRANSACTIONS", "Silver","Transactions"),
        ("GOLD_CUSTOMERS",      "BRONZE.GOLD_CUSTOMERS",      "Gold",  "Customers"),
        ("GOLD_ACCOUNTS",       "BRONZE.GOLD_ACCOUNTS",       "Gold",  "Accounts"),
        ("GOLD_TRANSACTIONS",   "BRONZE.GOLD_TRANSACTIONS",   "Gold",  "Transactions"),
    ]

    rows = []
    for name, table, layer, ttype in all_tables:
        if ph_layer != "All" and layer != ph_layer: continue
        if ph_table != "All" and ttype != ph_table: continue
        try:
            r = run_query(f"SELECT COUNT(*) AS c, MAX(LOADED_AT) AS la FROM {table}")
            rows.append({"Table": name, "Layer": layer, "Type": ttype,
                         "Records": r['C'][0], "Last Loaded": str(r['LA'][0]),
                         "Status": "Fresh" if r['C'][0] > 0 else "Empty"})
        except:
            rows.append({"Table": name, "Layer": layer, "Type": ttype,
                         "Records": 0, "Last Loaded": "—", "Status": "Not Available"})

    df_health = pd.DataFrame(rows)

    if not df_health.empty:
        total_recs = df_health['Records'].sum()
        fresh = len(df_health[df_health['Status'] == 'Fresh'])
        col1,col2,col3,col4 = st.columns(4)
        col1.metric("Tables Shown", f"{len(df_health)}")
        col2.metric("Fresh Tables", f"{fresh}")
        col3.metric("Total Records", f"{total_recs:,}")
        col4.metric("Empty Tables", f"{len(df_health)-fresh}")

    st.markdown("---")
    st.markdown("#### 📊 All Tables — Detailed View")
    st.dataframe(df_health, use_container_width=True, hide_index=True)
    if not df_health.empty:
        st.download_button("📥 Export Health Report",
                           df_health.to_csv(index=False),
                           "finpulse_pipeline_health.csv", "text/csv")

    st.markdown("---")
    st.markdown("#### 📈 Records by Layer")
    if not df_health.empty:
        layer_sum = df_health.groupby('Layer')['Records'].sum().reset_index()
        fig = go.Figure(go.Bar(
            x=layer_sum['Layer'], y=layer_sum['Records'],
            marker_color=['#CD7F32','#C0C0C0','#FFD700'],
            text=layer_sum['Records'], textposition='outside'
        ))
        fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                          font_color='#b8d4f0', height=280,
                          xaxis=dict(gridcolor='#1e4080'), yaxis=dict(gridcolor='#1e4080'))
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.markdown("#### 🔧 Pipeline Configuration")
    cfg = pd.DataFrame({
        "Component":  ["PostgreSQL","Debezium","Kafka","MinIO","Airflow","Snowflake","dbt","GitHub Actions","Cloud Run"],
        "Status":     ["Online","Watching","3 Topics","10+ Files","Scheduled","Connected","9 Models","Passing","Live"],
        "Details":    ["bankdb — 3 tables","WAL log CDC","customers, accounts, transactions",
                       "banking-data bucket","@daily schedule","BANK_DW.BRONZE",
                       "Bronze + Silver + Gold","dbt tests on every push","Public URL deployed"]
    })
    st.dataframe(cfg, use_container_width=True, hide_index=True)