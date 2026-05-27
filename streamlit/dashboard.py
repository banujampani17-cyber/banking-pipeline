import streamlit as st
import snowflake.connector
import pandas as pd
import plotly.graph_objects as go
import os
from datetime import datetime
from pathlib import Path


# ══════════════════════════════════════
# APP CONFIG
# ══════════════════════════════════════
st.set_page_config(
    page_title="FinPulse — Analytics Platform",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ══════════════════════════════════════
# PATHS
# ══════════════════════════════════════
BASE_DIR = Path(__file__).parent
ASSETS_DIR = BASE_DIR / "assets"
ARCHITECTURE_IMAGE_PATH = ASSETS_DIR / "finpulse_architecture.jpg"


# ══════════════════════════════════════
# LOGIN
# ══════════════════════════════════════
def check_password():
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False

    if not st.session_state.authenticated:
        col1, col2, col3 = st.columns([1, 2, 1])

        with col2:
            st.markdown("""
            <div style="text-align:center; padding: 3rem 0 1rem;">
                <div style="font-size:3.5rem; margin-bottom:0.5rem;">🏦</div>
                <h1 style="font-size:2.5rem; font-weight:800; color:#1a1a2e; margin:0;">FinPulse</h1>
                <p style="font-size:1.05rem; color:#667eea; margin:0.5rem 0; font-weight:600;">
                    Real-time Banking Intelligence Platform
                </p>
                <p style="font-size:0.8rem; color:#a0aec0;">
                    PostgreSQL → Debezium → Kafka → MinIO → Airflow → Snowflake → dbt → Streamlit
                </p>
                <hr style="border:1px solid #e9ecef; margin:1.5rem 0;">
            </div>
            """, unsafe_allow_html=True)

            password = st.text_input(
                "Enter Access Password",
                type="password",
                placeholder="Password"
            )

            if st.button("Access Dashboard →", use_container_width=True):
                if password == os.environ.get("DASHBOARD_PASSWORD", "Banking2024!"):
                    st.session_state.authenticated = True
                    st.rerun()
                else:
                    st.error("Incorrect password.")

            st.markdown("---")
            st.info("Learning project with simulated banking data.")

        st.stop()


check_password()


# ══════════════════════════════════════
# CSS
# ══════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap');

.main {
    background-color: #f3f2f1;
    font-family: 'Inter', system-ui, sans-serif;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1b2838 0%, #2d3e50 100%);
    border-right: none;
}

section[data-testid="stSidebar"] * {
    color: #dce6f0 !important;
}

section[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,0.08) !important;
}

h1 {
    color: #323130 !important;
    font-weight: 700 !important;
    font-size: 1.7rem !important;
}

h2 {
    color: #323130 !important;
    font-weight: 700 !important;
}

h3, h4 {
    color: #323130 !important;
    font-weight: 600 !important;
    font-size: 1.05rem !important;
}

p, span, label, div {
    color: #323130;
}

[data-testid="metric-container"] {
    display: none;
}

.kpi-row {
    display: flex;
    gap: 12px;
    margin-bottom: 1.2rem;
    flex-wrap: wrap;
}

.kpi-card {
    flex: 1;
    min-width: 150px;
    border-radius: 8px;
    padding: 1.1rem 1.3rem;
    box-shadow: 0 1.6px 3.6px rgba(0,0,0,0.13), 0 0.3px 0.9px rgba(0,0,0,0.1);
    position: relative;
    overflow: hidden;
}

.kpi-card::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    width: 5px;
    height: 100%;
}

.kpi-card .kpi-label {
    font-size: 0.78rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.3px;
    margin-bottom: 6px;
    opacity: 0.85;
}

.kpi-card .kpi-value {
    font-size: 1.9rem;
    font-weight: 800;
    line-height: 1.1;
    margin-bottom: 4px;
}

.kpi-card .kpi-sub {
    font-size: 0.75rem;
    opacity: 0.7;
    line-height: 1.3;
}

