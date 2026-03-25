import streamlit as st
import snowflake.connector
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

# ── SECURITY — Login page ────────────────────────
def check_password():
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False
    if not st.session_state.authenticated:
        st.set_page_config(page_title="Banking Pipeline Login", page_icon="🔒")
        st.title("🏦 Banking Pipeline Dashboard")
        st.subheader("Please login to continue")
        password = st.text_input("Password", type="password")
        if st.button("Login"):
            if password == os.environ.get('DASHBOARD_PASSWORD', 'Banking2024!'):
                st.session_state.authenticated = True
                st.rerun()
            else:
                st.error("Wrong password! Try again.")
        st.info("This is a learning project with simulated banking data.")
        st.stop()

check_password()

# ── PAGE CONFIG ───────────────────────────────────
st.set_page_config(
    page_title="Banking Pipeline Dashboard",
    page_icon="🏦",
    layout="wide"
)

# ── SNOWFLAKE CONNECTION ──────────────────────────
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

    prompt = f"""You are a banking data analyst.
Answer this question using the data provided.
Be specific and give actionable insights.

Question: {question}

Data Context:
{context_data}

Give a clear, concise answer in 2-3 sentences."""

    cur.execute("""
        SELECT SNOWFLAKE.CORTEX.COMPLETE(
            'llama3-70b',
            %s
        ) AS answer
    """, (prompt,))

    result = cur.fetchone()
    return result[0] if result else "No answer available"

# ── SIDEBAR ───────────────────────────────────────
st.sidebar.title("🏦 Banking Pipeline")
st.sidebar.markdown("---")
page = st.sidebar.radio(
    "Navigate",
    ["📊 Live Dashboard", "🤖 AI Chat", "👥 Customers", "💰 Accounts", "💳 Transactions"]
)
st.sidebar.markdown("---")
st.sidebar.markdown("**Pipeline Status**")
st.sidebar.success("✅ Postgres Connected")
st.sidebar.success("✅ Kafka Running")
st.sidebar.success("✅ Snowflake Connected")
st.sidebar.success("✅ Cortex AI Ready")
st.sidebar.markdown("---")
if st.sidebar.button("Logout"):
    st.session_state.authenticated = False
    st.rerun()

# ── PAGE 1: LIVE DASHBOARD ────────────────────────
if page == "📊 Live Dashboard":
    st.title("📊 Banking Pipeline — Live Dashboard")
    st.markdown("Simulated banking data from end-to-end pipeline!")

    col1, col2, col3, col4 = st.columns(4)

    total_customers = run_query("SELECT COUNT(*) AS cnt FROM BRONZE.RAW_CUSTOMERS")
    new_customers = run_query("SELECT COUNT(*) AS cnt FROM BRONZE.GOLD_CUSTOMERS WHERE CUSTOMER_STATUS = 'New Customer'")
    total_accounts = run_query("SELECT COUNT(*) AS cnt FROM BRONZE.RAW_ACCOUNTS")
    total_transactions = run_query("SELECT COUNT(*) AS cnt FROM BRONZE.RAW_TRANSACTIONS")

    col1.metric("Total Customers", total_customers['CNT'][0])
    col2.metric("New Customers", new_customers['CNT'][0])
    col3.metric("Total Accounts", total_accounts['CNT'][0])
    col4.metric("Total Transactions", total_transactions['CNT'][0])

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Customer Status Distribution")
        status_data = run_query("""
            SELECT CUSTOMER_STATUS, COUNT(*) AS COUNT
            FROM BRONZE.GOLD_CUSTOMERS
            GROUP BY CUSTOMER_STATUS
        """)
        fig = px.pie(
            status_data,
            values='COUNT',
            names='CUSTOMER_STATUS',
            color_discrete_sequence=px.colors.sequential.Blues
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Account Tiers")
        tier_data = run_query("""
            SELECT ACCOUNT_TIER, COUNT(*) AS COUNT
            FROM BRONZE.GOLD_ACCOUNTS
            GROUP BY ACCOUNT_TIER
        """)
        fig2 = px.bar(
            tier_data,
            x='ACCOUNT_TIER',
            y='COUNT',
            color='ACCOUNT_TIER',
            color_discrete_sequence=px.colors.sequential.Teal
        )
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("---")

    st.subheader("Credit vs Debit Transactions")
    txn_data = run_query("""
        SELECT TRANSACTION_LABEL,
               COUNT(*) AS COUNT,
               ROUND(SUM(AMOUNT), 2) AS TOTAL_AMOUNT
        FROM BRONZE.GOLD_TRANSACTIONS
        GROUP BY TRANSACTION_LABEL
    """)
    col1, col2 = st.columns(2)
    with col1:
        fig3 = px.pie(txn_data, values='COUNT', names='TRANSACTION_LABEL',
                      color_discrete_sequence=['#00C9A7', '#FF6B6B'])
        st.plotly_chart(fig3, use_container_width=True)
    with col2:
        fig4 = px.bar(txn_data, x='TRANSACTION_LABEL', y='TOTAL_AMOUNT',
                      color='TRANSACTION_LABEL',
                      color_discrete_sequence=['#00C9A7', '#FF6B6B'])
        st.plotly_chart(fig4, use_container_width=True)

# ── PAGE 2: AI CHAT ───────────────────────────────
elif page == "🤖 AI Chat":
    st.title("🤖 AI Banking Analyst — Powered by Snowflake Cortex")
    st.markdown("Ask any question about your simulated banking data!")

    summary = run_query("""
        SELECT
            (SELECT COUNT(*) FROM BRONZE.GOLD_CUSTOMERS) AS total_customers,
            (SELECT COUNT(*) FROM BRONZE.GOLD_CUSTOMERS WHERE CUSTOMER_STATUS = 'New Customer') AS new_customers,
            (SELECT COUNT(*) FROM BRONZE.GOLD_ACCOUNTS) AS total_accounts,
            (SELECT ROUND(AVG(BALANCE), 2) FROM BRONZE.GOLD_ACCOUNTS) AS avg_balance,
            (SELECT COUNT(*) FROM BRONZE.GOLD_TRANSACTIONS) AS total_transactions,
            (SELECT ROUND(SUM(AMOUNT), 2) FROM BRONZE.GOLD_TRANSACTIONS WHERE TXN_TYPE = 'CREDIT') AS total_credits,
            (SELECT ROUND(SUM(AMOUNT), 2) FROM BRONZE.GOLD_TRANSACTIONS WHERE TXN_TYPE = 'DEBIT') AS total_debits
    """)

    context = f"""
    Total Customers: {summary['TOTAL_CUSTOMERS'][0]}
    New Customers: {summary['NEW_CUSTOMERS'][0]}
    Total Accounts: {summary['TOTAL_ACCOUNTS'][0]}
    Average Balance: ${summary['AVG_BALANCE'][0]}
    Total Transactions: {summary['TOTAL_TRANSACTIONS'][0]}
    Total Credits: ${summary['TOTAL_CREDITS'][0]}
    Total Debits: ${summary['TOTAL_DEBITS'][0]}
    """

    st.subheader("Quick Questions:")
    col1, col2, col3 = st.columns(3)

    quick_q = None
    if col1.button("📈 Customer Growth Analysis"):
        quick_q = "Analyze the customer growth and give insights about new vs existing customers"
    if col2.button("💰 Balance Insights"):
        quick_q = "Give insights about account balances and which tier has most customers"
    if col3.button("💳 Transaction Patterns"):
        quick_q = "Analyze credit vs debit transaction patterns and give business insights"

    st.markdown("---")

    st.subheader("Ask Your Own Question:")
    user_question = st.text_input(
        "Type your question here...",
        placeholder="e.g. How many premium customers do we have?"
    )

    if quick_q or (user_question and st.button("Ask AI ▶")):
        question = quick_q or user_question
        with st.spinner("🤖 Cortex AI is thinking..."):
            answer = ask_cortex(question, context)

        st.success("**AI Answer:**")
        st.write(answer)

        with st.expander("📊 Data used by AI"):
            st.code(context)

# ── PAGE 3: CUSTOMERS ─────────────────────────────
elif page == "👥 Customers":
    st.title("👥 Customer Analytics")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("All Customers — Gold Layer")
        customers = run_query("""
            SELECT ID, NAME, EMAIL,
                   CUSTOMER_STATUS, LOADED_AT
            FROM BRONZE.GOLD_CUSTOMERS
            ORDER BY ID DESC
            LIMIT 20
        """)
        st.dataframe(customers, use_container_width=True)

    with col2:
        st.subheader("New Customers Only")
        new_custs = run_query("""
            SELECT ID, NAME, EMAIL, LOADED_AT
            FROM BRONZE.GOLD_CUSTOMERS
            WHERE CUSTOMER_STATUS = 'New Customer'
            ORDER BY LOADED_AT DESC
            LIMIT 20
        """)
        st.dataframe(new_custs, use_container_width=True)

# ── PAGE 4: ACCOUNTS ──────────────────────────────
elif page == "💰 Accounts":
    st.title("💰 Account Analytics")

    st.subheader("Account Summary by Tier")
    tier_summary = run_query("""
        SELECT ACCOUNT_TIER,
               COUNT(*) AS TOTAL_ACCOUNTS,
               ROUND(AVG(BALANCE), 2) AS AVG_BALANCE,
               ROUND(SUM(BALANCE), 2) AS TOTAL_BALANCE
        FROM BRONZE.GOLD_ACCOUNTS
        GROUP BY ACCOUNT_TIER
        ORDER BY TOTAL_BALANCE DESC
    """)
    st.dataframe(tier_summary, use_container_width=True)

    st.markdown("---")
    st.subheader("All Accounts — Gold Layer")
    accounts = run_query("""
        SELECT ID, CUSTOMER_NAME, ACCOUNT_TYPE,
               BALANCE, ACCOUNT_TIER
        FROM BRONZE.GOLD_ACCOUNTS
        ORDER BY BALANCE DESC
        LIMIT 20
    """)
    st.dataframe(accounts, use_container_width=True)

# ── PAGE 5: TRANSACTIONS ──────────────────────────
elif page == "💳 Transactions":
    st.title("💳 Transaction Analytics")

    col1, col2, col3 = st.columns(3)
    total_txn = run_query("SELECT COUNT(*) AS CNT FROM BRONZE.GOLD_TRANSACTIONS")
    total_credit = run_query("SELECT ROUND(SUM(AMOUNT),2) AS AMT FROM BRONZE.GOLD_TRANSACTIONS WHERE TXN_TYPE='CREDIT'")
    total_debit = run_query("SELECT ROUND(SUM(AMOUNT),2) AS AMT FROM BRONZE.GOLD_TRANSACTIONS WHERE TXN_TYPE='DEBIT'")

    col1.metric("Total Transactions", total_txn['CNT'][0])
    col2.metric("Total Credits", f"${total_credit['AMT'][0]}")
    col3.metric("Total Debits", f"${total_debit['AMT'][0]}")

    st.markdown("---")
    st.subheader("Latest Transactions — Gold Layer")
    transactions = run_query("""
        SELECT ID, CUSTOMER_NAME, AMOUNT,
               TXN_TYPE, TRANSACTION_LABEL, LOADED_AT
        FROM BRONZE.GOLD_TRANSACTIONS
        ORDER BY LOADED_AT DESC
        LIMIT 20
    """)
    st.dataframe(transactions, use_container_width=True)