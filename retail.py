"""
Retail Store Performance Dashboard
-----------------------------------
A single-file Streamlit application with:
  - A Start/Welcome page
  - A Menu (sidebar navigation) that switches "pages" inside the SAME tab
    using st.session_state (no multipage folder structure needed)
  - Dataset upload (CSV / Excel), with automatic detection of useful columns
  - Dataset download as an Excel file
  - Ability to remove the uploaded dataset (reverts to built-in sample data)
  - Several performance graphs (Plotly) that update live with the uploaded data
  - A dark, professional theme

Run with:
    streamlit run retail_dashboard.py
"""

import io
from datetime import datetime

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# =========================================================================
# 1. PAGE CONFIG  (must be the first Streamlit command)
# =========================================================================
st.set_page_config(
    page_title="Retail Store Performance Dashboard",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# =========================================================================
# 2. PURPLE GRADIENT THEME (custom CSS)
# =========================================================================
DARK_CSS = """
<style>
:root{
    --bg-main:#f6f1ff;
    --bg-panel:#efe5ff;
    --bg-card:#ffffff;
    --accent:#7c3aed;
    --accent-2:#a855f7;
    --text-main:#2e1b47;
    --text-muted:#5f4b75;
    --border:#d9c9ff;
}

/* App background */
.stApp{
    background: linear-gradient(135deg, #f8f3ff 0%, #f2e8ff 100%);
    color: var(--text-main);
}

/* Sidebar */
section[data-testid="stSidebar"]{
    background: linear-gradient(180deg, #f0e7ff 0%, #e7dbff 100%);
    border-right: 1px solid var(--border);
}
section[data-testid="stSidebar"] *{
    color: var(--text-main) !important;
}

/* Headings */
h1, h2, h3, h4, h5, h6{
    color: var(--text-main) !important;
    font-family: 'Segoe UI', 'Trebuchet MS', sans-serif;
}

/* Metric cards */
div[data-testid="stMetric"]{
    background: linear-gradient(135deg, #ffffff 0%, #f5edff 100%);
    border: 1px solid var(--border);
    padding: 16px 12px;
    border-radius: 14px;
    box-shadow: 0 4px 16px rgba(124, 58, 237, 0.08);
}
div[data-testid="stMetricValue"]{
    color: var(--accent) !important;
}
div[data-testid="stMetricLabel"]{
    color: var(--text-muted) !important;
}

/* Buttons */
.stButton>button, .stDownloadButton>button{
    background: linear-gradient(135deg, var(--accent) 0%, var(--accent-2) 100%);
    color: #ffffff;
    border: none;
    border-radius: 10px;
    font-weight: 600;
    padding: 0.55em 1.2em;
    transition: 0.2s;
}
.stButton>button:hover, .stDownloadButton>button:hover{
    background: linear-gradient(135deg, #6d28d9 0%, #9333ea 100%);
    color: white;
}

/* Dataframes / tables */
div[data-testid="stDataFrame"]{
    border: 1px solid var(--border);
    border-radius: 8px;
}

/* Expanders / containers */
div[data-testid="stExpander"]{
    background-color: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 10px;
}

/* File uploader */
section[data-testid="stFileUploaderDropzone"]{
    background: linear-gradient(135deg, #ffffff 0%, #f5edff 100%);
    border: 1px dashed var(--border);
    color: var(--text-main);
}
section[data-testid="stFileUploaderDropzone"] *{
    color: var(--text-main) !important;
}
section[data-testid="stFileUploaderDropzone"] button,
section[data-testid="stFileUploaderDropzone"] [data-testid="stBaseButton-primary"]{
    background: linear-gradient(135deg, var(--accent) 0%, var(--accent-2) 100%) !important;
    color: #ffffff !important;
}

/* Upload widget labels */
[data-testid="stFileUploader"] label,
[data-testid="stFileUploader"] .st-emotion-cache-1wmy9hl,
[data-testid="stFileUploader"] .st-emotion-cache-1v0mbdj{
    color: var(--text-main) !important;
}

/* Horizontal rule */
hr{
    border-color: var(--border);
}

/* Custom hero box */
.hero-box{
    background: linear-gradient(135deg, #ffffff 0%, #f2e7ff 100%);
    border: 1px solid var(--border);
    border-radius: 22px;
    padding: 40px;
    text-align: center;
    margin-bottom: 20px;
    box-shadow: 0 8px 24px rgba(124, 58, 237, 0.12);
}
.hero-box h1{
    font-size: 2.4em;
    margin-bottom: 0.25em;
    font-family: 'Georgia', 'Times New Roman', serif;
}
.hero-box p{
    color: var(--text-muted);
    font-size: 1.1em;
    max-width: 760px;
    margin: 0 auto 12px auto;
    line-height: 1.6;
}

/* Intro cards */
.intro-card{
    background-color: rgba(255,255,255,0.92);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 16px 18px;
    margin-bottom: 14px;
    box-shadow: 0 3px 10px rgba(124, 58, 237, 0.06);
}
.intro-card h3{
    margin-bottom: 6px;
    color: var(--text-main) !important;
}
.intro-card p{
    color: var(--text-muted);
    margin-bottom: 0;
}

/* Feature card */
.feature-card{
    background: linear-gradient(135deg, #ffffff 0%, #f4ebff 100%);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 18px;
    min-height: 170px;
    margin-bottom: 16px;
    text-align: center;
    box-shadow: 0 6px 18px rgba(124, 58, 237, 0.08);
}
.feature-card .icon{
    font-size: 2rem;
    margin-bottom: 8px;
}
.feature-card h4{
    margin-bottom: 6px;
    color: var(--text-main) !important;
}
.feature-card p{
    color: var(--text-muted);
    font-size: 0.95rem;
}

/* Badge */
.badge{
    display:inline-block;
    background: linear-gradient(135deg, #ede2ff 0%, #f7f1ff 100%);
    color: var(--accent);
    padding: 6px 12px;
    border-radius: 20px;
    font-size: 0.86em;
    margin: 4px;
    border: 1px solid rgba(124,58,237,0.18);
}
</style>
"""
st.markdown(DARK_CSS, unsafe_allow_html=True)

# Plotly defaults so charts match the purple theme
PLOTLY_TEMPLATE = "plotly_white"
PLOTLY_BG = "#ffffff"
PLOTLY_PAPER = "#f7f1ff"


def style_fig(fig: go.Figure, title: str = "") -> go.Figure:
    """Apply consistent purple gradient styling to a Plotly figure."""
    fig.update_layout(
        template=PLOTLY_TEMPLATE,
        plot_bgcolor=PLOTLY_BG,
        paper_bgcolor=PLOTLY_PAPER,
        font=dict(color="#2e1b47"),
        title=dict(text=title, x=0.02, xanchor="left", font=dict(size=18)),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
        margin=dict(l=30, r=20, t=60, b=30),
    )
    fig.update_xaxes(
        gridcolor="#cdb7ff",
        zerolinecolor="#6d28d9",
        linecolor="#6d28d9",
        tickfont=dict(color="#2e1b47"),
        title_font=dict(color="#2e1b47"),
    )
    fig.update_yaxes(
        gridcolor="#cdb7ff",
        zerolinecolor="#6d28d9",
        linecolor="#6d28d9",
        tickfont=dict(color="#2e1b47"),
        title_font=dict(color="#2e1b47"),
    )
    fig.update_traces(textfont=dict(color="#2e1b47"))
    return fig


# =========================================================================
# 3. SAMPLE / DEFAULT DATA
# =========================================================================
REQUIRED_COLUMNS = [
    "Date", "Store", "Region", "Category", "Product",
    "UnitsSold", "Revenue", "Profit", "CustomerCount",
]


@st.cache_data
def generate_sample_data(seed: int = 42) -> pd.DataFrame:
    """Generate a realistic sample retail performance dataset."""
    rng = np.random.default_rng(seed)

    stores = ["Store A", "Store B", "Store C", "Store D", "Store E"]
    regions = {"Store A": "North", "Store B": "South", "Store C": "East",
               "Store D": "West", "Store E": "North"}
    categories = ["Electronics", "Apparel", "Groceries", "Home & Living", "Beauty"]
    products = {
        "Electronics": ["Headphones", "Smartphone", "Laptop", "Smartwatch"],
        "Apparel": ["T-Shirt", "Jeans", "Jacket", "Sneakers"],
        "Groceries": ["Snacks", "Beverages", "Dairy", "Bakery"],
        "Home & Living": ["Cookware", "Furniture", "Decor", "Bedding"],
        "Beauty": ["Skincare", "Makeup", "Haircare", "Fragrance"],
    }

    dates = pd.date_range(end=pd.Timestamp.today().normalize(), periods=180, freq="D")

    rows = []
    for date in dates:
        n_transactions = rng.integers(15, 30)
        for _ in range(n_transactions):
            store = rng.choice(stores)
            category = rng.choice(categories)
            product = rng.choice(products[category])
            units = int(rng.integers(1, 25))
            unit_price = float(rng.uniform(8, 250))
            revenue = round(units * unit_price, 2)
            margin = rng.uniform(0.12, 0.42)
            profit = round(revenue * margin, 2)
            customers = int(rng.integers(1, units + 3))

            rows.append({
                "Date": date,
                "Store": store,
                "Region": regions[store],
                "Category": category,
                "Product": product,
                "UnitsSold": units,
                "Revenue": revenue,
                "Profit": profit,
                "CustomerCount": customers,
            })

    df = pd.DataFrame(rows)
    return df


def coerce_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """Try to standardise an uploaded dataset: parse dates, numeric columns,
    fill any missing required columns gracefully instead of crashing."""
    df = df.copy()

    # Normalise column names (strip spaces)
    df.columns = [str(c).strip() for c in df.columns]

    # Try to find a date column if "Date" isn't present
    if "Date" not in df.columns:
        for c in df.columns:
            if "date" in c.lower():
                df.rename(columns={c: "Date"}, inplace=True)
                break

    if "Date" in df.columns:
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

    # Ensure numeric columns are numeric
    for col in ["UnitsSold", "Revenue", "Profit", "CustomerCount"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # Fill any missing required columns with safe defaults so the app
    # never crashes, while informing the user via a warning later.
    for col in REQUIRED_COLUMNS:
        if col not in df.columns:
            if col == "Date":
                df[col] = pd.Timestamp.today().normalize()
            elif col in ["UnitsSold", "Revenue", "Profit", "CustomerCount"]:
                df[col] = 0
            else:
                df[col] = "Unknown"

    # Drop rows where Date failed to parse entirely (if any)
    df = df.dropna(subset=["Date"])

    return df


def to_excel_bytes(df: pd.DataFrame) -> bytes:
    """Convert a dataframe into in-memory Excel bytes for download."""
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        df.to_excel(writer, index=False, sheet_name="Retail Data")
        workbook = writer.book
        worksheet = writer.sheets["Retail Data"]
        header_format = workbook.add_format({
            "bold": True, "bg_color": "#1c2128", "font_color": "#e6edf3", "border": 1
        })
        for col_num, value in enumerate(df.columns.values):
            worksheet.write(0, col_num, value, header_format)
            worksheet.set_column(col_num, col_num, 16)
    return output.getvalue()


# =========================================================================
# 4. SESSION STATE INITIALISATION
# =========================================================================
if "page" not in st.session_state:
    st.session_state.page = "start"          # start | menu pages
if "dataset" not in st.session_state:
    st.session_state.dataset = None           # None => using sample data
if "uploaded_filename" not in st.session_state:
    st.session_state.uploaded_filename = None
if "upload_warning" not in st.session_state:
    st.session_state.upload_warning = None


def get_active_dataframe() -> pd.DataFrame:
    """Return whichever dataframe should currently drive the dashboard."""
    if st.session_state.dataset is not None:
        return st.session_state.dataset
    return generate_sample_data()


def go_to(page_key: str):
    st.session_state.page = page_key


def render_return_button(target_page: str, label: str = "↩️ Return"):
    if st.button(label, use_container_width=False):
        go_to(target_page)


# =========================================================================
# 5. SIDEBAR — MENU NAVIGATION (always visible once past start page)
# =========================================================================
def render_sidebar():
    st.caption("")


def render_start_page():
    st.markdown(
        """
        <div class="hero-box">
            <h1>✨ Retail Insight Studio</h1>
            <p>Welcome to a refined retail analytics experience designed to turn business data into clear, confident decisions. Explore sales, store performance, customer patterns, and product success in a calm, elegant workspace.</p>
            <div style="margin-top:16px;">
                <span class="badge">Interactive Dashboard</span>
                <span class="badge">Retail Analytics</span>
                <span class="badge">Excel Ready</span>
                <span class="badge">Smart Insights</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="intro-card" style="padding:28px; text-align:center;">
            <p>Step into a refined retail analytics experience where every metric is presented with clarity, elegance, and purpose. Enter the main menu to explore sales trends, store performance, product insights, and dataset tools in a beautifully organized workspace.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button("🚀 Go to Main Menu", use_container_width=True):
        go_to("hub")


def render_hub_page():
    st.markdown(
        """
        <div class="hero-box">
            <h1>🧭 Main Site</h1>
            <p>Select a feature card below to open its dedicated page and explore the dashboard in a more focused way.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button("↩️ Return to Intro", use_container_width=False):
        go_to("start")

    st.write("")
    feature_items = [
        ("overview", "📊 Overview", "See the big picture with revenue, profit, and trend snapshots."),
        ("sales", "💰 Sales Performance", "Analyze sales trends, categories, and customer activity."),
        ("stores", "🏬 Store Comparison", "Compare stores and regions side by side."),
        ("products", "📦 Product Insights", "Spot your top-performing products and categories."),
        ("data", "🗂️ Dataset Manager", "Upload your own data, remove it, or export the current dataset."),
    ]

    st.markdown(
        """
        <div class="intro-card" style="padding:16px 18px; margin-bottom:16px;">
            <h3>✨ Main Menu</h3>
            <p>Select a feature card below to explore the dashboard. Upload and manage your dataset from the data section whenever you’re ready.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cols = st.columns(2)
    for idx, (key, title, desc) in enumerate(feature_items):
        with cols[idx % 2]:
            st.markdown(
                f"""
                <div class="feature-card">
                    <div class="icon">{title.split()[0]}</div>
                    <h4>{title}</h4>
                    <p>{desc}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button(title, key=f"hub_{key}", use_container_width=True):
                go_to(key)


def render_overview_page():
    render_return_button("hub", "↩️ Return to Main Hub")
    st.title("📊 Overview")
    df = get_active_dataframe()

    if st.session_state.upload_warning:
        st.warning(st.session_state.upload_warning)

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Revenue", f"${df['Revenue'].sum():,.0f}")
    k2.metric("Total Profit", f"${df['Profit'].sum():,.0f}")
    k3.metric("Units Sold", f"{int(df['UnitsSold'].sum()):,}")
    avg_margin = (df["Profit"].sum() / df["Revenue"].sum() * 100) if df["Revenue"].sum() else 0
    k4.metric("Avg. Profit Margin", f"{avg_margin:.1f}%")

    st.markdown("---")

    category_summary = (
        df.groupby("Category")
        .agg(Revenue=("Revenue", "sum"), Profit=("Profit", "sum"), UnitsSold=("UnitsSold", "sum"))
        .reset_index()
        .sort_values("Revenue", ascending=False)
    )
    product_summary = (
        df.groupby("Product")
        .agg(Revenue=("Revenue", "sum"), UnitsSold=("UnitsSold", "sum"), Profit=("Profit", "sum"))
        .reset_index()
        .sort_values("Revenue", ascending=False)
    )
    store_perf = df.groupby("Store")[["Revenue", "Profit", "UnitsSold"]].sum().reset_index().sort_values(
        "Revenue", ascending=False
    )

    top_store = store_perf.iloc[0]["Store"] if not store_perf.empty else "N/A"
    top_category = category_summary.iloc[0]["Category"] if not category_summary.empty else "N/A"
    top_product = product_summary.iloc[0]["Product"] if not product_summary.empty else "N/A"

    summary_col1, summary_col2, summary_col3 = st.columns(3)
    with summary_col1:
        st.metric("Top Store", top_store)
    with summary_col2:
        st.metric("Top Category", top_category)
    with summary_col3:
        st.metric("Top Product", top_product)

    st.info(
        f"Performance snapshot: {top_store} is leading revenue generation, while {top_category} is the strongest category and {top_product} stands out as the most valuable product line."
    )

    st.markdown("---")

    left, right = st.columns((2, 1))

    with left:
        st.markdown("### Weekly Revenue & Profit Trend")
        trend = df.groupby(pd.Grouper(key="Date", freq="W"))[["Revenue", "Profit"]].sum().reset_index()
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=trend["Date"], y=trend["Revenue"], mode="lines+markers",
                                  name="Revenue", line=dict(color="#7c3aed", width=3), marker=dict(size=6, color="#7c3aed")))
        fig.add_trace(go.Scatter(x=trend["Date"], y=trend["Profit"], mode="lines+markers",
                                  name="Profit", line=dict(color="#2563eb", width=3), marker=dict(size=6, color="#2563eb")))
        fig.update_layout(hovermode="x unified")
        fig = style_fig(fig, "Weekly Revenue & Profit Trend")
        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.markdown("### Revenue Share by Category")
        cat_rev = category_summary[["Category", "Revenue"]].copy()
        fig2 = px.pie(cat_rev, names="Category", values="Revenue", hole=0.45,
                      color_discrete_sequence=px.colors.sequential.Purples_r)
        fig2.update_traces(textinfo="percent+label", textposition="inside")
        fig2 = style_fig(fig2, "Revenue Share by Category")
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("---")
    st.markdown("### Revenue & Profit by Store")
    fig3 = px.bar(store_perf, x="Store", y=["Revenue", "Profit"], barmode="group",
                  color_discrete_sequence=["#7c3aed", "#2563eb"])
    fig3.update_traces(texttemplate="%{y:,.0f}", textposition="outside")
    fig3 = style_fig(fig3, "Revenue & Profit by Store")
    st.plotly_chart(fig3, use_container_width=True)

    st.markdown("---")
    detail_col1, detail_col2 = st.columns(2)
    with detail_col1:
        st.markdown("#### Category Breakdown")
        st.dataframe(category_summary.head(10), hide_index=True, use_container_width=True)
    with detail_col2:
        st.markdown("#### Top Products")
        st.dataframe(product_summary.head(10), hide_index=True, use_container_width=True)


# =========================================================================
# 8. SALES PERFORMANCE PAGE
# =========================================================================
def render_sales_page():
    render_return_button("hub", "↩️ Return to Main Hub")
    st.title("💰 Sales Performance")
    df = get_active_dataframe()

    with st.expander("🔍 Filters", expanded=True):
        f1, f2, f3 = st.columns(3)
        with f1:
            regions = ["All"] + sorted(df["Region"].dropna().unique().tolist())
            sel_region = st.selectbox("Region", regions)
        with f2:
            stores = ["All"] + sorted(df["Store"].dropna().unique().tolist())
            sel_store = st.selectbox("Store", stores)
        with f3:
            min_date, max_date = df["Date"].min(), df["Date"].max()
            date_range = st.date_input("Date range", value=(min_date, max_date))

    filtered = df.copy()
    if sel_region != "All":
        filtered = filtered[filtered["Region"] == sel_region]
    if sel_store != "All":
        filtered = filtered[filtered["Store"] == sel_store]
    if isinstance(date_range, tuple) and len(date_range) == 2:
        start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
        filtered = filtered[(filtered["Date"] >= start) & (filtered["Date"] <= end)]

    if filtered.empty:
        st.warning("No data matches the selected filters. Try widening your selection.")
        return

    k1, k2, k3 = st.columns(3)
    k1.metric("Revenue", f"${filtered['Revenue'].sum():,.0f}")
    k2.metric("Profit", f"${filtered['Profit'].sum():,.0f}")
    k3.metric("Customers", f"{int(filtered['CustomerCount'].sum()):,}")

    st.markdown("---")

    st.markdown("### Daily Revenue Trend")
    daily = filtered.groupby(pd.Grouper(key="Date", freq="D"))["Revenue"].sum().reset_index()
    fig = px.area(daily, x="Date", y="Revenue", color_discrete_sequence=["#3ba9ff"])
    fig = style_fig(fig, "Daily Revenue Trend")
    st.plotly_chart(fig, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("### Revenue by Category")
        cat = filtered.groupby("Category")["Revenue"].sum().reset_index().sort_values("Revenue", ascending=True)
        fig2 = px.bar(cat, x="Revenue", y="Category", orientation="h",
                       color="Revenue", color_continuous_scale="Purples")
        fig2 = style_fig(fig2, "Revenue by Category")
        st.plotly_chart(fig2, use_container_width=True)

    with c2:
        st.markdown("### Monthly Customer Footfall")
        monthly = filtered.groupby(pd.Grouper(key="Date", freq="ME"))["CustomerCount"].sum().reset_index()
        fig3 = px.bar(monthly, x="Date", y="CustomerCount", color_discrete_sequence=["#2563eb"])
        fig3 = style_fig(fig3, "Monthly Customer Footfall")
        st.plotly_chart(fig3, use_container_width=True)

    st.markdown("---")
    st.markdown("#### Filtered Data Preview")
    st.dataframe(filtered.sort_values("Date", ascending=False).head(200), use_container_width=True)


# =========================================================================
# 9. STORE COMPARISON PAGE
# =========================================================================
def render_stores_page():
    render_return_button("hub", "↩️ Return to Main Hub")
    st.title("🏬 Store Comparison")
    df = get_active_dataframe()

    store_summary = df.groupby("Store").agg(
        Revenue=("Revenue", "sum"),
        Profit=("Profit", "sum"),
        UnitsSold=("UnitsSold", "sum"),
        Customers=("CustomerCount", "sum"),
    ).reset_index()
    store_summary["ProfitMargin (%)"] = (store_summary["Profit"] / store_summary["Revenue"] * 100).round(1)
    store_summary = store_summary.sort_values("Revenue", ascending=False)

    st.dataframe(store_summary, use_container_width=True)

    st.markdown("---")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("### Revenue by Store")
        fig = px.bar(store_summary, x="Store", y="Revenue", color="Store",
                      color_discrete_sequence=px.colors.qualitative.Pastel)
        fig = style_fig(fig, "Revenue by Store")
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.markdown("### Units Sold vs Profit Margin")
        fig2 = px.scatter(store_summary, x="UnitsSold", y="ProfitMargin (%)", size="Revenue",
                           color="Store", color_discrete_sequence=px.colors.qualitative.Pastel)
        fig2 = style_fig(fig2, "Units Sold vs Profit Margin")
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("---")
    st.markdown("### Revenue by Region")
    region_summary = df.groupby("Region")["Revenue"].sum().reset_index()
    fig3 = px.bar(region_summary.sort_values("Revenue"), x="Revenue", y="Region", orientation="h",
                   color="Revenue", color_continuous_scale="Purples")
    fig3 = style_fig(fig3, "Revenue by Region")
    st.plotly_chart(fig3, use_container_width=True)


# =========================================================================
# 10. PRODUCT INSIGHTS PAGE
# =========================================================================
def render_products_page():
    render_return_button("hub", "↩️ Return to Main Hub")
    st.title("📦 Product Insights")
    df = get_active_dataframe()

    top_products = df.groupby("Product").agg(
        Revenue=("Revenue", "sum"),
        UnitsSold=("UnitsSold", "sum"),
        Profit=("Profit", "sum"),
    ).reset_index().sort_values("Revenue", ascending=False).head(15)

    st.markdown("### Top Products by Revenue")
    fig = px.bar(top_products.sort_values("Revenue"), x="Revenue", y="Product", orientation="h",
                  color="Revenue", color_continuous_scale="Purples")
    fig = style_fig(fig, "Top 15 Products by Revenue")
    st.plotly_chart(fig, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("### Top Products by Units Sold")
        fig2 = px.bar(top_products.sort_values("UnitsSold"), x="UnitsSold", y="Product", orientation="h",
                       color="UnitsSold", color_continuous_scale="Blues")
        fig2 = style_fig(fig2, "Top Products by Units Sold")
        st.plotly_chart(fig2, use_container_width=True)

    with c2:
        st.markdown("### Profit Funnel by Category")
        cat_profit = df.groupby("Category")["Profit"].sum().reset_index().sort_values("Profit", ascending=False)
        fig3 = px.funnel(cat_profit, x="Profit", y="Category", color_discrete_sequence=["#7c3aed"])
        fig3 = style_fig(fig3, "Profit Funnel by Category")
        st.plotly_chart(fig3, use_container_width=True)

    st.markdown("---")
    st.markdown("#### Product-Level Data")
    st.dataframe(top_products, use_container_width=True)


def render_data_page():
    render_return_button("hub", "↩️ Return to Main Hub")
    st.title("🗂️ Manage Dataset")

    st.markdown(
        """
        Upload your own retail dataset (CSV or Excel) to power the entire dashboard.
        Expected columns (case-insensitive, extra columns are fine):
        """
    )
    st.code(", ".join(REQUIRED_COLUMNS), language="text")

    uploaded_file = st.file_uploader(
        "Upload CSV or Excel file", type=["csv", "xlsx", "xls"], accept_multiple_files=False
    )

    if uploaded_file is not None:
        try:
            if uploaded_file.name.lower().endswith(".csv"):
                raw_df = pd.read_csv(uploaded_file)
            else:
                raw_df = pd.read_excel(uploaded_file)

            if raw_df.empty:
                st.error("The uploaded file appears to be empty. Please upload a valid dataset.")
            else:
                missing_cols = [c for c in REQUIRED_COLUMNS if c not in
                                 [col.strip() for col in raw_df.columns]]
                clean_df = coerce_dataset(raw_df)

                st.session_state.dataset = clean_df
                st.session_state.uploaded_filename = uploaded_file.name
                st.session_state.upload_warning = (
                    f"Some expected columns were missing and filled with defaults: "
                    f"{', '.join(missing_cols)}." if missing_cols else None
                )

                st.success(f"✅ '{uploaded_file.name}' uploaded and applied to the dashboard!")
                if st.session_state.upload_warning:
                    st.warning(st.session_state.upload_warning)

        except Exception as e:
            st.error(f"⚠️ Could not process the uploaded file. Please check the format. Details: {e}")

    st.markdown("---")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🗑️ Remove Uploaded Dataset", use_container_width=True):
            st.session_state.dataset = None
            st.session_state.uploaded_filename = None
            st.session_state.upload_warning = None
            st.success("Uploaded dataset removed. Reverted to built-in sample data.")
            st.rerun()

    with col2:
        active_df = get_active_dataframe()
        excel_bytes = to_excel_bytes(active_df)
        st.download_button(
            label="⬇️ Download Current Dataset (Excel)",
            data=excel_bytes,
            file_name=f"retail_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )

    st.markdown("---")
    st.markdown("#### Current Active Data Preview")
    st.dataframe(get_active_dataframe().head(100), use_container_width=True)
    st.caption(f"Total rows in active dataset: {len(get_active_dataframe()):,}")

PAGE_RENDERERS = {
    "overview": render_overview_page,
    "sales": render_sales_page,
    "stores": render_stores_page,
    "products": render_products_page,
    "data": render_data_page,
}

if st.session_state.page == "start":
    render_start_page()
elif st.session_state.page == "hub":
    render_hub_page()
else:
    renderer = PAGE_RENDERERS.get(st.session_state.page, render_overview_page)
    renderer()