.kpi-blue {
    background: linear-gradient(135deg, #e8f0fe, #dbeafe);
}
.kpi-blue::before {
    background: #4285f4;
}
.kpi-blue .kpi-label,
.kpi-blue .kpi-value {
    color: #1a56db;
}
.kpi-blue .kpi-sub {
    color: #3b6ed5;
}

.kpi-green {
    background: linear-gradient(135deg, #e6f4ea, #d1fae5);
}
.kpi-green::before {
    background: #34a853;
}
.kpi-green .kpi-label,
.kpi-green .kpi-value {
    color: #166534;
}
.kpi-green .kpi-sub {
    color: #15803d;
}

.kpi-orange {
    background: linear-gradient(135deg, #fef3e2, #ffedd5);
}
.kpi-orange::before {
    background: #f59e0b;
}
.kpi-orange .kpi-label,
.kpi-orange .kpi-value {
    color: #b45309;
}
.kpi-orange .kpi-sub {
    color: #d97706;
}

.kpi-purple {
    background: linear-gradient(135deg, #f3e8ff, #ede9fe);
}
.kpi-purple::before {
    background: #8b5cf6;
}
.kpi-purple .kpi-label,
.kpi-purple .kpi-value {
    color: #6d28d9;
}
.kpi-purple .kpi-sub {
    color: #7c3aed;
}

.kpi-red {
    background: linear-gradient(135deg, #fee2e2, #fecaca);
}
.kpi-red::before {
    background: #ef4444;
}
.kpi-red .kpi-label,
.kpi-red .kpi-value {
    color: #b91c1c;
}
.kpi-red .kpi-sub {
    color: #dc2626;
}

.kpi-teal {
    background: linear-gradient(135deg, #e0f7f6, #ccfbf1);
}
.kpi-teal::before {
    background: #14b8a6;
}
.kpi-teal .kpi-label,
.kpi-teal .kpi-value {
    color: #0f766e;
}
.kpi-teal .kpi-sub {
    color: #0d9488;
}

.dash-header {
    background: #ffffff;
    border-radius: 8px;
    padding: 1rem 1.5rem;
    margin-bottom: 1rem;
    box-shadow: 0 1.6px 3.6px rgba(0,0,0,0.13);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
}

.dash-header h1 {
    margin: 0 !important;
    font-size: 1.4rem !important;
}

.dash-header .refresh {
    font-size: 0.8rem;
    color: #616161;
    background: #f3f2f1;
    padding: 4px 12px;
    border-radius: 4px;
}

.page-info {
    background: #ffffff;
    border-left: 4px solid #4285f4;
    border-radius: 4px;
    padding: 0.8rem 1.2rem;
    margin-bottom: 1rem;
    font-size: 0.85rem;
    color: #5f6368;
    box-shadow: 0 1px 2px rgba(0,0,0,0.08);
}

.filter-panel-heading {
    background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
    border-radius: 14px;
    padding: 1rem 1.2rem;
    margin: 1rem 0 0.8rem 0;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.08);
    border: 1px solid #e2e8f0;
}

.filter-title {
    font-size: 0.95rem;
    font-weight: 800;
    color: #1f2937 !important;
    margin-bottom: 0.3rem;
}

.filter-subtitle {
    font-size: 0.76rem;
    color: #64748b !important;
}

.filter-badge {
    background: #fff8e1;
    border: 1px solid #ffe082;
    border-radius: 4px;
    padding: 0.4rem 1rem;
    color: #e65100 !important;
    font-size: 0.8rem;
    font-weight: 600;
    margin-bottom: 1rem;
    display: inline-block;
}

[data-testid="stSelectbox"] > div > div {
    background: #f8fafc !important;
    border-radius: 10px !important;
    border: 1px solid #cbd5e1 !important;
    min-height: 44px !important;
}

[data-testid="stSelectbox"] svg {
    color: #2563eb !important;
}

[data-testid="stTextInput"] input {
    background: #f8fafc !important;
    border-radius: 10px !important;
    border: 1px solid #cbd5e1 !important;
    min-height: 42px !important;
}

.risk-row {
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
    margin-top: 0.5rem;
}

.risk-card {
    flex: 1;
    min-width: 120px;
    background: #ffffff;
    border-radius: 8px;
    padding: 0.8rem 1rem;
    text-align: center;
    box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    border-top: 3px solid #e2e8f0;
}

.risk-card .risk-label {
    font-size: 0.72rem;
    font-weight: 600;
    color: #616161;
    text-transform: uppercase;
    letter-spacing: 0.3px;
}

.risk-card .risk-value {
    font-size: 1.4rem;
    font-weight: 800;
    margin: 4px 0;
}

.risk-high {
    border-top-color: #ef4444;
}
.risk-high .risk-value {
    color: #dc2626;
}

.risk-med {
    border-top-color: #f59e0b;
}
.risk-med .risk-value {
    color: #d97706;
}

.risk-low {
    border-top-color: #34a853;
}
.risk-low .risk-value {
    color: #166534;
}

.arch-card {
    background: #ffffff;
    border-radius: 12px;
    padding: 1rem 1.2rem;
    box-shadow: 0 1px 4px rgba(0,0,0,0.10);
    border-left: 5px solid #4285f4;
    margin-bottom: 1rem;
}

.arch-card h4 {
    margin: 0 0 0.4rem 0 !important;
    font-size: 1rem !important;
    color: #1f2937 !important;
}

.arch-card p {
    margin: 0;
    font-size: 0.84rem;
    line-height: 1.55;
    color: #4b5563 !important;
}

.arch-image-card {
    background: #ffffff;
    border-radius: 14px;
    padding: 1rem 1.2rem;
    margin-bottom: 1.2rem;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.10);
    border: 1px solid #e2e8f0;
}

.arch-image-title {
    font-size: 1rem;
    font-weight: 800;
    color: #1f2937 !important;
    margin-bottom: 0.35rem;
}

.arch-image-subtitle {
    font-size: 0.8rem;
    color: #64748b !important;
    line-height: 1.45;
}

[data-testid="stDataFrame"] {
    border-radius: 8px;
    overflow: hidden;
    box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.stButton button {
    background: #4285f4 !important;
    color: white !important;
    border: none !important;
    border-radius: 6px !important;
    font-weight: 600 !important;
}

.stButton button:hover {
    background: #3367d6 !important;
}

.stDownloadButton button {
    background: #34a853 !important;
}

[data-testid="stSelectbox"] label {
    color: #5f6368 !important;
    font-weight: 600 !important;
    font-size: 0.82rem !important;
}

section[data-testid="stSidebar"] [data-testid="stAlert"] {
    background: rgba(72,187,120,0.12) !important;
    border: 1px solid rgba(72,187,120,0.25) !important;
    border-radius: 6px !important;
    padding: 0.3rem 0.7rem !important;
    font-size: 0.78rem !important;
}

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

header {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════
# COLORS
# ══════════════════════════════════════
COLORS = {
    "blue": "#4285f4",
    "green": "#34a853",
    "orange": "#f59e0b",
    "red": "#ea4335",
    "purple": "#8b5cf6",
    "teal": "#14b8a6",
    "yellow": "#ecc94b",
}

CHART_COLORS = [
    "#4285f4",
    "#34a853",
    "#f59e0b",
    "#ea4335",
    "#8b5cf6",
    "#14b8a6",
]


# ══════════════════════════════════════
# DATABASE — SNOWFLAKE
# ══════════════════════════════════════
@st.cache_resource
def get_connection():
    return snowflake.connector.connect(
        user=os.environ.get("SNOWFLAKE_USER", "BANU"),
        password=os.environ.get("SNOWFLAKE_PASSWORD", "Banutejajampani@123"),
        account=os.environ.get("SNOWFLAKE_ACCOUNT", "UJLGSAK-BH18050"),
        warehouse=os.environ.get("SNOWFLAKE_WAREHOUSE", "BANK_WH"),
        database=os.environ.get("SNOWFLAKE_DATABASE", "BANK_DW"),
        schema=os.environ.get("SNOWFLAKE_SCHEMA", "BRONZE"),
    )


def run_query(query):
    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute(f"USE WAREHOUSE {os.environ.get('SNOWFLAKE_WAREHOUSE', 'BANK_WH')}")
        cur.execute(f"USE DATABASE {os.environ.get('SNOWFLAKE_DATABASE', 'BANK_DW')}")
        cur.execute(f"USE SCHEMA {os.environ.get('SNOWFLAKE_SCHEMA', 'BRONZE')}")
        cur.execute(query)

        columns = [desc[0] for desc in cur.description]
        return pd.DataFrame(cur.fetchall(), columns=columns)

    finally:
        cur.close()


@st.cache_data(ttl=5, show_spinner=False)
def load_live_data():
    customers = run_query("SELECT * FROM BRONZE.GOLD_CUSTOMERS")
    accounts = run_query("SELECT * FROM BRONZE.GOLD_ACCOUNTS")
    transactions = run_query("SELECT * FROM BRONZE.GOLD_TRANSACTIONS")
    return customers, accounts, transactions


def get_last_refresh():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


try:
    CUSTOMERS_DF, ACCOUNTS_DF, TRANSACTIONS_DF = load_live_data()
except Exception as e:
    st.error(
        f"Snowflake connection failed. Please check credentials, warehouse, database, and schema. Details: {e}"
    )
    st.stop()


LAST_REFRESH = get_last_refresh()


# ══════════════════════════════════════
# COLUMN HELPERS
# ══════════════════════════════════════
def safe_col(df, *names):
    for name in names:
        if name in df.columns:
            return name
    return None


CUST_ID_COL = safe_col(CUSTOMERS_DF, "CUSTOMER_ID", "ID")
CUST_NAME_COL = safe_col(CUSTOMERS_DF, "CUSTOMER_NAME", "NAME")
CUST_EMAIL_COL = safe_col(CUSTOMERS_DF, "EMAIL")
CUST_STATUS_COL = safe_col(CUSTOMERS_DF, "CUSTOMER_STATUS", "STATUS")
CUST_LOADED_COL = safe_col(CUSTOMERS_DF, "LOADED_AT", "UPDATED_AT", "CREATED_AT")

ACC_ID_COL = safe_col(ACCOUNTS_DF, "ACCOUNT_ID", "ID")
ACC_CUSTOMER_ID_COL = safe_col(ACCOUNTS_DF, "CUSTOMER_ID")
ACC_CUSTOMER_NAME_COL = safe_col(ACCOUNTS_DF, "CUSTOMER_NAME", "NAME")
ACC_TYPE_COL = safe_col(ACCOUNTS_DF, "ACCOUNT_TYPE", "TYPE")
ACC_BALANCE_COL = safe_col(ACCOUNTS_DF, "BALANCE")
ACC_TIER_COL = safe_col(ACCOUNTS_DF, "ACCOUNT_TIER", "TIER")
ACC_LOADED_COL = safe_col(ACCOUNTS_DF, "LOADED_AT", "UPDATED_AT", "CREATED_AT")

TXN_ID_COL = safe_col(TRANSACTIONS_DF, "TRANSACTION_ID", "ID")
TXN_ACCOUNT_ID_COL = safe_col(TRANSACTIONS_DF, "ACCOUNT_ID")
TXN_CUSTOMER_ID_COL = safe_col(TRANSACTIONS_DF, "CUSTOMER_ID")
TXN_CUSTOMER_NAME_COL = safe_col(TRANSACTIONS_DF, "CUSTOMER_NAME", "NAME")
TXN_AMOUNT_COL = safe_col(TRANSACTIONS_DF, "AMOUNT")
TXN_TYPE_COL = safe_col(TRANSACTIONS_DF, "TXN_TYPE", "TRANSACTION_TYPE")
TXN_LABEL_COL = safe_col(TRANSACTIONS_DF, "TRANSACTION_LABEL", "TXN_LABEL")
TXN_ACCOUNT_TYPE_COL = safe_col(TRANSACTIONS_DF, "ACCOUNT_TYPE")
TXN_LOADED_COL = safe_col(TRANSACTIONS_DF, "LOADED_AT", "UPDATED_AT", "CREATED_AT")


# ══════════════════════════════════════
# NORMALIZED FILTER COLUMNS
# ══════════════════════════════════════
FILTER_STATUS_COL = "__FILTER_CUSTOMER_STATUS"
FILTER_TIER_COL = "__FILTER_ACCOUNT_TIER"
FILTER_TXN_TYPE_COL = "__FILTER_TXN_TYPE"


def normalize_customer_status(value):
    s = str(value).strip()

    if s == "" or s.lower() == "nan":
        return "Unknown"

    upper = s.upper()

    if "NEW" in upper:
        return "New Customer"

    if "EXIST" in upper or "OLD" in upper or "RETURN" in upper or "RETAIN" in upper:
        return "Existing Customer"

    return s


def normalize_tier(value):
    s = str(value).strip()

    if s == "" or s.lower() == "nan":
        return "Unknown"

    upper = s.upper()

    if "PREMIUM" in upper:
        return "Premium"

    if "STANDARD" in upper:
        return "Standard"

    if "BASIC" in upper:
        return "Basic"

    return s


def normalize_txn_type(value):
    s = str(value).strip()

    if s == "" or s.lower() == "nan":
        return "Unknown"

    upper = s.upper()

    if upper in ["CREDIT", "DEPOSIT", "DEPOSITS"]:
        return "DEPOSIT"

    if upper in ["DEBIT", "WITHDRAWAL", "WITHDRAW", "WITHDRAWALS"]:
        return "WITHDRAWAL"

    if "TRANSFER" in upper:
        return "TRANSFER"

    return upper


def prepare_dataframes():
    global CUSTOMERS_DF, ACCOUNTS_DF, TRANSACTIONS_DF

    CUSTOMERS_DF = CUSTOMERS_DF.copy()
    ACCOUNTS_DF = ACCOUNTS_DF.copy()
    TRANSACTIONS_DF = TRANSACTIONS_DF.copy()

    if CUST_STATUS_COL:
        CUSTOMERS_DF[FILTER_STATUS_COL] = CUSTOMERS_DF[CUST_STATUS_COL].apply(
            normalize_customer_status
        )
    else:
        CUSTOMERS_DF[FILTER_STATUS_COL] = "Unknown"

    if ACC_TIER_COL:
        ACCOUNTS_DF[FILTER_TIER_COL] = ACCOUNTS_DF[ACC_TIER_COL].apply(normalize_tier)
    else:
        ACCOUNTS_DF[FILTER_TIER_COL] = "Unknown"

    if TXN_TYPE_COL:
        TRANSACTIONS_DF[FILTER_TXN_TYPE_COL] = TRANSACTIONS_DF[TXN_TYPE_COL].apply(
            normalize_txn_type
        )
    else:
        TRANSACTIONS_DF[FILTER_TXN_TYPE_COL] = "Unknown"

    if not TXN_LABEL_COL:
        TRANSACTIONS_DF["TRANSACTION_LABEL"] = TRANSACTIONS_DF[FILTER_TXN_TYPE_COL]
    else:
        TRANSACTIONS_DF["TRANSACTION_LABEL"] = TRANSACTIONS_DF[TXN_LABEL_COL]


prepare_dataframes()


# ══════════════════════════════════════
# RESET CALLBACKS
# ══════════════════════════════════════
def reset_global_filters():
    st.session_state.global_customer_status = "All"
    st.session_state.global_account_tier = "All"
    st.session_state.global_txn_type = "All"

    st.session_state.ci_search = ""
    st.session_state.aa_account_type = "All"
    st.session_state.aa_search = ""
    st.session_state.ti_account_type = "All"
    st.session_state.ti_search = ""
    st.session_state.ai_question = ""


def reset_pipeline_filters():
    st.session_state.ph_layer = "All"
    st.session_state.ph_table = "All"


# ══════════════════════════════════════
# OPTION HELPERS
# ══════════════════════════════════════
def ordered_options(defaults, actual_values):
    result = []

    for item in defaults:
        if item not in result:
            result.append(item)

    for item in actual_values:
        if item not in result:
            result.append(item)

    return result


status_options = ordered_options(
    ["All", "New Customer", "Existing Customer"],
    sorted(CUSTOMERS_DF[FILTER_STATUS_COL].dropna().astype(str).unique().tolist())
)

tier_options = ordered_options(
    ["All", "Premium", "Standard", "Basic"],
    sorted(ACCOUNTS_DF[FILTER_TIER_COL].dropna().astype(str).unique().tolist())
)

txn_type_options = ordered_options(
    ["All", "DEPOSIT", "WITHDRAWAL", "TRANSFER", "CREDIT", "DEBIT"],
    sorted(TRANSACTIONS_DF[FILTER_TXN_TYPE_COL].dropna().astype(str).unique().tolist())
)


def init_global_filter_state():
    defaults = {
        "global_customer_status": "All",
        "global_account_tier": "All",
        "global_txn_type": "All",
        "ci_search": "",
        "aa_account_type": "All",
        "aa_search": "",
        "ti_account_type": "All",
        "ti_search": "",
        "ai_question": "",
        "ph_layer": "All",
        "ph_table": "All",
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

    if st.session_state.global_customer_status not in status_options:
        st.session_state.global_customer_status = "All"

    if st.session_state.global_account_tier not in tier_options:
        st.session_state.global_account_tier = "All"

    if st.session_state.global_txn_type not in txn_type_options:
        st.session_state.global_txn_type = "All"


init_global_filter_state()


# ══════════════════════════════════════
# RELATIONSHIP FILTERING
# ══════════════════════════════════════
def apply_relationship_filters(
    customers,
    accounts,
    transactions,
    customer_status="All",
    account_tier="All",
    transaction_type="All"
):
    fc = customers.copy()
    fa = accounts.copy()
    ft = transactions.copy()

    if customer_status != "All":
        fc = fc[fc[FILTER_STATUS_COL].astype(str) == customer_status]

    if CUST_ID_COL and ACC_CUSTOMER_ID_COL:
        fa = fa[fa[ACC_CUSTOMER_ID_COL].isin(fc[CUST_ID_COL])]
    elif CUST_NAME_COL and ACC_CUSTOMER_NAME_COL:
        fa = fa[
            fa[ACC_CUSTOMER_NAME_COL].astype(str).isin(
                fc[CUST_NAME_COL].astype(str)
            )
        ]

    if account_tier != "All":
        fa = fa[fa[FILTER_TIER_COL].astype(str) == account_tier]

    if ACC_ID_COL and TXN_ACCOUNT_ID_COL:
        ft = ft[ft[TXN_ACCOUNT_ID_COL].isin(fa[ACC_ID_COL])]
    elif ACC_CUSTOMER_ID_COL and TXN_CUSTOMER_ID_COL:
        ft = ft[ft[TXN_CUSTOMER_ID_COL].isin(fa[ACC_CUSTOMER_ID_COL])]
    elif ACC_CUSTOMER_NAME_COL and TXN_CUSTOMER_NAME_COL:
        ft = ft[
            ft[TXN_CUSTOMER_NAME_COL].astype(str).isin(
                fa[ACC_CUSTOMER_NAME_COL].astype(str)
            )
        ]

    if transaction_type != "All":
        ft = ft[ft[FILTER_TXN_TYPE_COL].astype(str) == transaction_type]

    if transaction_type != "All":
        if not ft.empty:
            if ACC_ID_COL and TXN_ACCOUNT_ID_COL:
                fa = fa[fa[ACC_ID_COL].isin(ft[TXN_ACCOUNT_ID_COL])]
            elif ACC_CUSTOMER_ID_COL and TXN_CUSTOMER_ID_COL:
                fa = fa[fa[ACC_CUSTOMER_ID_COL].isin(ft[TXN_CUSTOMER_ID_COL])]
            elif ACC_CUSTOMER_NAME_COL and TXN_CUSTOMER_NAME_COL:
                fa = fa[
                    fa[ACC_CUSTOMER_NAME_COL].astype(str).isin(
                        ft[TXN_CUSTOMER_NAME_COL].astype(str)
                    )
                ]
        else:
            fa = fa.iloc[0:0]

    if not fa.empty:
        if CUST_ID_COL and ACC_CUSTOMER_ID_COL:
            fc = fc[fc[CUST_ID_COL].isin(fa[ACC_CUSTOMER_ID_COL])]
        elif CUST_NAME_COL and ACC_CUSTOMER_NAME_COL:
            fc = fc[
                fc[CUST_NAME_COL].astype(str).isin(
                    fa[ACC_CUSTOMER_NAME_COL].astype(str)
                )
            ]
    elif account_tier != "All" or transaction_type != "All":
        fc = fc.iloc[0:0]

    return fc, fa, ft


def get_filtered_data():
    return apply_relationship_filters(
        CUSTOMERS_DF,
        ACCOUNTS_DF,
        TRANSACTIONS_DF,
        st.session_state.global_customer_status,
        st.session_state.global_account_tier,
        st.session_state.global_txn_type,
    )


# ══════════════════════════════════════
# UI HELPERS
# ══════════════════════════════════════
def show_active_filters(d):
    active = [
        f"**{k}:** {v}"
        for k, v in d.items()
        if v and v != "All" and v != ""
    ]

    if active:
        st.markdown(
            f'<div class="filter-badge">🔍 {" · ".join(active)}</div>',
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            '<div class="filter-badge">📊 Showing all data — use filters to drill down</div>',
            unsafe_allow_html=True
        )


def render_global_filters():
    st.markdown(
        """
        <div class="filter-panel-heading">
            <div class="filter-title">🎛️ Dashboard Filters</div>
            <div class="filter-subtitle">
                These filters are linked across Customers → Accounts → Transactions. Every KPI, chart, table, and analyst insight updates from the same filtered data.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    c1, c2, c3, c4 = st.columns([1, 1, 1, 0.55])

    with c1:
        st.selectbox(
            "Customer Status",
            status_options,
            index=status_options.index(st.session_state.global_customer_status),
            key="global_customer_status"
        )

    with c2:
        st.selectbox(
            "Account Tier",
            tier_options,
            index=tier_options.index(st.session_state.global_account_tier),
            key="global_account_tier"
        )

    with c3:
        st.selectbox(
            "Transaction Type",
            txn_type_options,
            index=txn_type_options.index(st.session_state.global_txn_type),
            key="global_txn_type"
        )

    with c4:
        st.write("")
        st.button(
            "🔄 Reset",
            use_container_width=True,
            on_click=reset_global_filters
        )

    show_active_filters({
        "Status": st.session_state.global_customer_status,
        "Tier": st.session_state.global_account_tier,
        "Txn": st.session_state.global_txn_type,
    })


def kpi_card(label, value, sub, color="blue"):
    return (
        f'<div class="kpi-card kpi-{color}">'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="kpi-sub">{sub}</div>'
        f'</div>'
    )


def money(value):
    if value is None or pd.isna(value):
        value = 0

    return f"${float(value):,.0f}"


def make_bar(x, y, colors, texts, horizontal=False, height=300):
    x = list(x)
    y = list(y)

    if len(colors) < len(x):
        colors = (colors * ((len(x) // len(colors)) + 1))[:len(x)]

    if horizontal:
        fig = go.Figure(go.Bar(
            y=y,
            x=x,
            orientation="h",
            marker_color=colors,
            text=texts,
            textposition="outside",
            textfont=dict(size=13)
        ))
    else:
        fig = go.Figure(go.Bar(
            x=x,
            y=y,
            marker_color=colors,
            text=texts,
            textposition="outside",
            textfont=dict(size=13)
        ))

    fig.update_layout(
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        font=dict(color="#323130", size=13),
        height=height,
        margin=dict(t=40, b=40, l=40, r=60),
        showlegend=False,
        xaxis=dict(gridcolor="#f3f2f1"),
        yaxis=dict(gridcolor="#f3f2f1"),
    )

    return fig


def make_pie(labels, values, colors, height=300):
    fig = go.Figure(go.Pie(
        labels=labels,
        values=values,
        hole=0.6,
        marker_colors=colors,
        textinfo="percent+value",
        textfont_size=13
    ))

    fig.update_layout(
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        font=dict(color="#323130", size=12),
        height=height,
        margin=dict(t=20, b=60, l=20, r=20),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.2,
            xanchor="center",
            x=0.5,
            font=dict(size=11)
        ),
    )

    return fig


def empty_chart_message(message="No records match the selected filters."):
    st.info(message)


def apply_search_filter(df, search_text, columns):
    if not search_text:
        return df

    search_text = search_text.lower().strip()
    available_cols = [c for c in columns if c and c in df.columns]

    if not available_cols:
        return df

    mask = pd.Series(False, index=df.index)

    for col in available_cols:
        mask = mask | df[col].astype(str).str.lower().str.contains(search_text, na=False)

    return df[mask]


def calculate_kpis(customers, accounts, transactions):
    total_customers = len(customers)
    total_accounts = len(accounts)
    total_transactions = len(transactions)

    portfolio_value = (
        accounts[ACC_BALANCE_COL].sum()
        if ACC_BALANCE_COL and not accounts.empty
        else 0
    )

    avg_balance = (
        accounts[ACC_BALANCE_COL].mean()
        if ACC_BALANCE_COL and not accounts.empty
        else 0
    )

    premium_accounts = (
        accounts[accounts[FILTER_TIER_COL] == "Premium"].shape[0]
        if not accounts.empty
        else 0
    )

    premium_rate = (
        round((premium_accounts / total_accounts) * 100, 1)
        if total_accounts > 0
        else 0
    )

    new_customers = (
        customers[customers[FILTER_STATUS_COL] == "New Customer"].shape[0]
        if not customers.empty
        else 0
    )

    existing_customers = (
        customers[customers[FILTER_STATUS_COL] == "Existing Customer"].shape[0]
        if not customers.empty
        else 0
    )

    retention_rate = (
        round((existing_customers / total_customers) * 100, 1)
        if total_customers > 0
        else 0
    )

    credit_total = 0
    debit_total = 0

    if TXN_AMOUNT_COL and not transactions.empty:
        credit_total = transactions.loc[
            transactions[FILTER_TXN_TYPE_COL].isin(["DEPOSIT", "CREDIT"]),
            TXN_AMOUNT_COL
        ].sum()

        debit_total = transactions.loc[
            transactions[FILTER_TXN_TYPE_COL].isin(["WITHDRAWAL", "DEBIT"]),
            TXN_AMOUNT_COL
        ].sum()

    return {
        "total_customers": total_customers,
        "total_accounts": total_accounts,
        "total_transactions": total_transactions,
        "portfolio_value": portfolio_value,
        "avg_balance": avg_balance,
        "premium_accounts": premium_accounts,
        "premium_rate": premium_rate,
        "new_customers": new_customers,
        "existing_customers": existing_customers,
        "retention_rate": retention_rate,
        "credit_total": credit_total,
        "debit_total": debit_total,
        "net_flow": credit_total - debit_total,
    }


def page_header(title, overview):
    st.markdown(
        f"""
        <div class="dash-header">
            <h1>{title}</h1>
            <span class="refresh">🔄 Refreshed: {LAST_REFRESH}</span>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
        <div class="page-info">
            📌 <strong>Overview:</strong> {overview}
        </div>
        """,
        unsafe_allow_html=True
    )


def render_architecture_image():
    st.markdown("---")
    st.markdown("#### 🏗️ FinPulse End-to-End Architecture")

    st.markdown(
        """
        <div class="arch-image-card">
            <div class="arch-image-title">Pipeline Architecture Diagram</div>
            <div class="arch-image-subtitle">
                This diagram shows the complete FinPulse banking pipeline from PostgreSQL CDC capture to Kafka streaming,
                MinIO raw storage, Airflow orchestration, Snowflake warehouse processing, dbt transformation,
                AI Analyst insights, Streamlit dashboarding, and Google Cloud Run deployment.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    if ARCHITECTURE_IMAGE_PATH.exists() and ARCHITECTURE_IMAGE_PATH.stat().st_size > 0:
        st.image(
            str(ARCHITECTURE_IMAGE_PATH),
            caption="FinPulse Banking Intelligence Architecture: PostgreSQL CDC → Kafka/Debezium → MinIO → Airflow → Snowflake → dbt → AI Analyst → Streamlit → Cloud Run",
            use_column_width=True
        )
    else:
        st.error(
            "Architecture image is missing or empty. Upload it below once, and the dashboard will save it automatically."
        )

        uploaded_image = st.file_uploader(
            "Upload architecture image",
            type=["jpg", "jpeg", "png"]
        )

        if uploaded_image is not None:
            ASSETS_DIR.mkdir(parents=True, exist_ok=True)

            with open(ARCHITECTURE_IMAGE_PATH, "wb") as f:
                f.write(uploaded_image.getbuffer())

            st.success("Architecture image saved successfully. Refresh the dashboard or switch tabs and come back.")

            st.image(
                str(ARCHITECTURE_IMAGE_PATH),
                use_column_width=True
            )


# ══════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════
with st.sidebar:
    st.markdown("""
        <div style="text-align:center; padding:1.2rem 0 0.5rem;">
            <div style="font-size:2.2rem;">🏦</div>
            <h2 style="color:#ffffff !important; font-size:1.5rem; margin:0.2rem 0 0;">FinPulse</h2>
            <p style="color:#90a4ae !important; font-size:0.78rem; margin:0;">
                Banking Intelligence Platform
            </p>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    page = st.radio(
        "Navigation",
        [
            "🏠 Executive Summary",
            "👥 Customer Intelligence",
            "💰 Account Analytics",
            "💳 Transaction Insights",
            "🤖 AI Analyst",
            "⚙️ Pipeline Health",
        ],
    )

    st.markdown("---")
    st.markdown("**Infrastructure**")
    st.success("PostgreSQL — Source")
    st.success("Debezium — CDC Active")
    st.success("Kafka — Streaming")
    st.success("MinIO — Raw Landing")
    st.success("Airflow — Orchestration")
    st.success("Snowflake — Connected")
    st.success("dbt — Raw → Cleaned → Business Ready")
    st.info("Relationship Filters — Enabled")

    st.markdown("---")

    st.markdown(
        f"""
        <div style="background:rgba(255,255,255,0.06); border-radius:6px; padding:0.6rem; text-align:center;">
            <p style="font-size:0.7rem; color:#90a4ae !important; margin:0;">Current Dashboard Refresh</p>
            <p style="font-size:0.75rem; color:#e0e6f0 !important; margin:0.2rem 0 0; font-weight:600;">{LAST_REFRESH}</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("")

    if st.button("🔄 Refresh Data Now", use_container_width=True):
        st.cache_data.clear()
        st.cache_resource.clear()
        st.rerun()

    if st.button("🚪 Logout", use_container_width=True):
        st.session_state.authenticated = False
        st.rerun()


# ══════════════════════════════════════
# PAGE 1: EXECUTIVE SUMMARY
# ══════════════════════════════════════
if page == "🏠 Executive Summary":
    page_header(
        "🏦 FinPulse — Executive Summary",
        "Real-time banking intelligence dashboard powered by PostgreSQL → Debezium CDC → Kafka → MinIO → Airflow → Snowflake → dbt Gold Layer → Streamlit. All KPIs, charts, and tables use the same linked filter logic across Customers, Accounts, and Transactions."
    )

    render_global_filters()

    FILTERED_CUSTOMERS, FILTERED_ACCOUNTS, FILTERED_TRANSACTIONS = get_filtered_data()
    GLOBAL_KPIS = calculate_kpis(FILTERED_CUSTOMERS, FILTERED_ACCOUNTS, FILTERED_TRANSACTIONS)

    st.markdown(
        f"""
        <div class="kpi-row">
            {kpi_card("Total Customers", f"{GLOBAL_KPIS['total_customers']:,}", f"{GLOBAL_KPIS['new_customers']} new · {GLOBAL_KPIS['retention_rate']}% retention", "blue")}
            {kpi_card("Total Accounts", f"{GLOBAL_KPIS['total_accounts']:,}", f"{GLOBAL_KPIS['premium_accounts']} premium ({GLOBAL_KPIS['premium_rate']}%)", "green")}
            {kpi_card("Transactions", f"{GLOBAL_KPIS['total_transactions']:,}", f"Avg {money(GLOBAL_KPIS['avg_balance'])} balance/account", "orange")}
            {kpi_card("Portfolio Value", money(GLOBAL_KPIS['portfolio_value']), "Assets under management", "purple")}
            {kpi_card("Premium Rate", f"{GLOBAL_KPIS['premium_rate']}%", f"{GLOBAL_KPIS['premium_accounts']} premium accounts", "teal")}
            {kpi_card("Retention", f"{GLOBAL_KPIS['retention_rate']}%", f"{GLOBAL_KPIS['existing_customers']} existing customers", "red")}
        </div>
        """,
        unsafe_allow_html=True
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("#### 👥 Customer Mix")

        if not FILTERED_CUSTOMERS.empty:
            d = FILTERED_CUSTOMERS.groupby(FILTER_STATUS_COL).size().reset_index(name="C")
            st.plotly_chart(make_pie(d[FILTER_STATUS_COL], d["C"], CHART_COLORS, 300), use_container_width=True)
        else:
            empty_chart_message()

    with c2:
        st.markdown("#### 💰 Accounts by Tier")

        if not FILTERED_ACCOUNTS.empty:
            d2 = FILTERED_ACCOUNTS.groupby(FILTER_TIER_COL).size().reset_index(name="C").sort_values("C", ascending=True)
            st.plotly_chart(
                make_bar(d2["C"], d2[FILTER_TIER_COL], CHART_COLORS, d2["C"].tolist(), horizontal=True, height=300),
                use_container_width=True
            )
        else:
            empty_chart_message()

    with c3:
        st.markdown("#### 💳 Transaction Flow")

        if TXN_AMOUNT_COL and not FILTERED_TRANSACTIONS.empty:
            d3 = FILTERED_TRANSACTIONS.groupby(FILTER_TXN_TYPE_COL)[TXN_AMOUNT_COL].sum().reset_index(name="S")
            st.plotly_chart(
                make_bar(d3["S"], d3[FILTER_TXN_TYPE_COL], CHART_COLORS, [money(v) for v in d3["S"]], horizontal=True, height=300),
                use_container_width=True
            )
        else:
            empty_chart_message()

    st.markdown("---")
    st.markdown("#### 📊 Key Performance Indicators")

    pp = GLOBAL_KPIS["premium_rate"]
    ret = GLOBAL_KPIS["retention_rate"]

    st.markdown(
        f"""
        <div class="risk-row">
            <div class="risk-card risk-low">
                <div class="risk-label">Avg Balance</div>
                <div class="risk-value">{money(GLOBAL_KPIS['avg_balance'])}</div>
            </div>
            <div class="risk-card {'risk-low' if pp > 80 else 'risk-med' if pp > 50 else 'risk-high'}">
                <div class="risk-label">Premium %</div>
                <div class="risk-value">{pp}%</div>
            </div>
            <div class="risk-card {'risk-low' if ret > 90 else 'risk-med' if ret > 70 else 'risk-high'}">
                <div class="risk-label">Retention</div>
                <div class="risk-value">{ret}%</div>
            </div>
            <div class="risk-card risk-low">
                <div class="risk-label">Data Source</div>
                <div class="risk-value">Snowflake</div>
            </div>
            <div class="risk-card risk-low">
                <div class="risk-label">Filters</div>
                <div class="risk-value">Linked</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("---")
    st.markdown("#### 📋 Portfolio Summary by Tier")

    if ACC_BALANCE_COL and not FILTERED_ACCOUNTS.empty:
        portfolio = (
            FILTERED_ACCOUNTS
            .groupby(FILTER_TIER_COL)[ACC_BALANCE_COL]
            .agg(
                Accounts="count",
                Avg_Balance="mean",
                Min_Balance="min",
                Max_Balance="max",
                Total_Balance="sum"
            )
            .reset_index()
            .rename(columns={FILTER_TIER_COL: "Tier"})
            .sort_values("Total_Balance", ascending=False)
        )

        st.dataframe(portfolio, use_container_width=True, hide_index=True)
    else:
        empty_chart_message("No portfolio summary available for the selected filters.")


# ══════════════════════════════════════
# PAGE 2: CUSTOMER INTELLIGENCE
# ══════════════════════════════════════
elif page == "👥 Customer Intelligence":
    page_header(
        "👥 Customer Intelligence",
        "Customer lifecycle, acquisition, retention, and segmentation from the Snowflake Gold Layer. This page uses the same global filters as the rest of the dashboard."
    )

    render_global_filters()

    FILTERED_CUSTOMERS, FILTERED_ACCOUNTS, FILTERED_TRANSACTIONS = get_filtered_data()

    ci_search = st.text_input(
        "Search Customers",
        value=st.session_state.ci_search,
        placeholder="Name or email",
        key="ci_search"
    )

    customers_page = apply_search_filter(
        FILTERED_CUSTOMERS,
        ci_search,
        [CUST_NAME_COL, CUST_EMAIL_COL]
    )

    k = calculate_kpis(customers_page, FILTERED_ACCOUNTS, FILTERED_TRANSACTIONS)

    st.markdown(
        f"""
        <div class="kpi-row">
            {kpi_card("Filtered Customers", f"{len(customers_page):,}", f"of {len(CUSTOMERS_DF):,} total", "blue")}
            {kpi_card("New Customers", f"{k['new_customers']:,}", "Recently acquired", "green")}
            {kpi_card("Existing Customers", f"{k['existing_customers']:,}", "Retained base", "orange")}
            {kpi_card("Retention Rate", f"{k['retention_rate']}%", f"{k['existing_customers']} retained", "purple")}
        </div>
        """,
        unsafe_allow_html=True
    )

    c1, c2 = st.columns(2)

    with c1:
        st.markdown("#### 👥 Customer Mix")

        if not customers_page.empty:
            d = customers_page.groupby(FILTER_STATUS_COL).size().reset_index(name="C")
            st.plotly_chart(make_pie(d[FILTER_STATUS_COL], d["C"], CHART_COLORS, 300), use_container_width=True)
        else:
            empty_chart_message()

    with c2:
        st.markdown("#### 📊 Customer Counts")

        if not customers_page.empty:
            d = customers_page.groupby(FILTER_STATUS_COL).size().reset_index(name="Customers")
            st.dataframe(d, use_container_width=True, hide_index=True)
        else:
            empty_chart_message()

    st.markdown("#### 📋 Customer Directory — Gold Layer")

    cols = [
        c for c in [
            CUST_ID_COL,
            CUST_NAME_COL,
            CUST_EMAIL_COL,
            CUST_STATUS_COL,
            FILTER_STATUS_COL,
            CUST_LOADED_COL
        ]
        if c and c in customers_page.columns
    ]

    if cols:
        sort_col = CUST_ID_COL if CUST_ID_COL in cols else cols[0]
        custs = customers_page[cols].sort_values(sort_col, ascending=False).head(50)
    else:
        custs = customers_page.head(50)

    st.dataframe(custs, use_container_width=True, hide_index=True)

    if not custs.empty:
        st.download_button("📥 Export Customers", custs.to_csv(index=False), "customers.csv", "text/csv")


# ══════════════════════════════════════
# PAGE 3: ACCOUNT ANALYTICS
# ══════════════════════════════════════
elif page == "💰 Account Analytics":
    page_header(
        "💰 Account Analytics",
        "Portfolio by tier and account type. Account data is filtered through the selected customer and transaction relationships."
    )

    render_global_filters()

    FILTERED_CUSTOMERS, FILTERED_ACCOUNTS, FILTERED_TRANSACTIONS = get_filtered_data()

    account_type_options = ["All"]

    if ACC_TYPE_COL:
        account_type_options += sorted(FILTERED_ACCOUNTS[ACC_TYPE_COL].dropna().astype(str).unique().tolist())

    if st.session_state.aa_account_type not in account_type_options:
        st.session_state.aa_account_type = "All"

    c1, c2 = st.columns(2)

    with c1:
        aa_type = st.selectbox(
            "Account Type",
            account_type_options,
            index=account_type_options.index(st.session_state.aa_account_type),
            key="aa_account_type"
        )

    with c2:
        aa_search = st.text_input(
            "Search Accounts",
            value=st.session_state.aa_search,
            placeholder="Customer name",
            key="aa_search"
        )

    accounts_page = FILTERED_ACCOUNTS.copy()

    if ACC_TYPE_COL and aa_type != "All":
        accounts_page = accounts_page[accounts_page[ACC_TYPE_COL].astype(str) == aa_type]

    accounts_page = apply_search_filter(accounts_page, aa_search, [ACC_CUSTOMER_NAME_COL])

    k = calculate_kpis(FILTERED_CUSTOMERS, accounts_page, FILTERED_TRANSACTIONS)

    show_active_filters({
        "Account Type": aa_type,
        "Search": aa_search,
    })

    st.markdown(
        f"""
        <div class="kpi-row">
            {kpi_card("Filtered Accounts", f"{len(accounts_page):,}", f"of {len(ACCOUNTS_DF):,} total", "blue")}
            {kpi_card("Premium Accounts", f"{k['premium_accounts']:,}", "High-value segment", "green")}
            {kpi_card("Total AUM", money(k['portfolio_value']), "Assets under management", "orange")}
            {kpi_card("Avg Balance", money(k['avg_balance']), "Per account average", "purple")}
        </div>
        """,
        unsafe_allow_html=True
    )

    c1, c2 = st.columns(2)

    with c1:
        st.markdown("#### 📊 Balance by Tier")

        if ACC_BALANCE_COL and not accounts_page.empty:
            bd = accounts_page.groupby(FILTER_TIER_COL)[ACC_BALANCE_COL].sum().reset_index(name="S").sort_values("S", ascending=True)
            st.plotly_chart(
                make_bar(bd["S"], bd[FILTER_TIER_COL], CHART_COLORS, [money(v) for v in bd["S"]], horizontal=True, height=300),
                use_container_width=True
            )
        else:
            empty_chart_message()

    with c2:
        st.markdown("#### 🍩 Account Type Split")

        if ACC_TYPE_COL and not accounts_page.empty:
            td = accounts_page.groupby(ACC_TYPE_COL).size().reset_index(name="C")
            st.plotly_chart(make_pie(td[ACC_TYPE_COL], td["C"], CHART_COLORS, 300), use_container_width=True)
        else:
            empty_chart_message()

    st.markdown("#### 📋 Top Accounts — Gold Layer")

    sort_col = ACC_BALANCE_COL if ACC_BALANCE_COL in accounts_page.columns else ACC_ID_COL

    cols = [
        c for c in [
            ACC_ID_COL,
            ACC_CUSTOMER_NAME_COL,
            ACC_TYPE_COL,
            ACC_BALANCE_COL,
            ACC_TIER_COL,
            FILTER_TIER_COL,
            ACC_LOADED_COL
        ]
        if c and c in accounts_page.columns
    ]

    if cols:
        accs = accounts_page[cols].sort_values(sort_col, ascending=False).head(50)
    else:
        accs = accounts_page.head(50)

    st.dataframe(accs, use_container_width=True, hide_index=True)

    if not accs.empty:
        st.download_button("📥 Export Accounts", accs.to_csv(index=False), "accounts.csv", "text/csv")


# ══════════════════════════════════════
# PAGE 4: TRANSACTION INSIGHTS
# ══════════════════════════════════════
elif page == "💳 Transaction Insights":
    page_header(
        "💳 Transaction Insights",
        "Money movement across the filtered portfolio. Transaction records are linked back to selected customers and accounts."
    )

    render_global_filters()

    FILTERED_CUSTOMERS, FILTERED_ACCOUNTS, FILTERED_TRANSACTIONS = get_filtered_data()

    txn_account_type_options = ["All"]

    if TXN_ACCOUNT_TYPE_COL:
        txn_account_type_options += sorted(FILTERED_TRANSACTIONS[TXN_ACCOUNT_TYPE_COL].dropna().astype(str).unique().tolist())

    if st.session_state.ti_account_type not in txn_account_type_options:
        st.session_state.ti_account_type = "All"

    c1, c2 = st.columns(2)

    with c1:
        ti_account_type = st.selectbox(
            "Account Type",
            txn_account_type_options,
            index=txn_account_type_options.index(st.session_state.ti_account_type),
            key="ti_account_type"
        )

    with c2:
        ti_search = st.text_input(
            "Search Transactions",
            value=st.session_state.ti_search,
            placeholder="Customer name",
            key="ti_search"
        )

    txns_page = FILTERED_TRANSACTIONS.copy()

    if TXN_ACCOUNT_TYPE_COL and ti_account_type != "All":
        txns_page = txns_page[txns_page[TXN_ACCOUNT_TYPE_COL].astype(str) == ti_account_type]

    txns_page = apply_search_filter(txns_page, ti_search, [TXN_CUSTOMER_NAME_COL])

    k = calculate_kpis(FILTERED_CUSTOMERS, FILTERED_ACCOUNTS, txns_page)

    show_active_filters({
        "Account Type": ti_account_type,
        "Search": ti_search,
    })

    avg_txn_size = txns_page[TXN_AMOUNT_COL].mean() if TXN_AMOUNT_COL and not txns_page.empty else 0

    st.markdown(
        f"""
        <div class="kpi-row">
            {kpi_card("Total Txns", f"{len(txns_page):,}", f"of {len(TRANSACTIONS_DF):,} total", "blue")}
            {kpi_card("Deposits", money(k['credit_total']), "Money flowing in", "green")}
            {kpi_card("Withdrawals", money(k['debit_total']), "Money flowing out", "red")}
            {kpi_card("Avg Size", money(avg_txn_size), "Per transaction", "orange")}
            {kpi_card("Net Flow", money(k['net_flow']), "Positive ↑" if k['net_flow'] >= 0 else "Negative ↓", "purple" if k['net_flow'] >= 0 else "red")}
        </div>
        """,
        unsafe_allow_html=True
    )

    c1, c2 = st.columns(2)

    with c1:
        st.markdown("#### 📊 Volume by Type")

        if not txns_page.empty:
            ts = txns_page.groupby(FILTER_TXN_TYPE_COL).size().reset_index(name="C")
            st.plotly_chart(
                make_bar(ts["C"], ts[FILTER_TXN_TYPE_COL], CHART_COLORS, ts["C"].tolist(), horizontal=True, height=280),
                use_container_width=True
            )
        else:
            empty_chart_message()

    with c2:
        st.markdown("#### 💵 Amount by Type")

        if TXN_AMOUNT_COL and not txns_page.empty:
            ts = txns_page.groupby(FILTER_TXN_TYPE_COL)[TXN_AMOUNT_COL].sum().reset_index(name="S")
            st.plotly_chart(
                make_bar(ts["S"], ts[FILTER_TXN_TYPE_COL], CHART_COLORS, [money(v) for v in ts["S"]], horizontal=True, height=280),
                use_container_width=True
            )
        else:
            empty_chart_message()

    st.markdown("#### 📋 Recent Transactions — Gold Layer")

    cols = [
        c for c in [
            TXN_ID_COL,
            TXN_CUSTOMER_NAME_COL,
            TXN_AMOUNT_COL,
            TXN_TYPE_COL,
            FILTER_TXN_TYPE_COL,
            TXN_ACCOUNT_TYPE_COL,
            TXN_LOADED_COL
        ]
        if c and c in txns_page.columns
    ]

    sort_col = TXN_LOADED_COL if TXN_LOADED_COL in txns_page.columns else TXN_ID_COL

    if cols:
        txns = txns_page[cols].sort_values(sort_col, ascending=False).head(50)
    else:
        txns = txns_page.head(50)

    st.dataframe(txns, use_container_width=True, hide_index=True)

    if not txns.empty:
        st.download_button("📥 Export Transactions", txns.to_csv(index=False), "transactions.csv", "text/csv")


# ══════════════════════════════════════
# PAGE 5: AI ANALYST
# ══════════════════════════════════════
elif page == "🤖 AI Analyst":
    page_header(
        "🤖 Banking Analyst",
        "Rule-based executive insights generated from the currently filtered Snowflake Gold Layer data. The next roadmap is Power BI integration and stronger AI-driven business explanations."
    )

    render_global_filters()

    FILTERED_CUSTOMERS, FILTERED_ACCOUNTS, FILTERED_TRANSACTIONS = get_filtered_data()
    k = calculate_kpis(FILTERED_CUSTOMERS, FILTERED_ACCOUNTS, FILTERED_TRANSACTIONS)

    st.markdown(
        f"""
        <div class="kpi-row">
            {kpi_card("👥 Customers", f"{k['total_customers']:,}", f"{k['new_customers']} new customers", "blue")}
            {kpi_card("🏦 Accounts", f"{k['total_accounts']:,}", f"{k['premium_accounts']} premium", "green")}
            {kpi_card("💰 Portfolio", money(k['portfolio_value']), "Total AUM", "orange")}
            {kpi_card("💳 Transactions", f"{k['total_transactions']:,}", "Filtered processed records", "purple")}
        </div>
        """,
        unsafe_allow_html=True
    )

    def rule_based_insight(topic):
        if k["total_customers"] == 0 and k["total_accounts"] == 0 and k["total_transactions"] == 0:
            return "No records match the active filters, so there is no portfolio insight to generate. Reset filters or select a broader segment."

        if topic == "growth":
            return (
                f"The selected segment has {k['total_customers']:,} customers, with {k['new_customers']:,} new and "
                f"{k['existing_customers']:,} existing customers. Retention is {k['retention_rate']}%, so the business should balance "
                "new acquisition with stronger engagement for existing customers. A good next step is comparing new customers against tier "
                "and transaction activity to identify which customers are becoming high-value relationships."
            )

        if topic == "portfolio":
            return (
                f"The filtered portfolio has {k['total_accounts']:,} accounts and {money(k['portfolio_value'])} in total balance. "
                f"Premium accounts represent {k['premium_rate']}% of this segment, with an average balance of {money(k['avg_balance'])}. "
                "If Premium concentration is high, monitor concentration risk; if it is low, this segment may be a good upgrade opportunity."
            )

        if topic == "cashflow":
            direction = "positive" if k["net_flow"] >= 0 else "negative"

            return (
                f"Deposits total {money(k['credit_total'])}, withdrawals total {money(k['debit_total'])}, and net flow is {money(k['net_flow'])}. "
                f"That creates a {direction} cash-flow position for the selected segment. The next step is reviewing transaction groups and "
                "customer/account tiers to understand where the movement is coming from."
            )

        if topic == "powerbi":
            return (
                "The next enhancement is to connect Snowflake directly to Power BI using the same dbt Gold Layer that powers FinPulse. "
                "This will let non-technical users explore customer growth, portfolio value, deposits, withdrawals, premium account movement, and retention without writing SQL. "
                "The AI Analyst layer can then summarize KPI movement, explain business changes in plain English, and recommend actions for leadership and operations users."
            )

        return "Use one of the insight buttons or review the filtered data summary below."

    st.markdown("#### ⚡ One-Click Insights")

    c1, c2, c3, c4 = st.columns(4)

    if c1.button("📈 Growth Analysis", use_container_width=True):
        st.info(rule_based_insight("growth"))

    if c2.button("💰 Portfolio Health", use_container_width=True):
        st.info(rule_based_insight("portfolio"))

    if c3.button("💳 Cash Flow", use_container_width=True):
        st.info(rule_based_insight("cashflow"))

    if c4.button("📈 Power BI Roadmap", use_container_width=True):
        st.info(rule_based_insight("powerbi"))

    st.markdown("---")
    st.markdown("#### 💬 Ask a Business Question")

    uq = st.text_input(
        "Your question:",
        placeholder="e.g. How many new customers are here exactly in the last week?",
        key="ai_question"
    )

    if uq and st.button("Analyze →"):
        q = uq.lower()

        if "last week" in q and "new customer" in q:
            date_col = CUST_LOADED_COL

            if date_col and date_col in FILTERED_CUSTOMERS.columns:
                temp_customers = FILTERED_CUSTOMERS.copy()
                temp_customers[date_col] = pd.to_datetime(temp_customers[date_col], errors="coerce")

                last_7_days = pd.Timestamp.now() - pd.Timedelta(days=7)

                last_week_new = temp_customers[
                    (temp_customers[FILTER_STATUS_COL] == "New Customer")
                    & (temp_customers[date_col] >= last_7_days)
                ]

                st.info(
                    f"There are **{len(last_week_new):,} new customers in the last 7 days** based on the active filters. "
                    f"The dashboard is checking the `{date_col}` field from the Snowflake Gold Customer table. "
                    "If this number looks lower than expected, verify whether this field represents customer creation date or pipeline loaded date."
                )
            else:
                st.info(
                    f"There are **{k['new_customers']:,} new customers** in the active filtered data. "
                    "I cannot calculate last-week customers exactly because a usable loaded or created date column was not found."
                )

        elif "growth" in q or "customer" in q or "retention" in q:
            st.info(rule_based_insight("growth"))

        elif "portfolio" in q or "premium" in q or "balance" in q:
            st.info(rule_based_insight("portfolio"))

        elif "cash" in q or "deposit" in q or "withdraw" in q or "transaction" in q:
            st.info(rule_based_insight("cashflow"))

        elif "power bi" in q or "powerbi" in q:
            st.info(rule_based_insight("powerbi"))

        else:
            st.info(
                f"For the active filters, there are {k['total_customers']:,} customers, "
                f"{k['total_accounts']:,} accounts, {k['total_transactions']:,} transactions, "
                f"and {money(k['portfolio_value'])} in portfolio value. Use the customer, account, "
                "and transaction tabs to drill into the exact records behind these numbers."
            )

    st.markdown("---")
    st.markdown("#### 📊 Data Summary — Active Filter Context")

    sum_df = pd.DataFrame({
        "Metric": [
            "Total Customers",
            "New Customers",
            "Existing Customers",
            "Total Accounts",
            "Premium Accounts",
            "Premium Rate",
            "Avg Balance",
            "Total Portfolio AUM",
            "Total Transactions",
            "Total Deposits",
            "Total Withdrawals",
            "Net Cash Flow",
        ],
        "Value": [
            f"{k['total_customers']:,}",
            f"{k['new_customers']:,}",
            f"{k['existing_customers']:,}",
            f"{k['total_accounts']:,}",
            f"{k['premium_accounts']:,}",
            f"{k['premium_rate']}%",
            money(k["avg_balance"]),
            money(k["portfolio_value"]),
            f"{k['total_transactions']:,}",
            money(k["credit_total"]),
            money(k["debit_total"]),
            money(k["net_flow"]),
        ],
    })

    st.dataframe(sum_df, use_container_width=True, hide_index=True)


# ══════════════════════════════════════
# PAGE 6: PIPELINE HEALTH
# ══════════════════════════════════════
elif page == "⚙️ Pipeline Health":
    page_header(
        "⚙️ Pipeline Health",
        "End-to-end monitoring of the banking data pipeline: PostgreSQL → Debezium CDC → Kafka → MinIO → Airflow → Snowflake → dbt → Streamlit, with planned Snowflake → Power BI and AI Analyst enhancements."
    )

    c1, c2, c3 = st.columns([1, 1, 0.5])

    with c1:
        ph_layer = st.selectbox(
            "Layer",
            ["All", "Bronze", "Silver", "Gold"],
            index=["All", "Bronze", "Silver", "Gold"].index(st.session_state.ph_layer),
            key="ph_layer"
        )

    with c2:
        ph_table = st.selectbox(
            "Table",
            ["All", "Customers", "Accounts", "Transactions"],
            index=["All", "Customers", "Accounts", "Transactions"].index(st.session_state.ph_table),
            key="ph_table"
        )

    with c3:
        st.write("")
        st.button("🔄 Reset", use_container_width=True, on_click=reset_pipeline_filters)

    show_active_filters({
        "Layer": ph_layer,
        "Table": ph_table,
    })

    st.markdown(
        f"""
        <div class="kpi-row">
            {kpi_card("🐘 PostgreSQL", "Source", "Banking OLTP tables", "blue")}
            {kpi_card("📨 Kafka", "Streaming", "CDC/event pipeline", "green")}
            {kpi_card("❄️ Snowflake", "Connected", "Analytics warehouse", "orange")}
            {kpi_card("🔄 dbt", "Gold Layer", "Business-ready models", "purple")}
        </div>
        """,
        unsafe_allow_html=True
    )

    all_tables = [
        ("RAW_CUSTOMERS", "BRONZE.RAW_CUSTOMERS", "Bronze", "Customers"),
        ("RAW_ACCOUNTS", "BRONZE.RAW_ACCOUNTS", "Bronze", "Accounts"),
        ("RAW_TRANSACTIONS", "BRONZE.RAW_TRANSACTIONS", "Bronze", "Transactions"),
        ("SILVER_CUSTOMERS", "BRONZE.SILVER_CUSTOMERS", "Silver", "Customers"),
        ("SILVER_ACCOUNTS", "BRONZE.SILVER_ACCOUNTS", "Silver", "Accounts"),
        ("SILVER_TRANSACTIONS", "BRONZE.SILVER_TRANSACTIONS", "Silver", "Transactions"),
        ("GOLD_CUSTOMERS", "BRONZE.GOLD_CUSTOMERS", "Gold", "Customers"),
        ("GOLD_ACCOUNTS", "BRONZE.GOLD_ACCOUNTS", "Gold", "Accounts"),
        ("GOLD_TRANSACTIONS", "BRONZE.GOLD_TRANSACTIONS", "Gold", "Transactions"),
    ]

    rows = []

    for name, table, layer, table_type in all_tables:
        if ph_layer != "All" and layer != ph_layer:
            continue

        if ph_table != "All" and table_type != ph_table:
            continue

        try:
            r = run_query(f"SELECT COUNT(*) AS C, MAX(LOADED_AT) AS LA FROM {table}")

            records = r["C"][0] if not r.empty else 0
            last_loaded = str(r["LA"][0]) if not r.empty and r["LA"][0] else "—"

            rows.append({
                "Table": name,
                "Layer": layer,
                "Type": table_type,
                "Records": records,
                "Last Loaded": last_loaded,
                "Status": "✅ Fresh" if records > 0 else "⚠️ Empty"
            })

        except Exception:
            rows.append({
                "Table": name,
                "Layer": layer,
                "Type": table_type,
                "Records": 0,
                "Last Loaded": "—",
                "Status": "❌ Error"
            })

    df_h = pd.DataFrame(rows)

    total_records = int(df_h["Records"].sum()) if not df_h.empty else 0
    fresh_tables = len(df_h[df_h["Status"].str.contains("Fresh")]) if not df_h.empty else 0

    st.markdown(
        f"""
        <div class="kpi-row">
            {kpi_card("Tables", str(len(df_h)), "Monitored", "blue")}
            {kpi_card("Fresh", str(fresh_tables), "Receiving data", "green")}
            {kpi_card("Records", f"{total_records:,}", "All selected layers", "orange")}
            {kpi_card("Warehouse", "Snowflake", "Dashboard source", "teal")}
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("#### 📋 Table Health")
    st.dataframe(df_h, use_container_width=True, hide_index=True)

    if not df_h.empty:
        st.download_button("📥 Export Report", df_h.to_csv(index=False), "health.csv", "text/csv")

    st.markdown("---")
    st.markdown("#### 📈 Records by Layer")

    if not df_h.empty:
        layer_summary = df_h.groupby("Layer")["Records"].sum().reset_index()

        st.plotly_chart(
            make_bar(
                layer_summary["Records"],
                layer_summary["Layer"],
                CHART_COLORS,
                layer_summary["Records"].tolist(),
                horizontal=True,
                height=250
            ),
            use_container_width=True
        )

    st.markdown("---")
    st.markdown("#### 🔧 Pipeline Architecture")

    cfg = pd.DataFrame({
        "Component": [
            "🐘 PostgreSQL",
            "🔄 Debezium CDC",
            "📨 Kafka",
            "🪣 MinIO / S3",
            "🌀 Apache Airflow",
            "❄️ Snowflake",
            "🔄 dbt",
            "🤖 AI Analyst",
            "📊 Streamlit FinPulse",
            "📈 Power BI",
            "🚀 GitHub Actions",
            "☁️ Google Cloud Run"
        ],
        "Status": [
            "✅ Source Active",
            "✅ Capturing Changes",
            "✅ Streaming Topics",
            "✅ Raw Landing Active",
            "✅ Orchestrating",
            "✅ Connected",
            "✅ Raw → Cleaned → Business Ready",
            "✅ Dashboard Insights Active",
            "✅ Dashboard Running",
            "🟡 Planned Enhancement",
            "✅ CI/CD Ready",
            "✅ Deployment Ready"
        ],
        "Details": [
            "Operational banking source database for customers, accounts, and transactions",
            "Captures row-level PostgreSQL changes using change data capture",
            "Streams customer, account, and transaction events into the data pipeline",
            "Stores raw landed event data before warehouse processing",
            "Schedules pipeline jobs and controls movement into Snowflake",
            "Central analytics warehouse used by dashboard and future BI tools",
            "Transforms raw records into cleaned and business-ready Gold models",
            "Provides rule-based business summaries and future natural-language insights",
            "Reads Snowflake Gold tables and displays KPIs, filters, charts, and health checks",
            "Future direct reporting layer for non-technical business users",
            "Supports automated testing and deployment workflow",
            "Hosts the FinPulse dashboard as a cloud-deployed application"
        ]
    })

    st.dataframe(cfg, use_container_width=True, hide_index=True)

    render_architecture_image()

    st.markdown("---")
    st.markdown("#### 🧩 Architecture Explanation")

    st.markdown(
        """
        <div class="arch-card">
            <h4>How the FinPulse data pipeline works</h4>
            <p>
                FinPulse starts with PostgreSQL as the source banking database. Debezium captures row-level changes using CDC,
                and Kafka streams customer, account, and transaction events into the pipeline. MinIO stores the raw landed data,
                while Apache Airflow controls orchestration and loading into Snowflake. Inside Snowflake, dbt transforms the data
                through raw, cleaned, and business-ready layers. Streamlit then reads from the final Gold Layer to display KPIs,
                customer intelligence, account analytics, transaction movement, AI-style summaries, and pipeline health.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    architecture_steps = pd.DataFrame({
        "Step": [
            "1", "2", "3", "4", "5", "6", "7", "8", "9", "10"
        ],
        "Layer": [
            "Source System",
            "CDC Capture",
            "Streaming",
            "Raw Storage",
            "Orchestration",
            "Data Warehouse",
            "Transformation",
            "AI Insights",
            "Dashboard",
            "Cloud Deployment"
        ],
        "Technology": [
            "PostgreSQL",
            "Debezium",
            "Kafka",
            "MinIO / S3",
            "Apache Airflow",
            "Snowflake",
            "dbt",
            "Cortex / AI Analyst",
            "Streamlit FinPulse",
            "Google Cloud Run"
        ],
        "Purpose": [
            "Stores source banking customer, account, and transaction records",
            "Captures inserts, updates, and deletes from PostgreSQL using CDC",
            "Streams source events into the pipeline",
            "Stores raw landed data before warehouse processing",
            "Schedules and controls the pipeline workflow",
            "Acts as the analytics warehouse for reporting and downstream tools",
            "Builds raw, cleaned, and business-ready models",
            "Generates business-friendly insights and explanations",
            "Displays KPIs, filters, charts, tables, and health checks",
            "Hosts the dashboard as a public cloud application"
        ]
    })

    st.dataframe(architecture_steps, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.markdown("#### 🚀 Planned Enhancement: Snowflake → Power BI + AI Analyst")

    future_df = pd.DataFrame({
        "Enhancement": [
            "Direct Snowflake to Power BI connection",
            "Executive-ready Power BI dashboards",
            "AI Analyst insight layer",
            "Natural language business questions",
            "Non-technical user experience"
        ],
        "Business Value": [
            "Power BI can read curated Snowflake Gold tables directly without manual exports",
            "Leadership can view customer growth, portfolio value, deposits, withdrawals, and retention in a familiar BI tool",
            "AI Analyst can summarize trends, explain KPI changes, and highlight action items",
            "Business users can ask questions like customer growth last week or premium account movement without SQL",
            "Makes the platform easier for operations, finance, and management teams to use"
        ],
        "Status": [
            "Planned",
            "Planned",
            "In Progress",
            "In Progress",
            "Planned"
        ]
    })

    st.dataframe(future_df, use_container_width=True, hide_index=True)

    st.markdown(
        """
        <div class="arch-card">
            <h4>Next implementation direction</h4>
            <p>
                The next professional improvement is to connect Snowflake directly with Power BI and expose the same dbt Gold Layer used by this Streamlit dashboard.
                Technical users can continue using FinPulse for pipeline validation and detailed monitoring, while non-technical users can consume the same trusted data
                through Power BI dashboards. The AI Analyst can then be enhanced to generate plain-English summaries, detect changes in customer activity,
                and recommend business actions from Snowflake-powered insights.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )