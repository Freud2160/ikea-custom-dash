import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# ============================================
# PAGE CONFIG
# ============================================
st.set_page_config(
    page_title="IKEA Retail Dashboard",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================
# IKEA STYLING
# ============================================
st.markdown("""
<style>
    /* IKEA Colors */
    :root {
        --ikea-blue: #0058A3;
        --ikea-yellow: #FFDB00;
        --positive: #0A8A00;
        --negative: #CC0008;
    }

    /* Header */
    .main-header {
        background: linear-gradient(135deg, #0058A3 0%, #004080 100%);
        color: white;
        padding: 1.5rem 2rem;
        border-radius: 8px;
        margin-bottom: 1.5rem;
    }

    .main-header h1 {
        margin: 0;
        font-size: 1.75rem;
        font-weight: 700;
    }

    .main-header p {
        margin: 0.25rem 0 0 0;
        opacity: 0.9;
        font-size: 0.95rem;
    }

    /* KPI Cards */
    .kpi-card {
        background: white;
        border-radius: 8px;
        padding: 1.25rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        border-left: 4px solid #0058A3;
        height: 100%;
    }

    .kpi-card.yellow { border-left-color: #FFDB00; }
    .kpi-card.green { border-left-color: #0A8A00; }
    .kpi-card.purple { border-left-color: #9B59B6; }

    .kpi-label {
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        color: #666;
        margin-bottom: 0.5rem;
    }

    .kpi-value {
        font-size: 1.75rem;
        font-weight: 700;
        color: #111;
        line-height: 1.2;
    }

    .kpi-change {
        font-size: 0.85rem;
        font-weight: 600;
        margin-top: 0.5rem;
    }

    .kpi-change.positive { color: #0A8A00; }
    .kpi-change.negative { color: #CC0008; }

    /* Section headers */
    .section-header {
        background: #0058A3;
        color: white;
        padding: 0.75rem 1rem;
        border-radius: 6px;
        font-weight: 600;
        margin: 1.5rem 0 1rem 0;
    }

    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: #f8f9fa;
    }

    [data-testid="stSidebar"] h1 {
        color: #0058A3;
        font-size: 1.25rem;
    }

    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* Table styling */
    .dataframe {
        font-size: 0.85rem;
    }
</style>
""", unsafe_allow_html=True)

# ============================================
# LOAD DATA
# ============================================
@st.cache_data
def load_data():
    df = pd.read_csv('retail_customer_data.csv')
    df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
    # Filter out cancelled orders
    df = df[~df['InvoiceNo'].str.startswith('C', na=False)].copy()
    return df

df = load_data()

# ============================================
# SIDEBAR FILTERS
# ============================================
with st.sidebar:
    st.markdown("## 🏠 IKEA Analytics")
    st.markdown("---")

    # Year filter
    years = ['All'] + sorted(df['Year'].unique().tolist(), reverse=True)
    selected_year = st.selectbox('📅 Year', years, index=1)

    # Country filter
    countries = ['All'] + sorted(df['Country'].unique().tolist())
    selected_country = st.selectbox('🌍 Country', countries)

    # Category filter
    categories = ['All'] + sorted(df['Category'].unique().tolist())
    selected_category = st.selectbox('📦 Category', categories)

    # Segment filter
    segments = ['All'] + sorted(df['CustomerSegment'].unique().tolist())
    selected_segment = st.selectbox('👥 Customer Segment', segments)

    st.markdown("---")
    st.markdown("**Data Range:**")
    st.markdown(f"📊 {len(df):,} transactions")
    st.markdown(f"📆 {df['InvoiceDate'].min().strftime('%b %Y')} - {df['InvoiceDate'].max().strftime('%b %Y')}")

# ============================================
# FILTER DATA
# ============================================
filtered_df = df.copy()

if selected_year != 'All':
    filtered_df = filtered_df[filtered_df['Year'] == int(selected_year)]

if selected_country != 'All':
    filtered_df = filtered_df[filtered_df['Country'] == selected_country]

if selected_category != 'All':
    filtered_df = filtered_df[filtered_df['Category'] == selected_category]

if selected_segment != 'All':
    filtered_df = filtered_df[filtered_df['CustomerSegment'] == selected_segment]

# Get previous year data for comparison
if selected_year != 'All':
    prev_year = int(selected_year) - 1
    prev_df = df[df['Year'] == prev_year]
    if selected_country != 'All':
        prev_df = prev_df[prev_df['Country'] == selected_country]
    if selected_category != 'All':
        prev_df = prev_df[prev_df['Category'] == selected_category]
    if selected_segment != 'All':
        prev_df = prev_df[prev_df['CustomerSegment'] == selected_segment]
else:
    prev_df = pd.DataFrame()

# ============================================
# CALCULATE METRICS
# ============================================
revenue = filtered_df['TotalAmount'].sum()
orders = filtered_df['InvoiceNo'].nunique()
customers = filtered_df['CustomerID'].nunique()
items = filtered_df['Quantity'].sum()
aov = revenue / orders if orders > 0 else 0
loyalty_rate = filtered_df['LoyaltyMember'].mean() * 100 if len(filtered_df) > 0 else 0

# Previous period metrics
if len(prev_df) > 0:
    prev_revenue = prev_df['TotalAmount'].sum()
    prev_orders = prev_df['InvoiceNo'].nunique()
    prev_customers = prev_df['CustomerID'].nunique()
    prev_aov = prev_revenue / prev_orders if prev_orders > 0 else 0

    revenue_change = ((revenue - prev_revenue) / prev_revenue * 100) if prev_revenue > 0 else 0
    orders_change = ((orders - prev_orders) / prev_orders * 100) if prev_orders > 0 else 0
    customers_change = ((customers - prev_customers) / prev_customers * 100) if prev_customers > 0 else 0
    aov_change = ((aov - prev_aov) / prev_aov * 100) if prev_aov > 0 else 0
else:
    revenue_change = orders_change = customers_change = aov_change = 0

# ============================================
# HEADER
# ============================================
subtitle = "Global View"
if selected_country != 'All':
    subtitle = selected_country
if selected_category != 'All':
    subtitle += f" • {selected_category}"

st.markdown(f"""
<div class="main-header">
    <h1>Retail Performance Dashboard</h1>
    <p>{subtitle} | {selected_year if selected_year != 'All' else 'All Years'}</p>
</div>
""", unsafe_allow_html=True)

# ============================================
# KPI CARDS
# ============================================
def format_currency(value):
    if value >= 1_000_000:
        return f"${value/1_000_000:.2f}M"
    elif value >= 1_000:
        return f"${value/1_000:.1f}K"
    else:
        return f"${value:.2f}"

def render_kpi(label, value, change, color_class=""):
    change_class = "positive" if change >= 0 else "negative"
    change_sign = "+" if change >= 0 else ""
    arrow = "↗" if change >= 0 else "↘"

    return f"""
    <div class="kpi-card {color_class}">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-change {change_class}">{arrow} {change_sign}{change:.1f}% vs prev year</div>
    </div>
    """

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(render_kpi("Total Revenue", format_currency(revenue), revenue_change, ""), unsafe_allow_html=True)

with col2:
    st.markdown(render_kpi("Total Orders", f"{orders:,}", orders_change, "yellow"), unsafe_allow_html=True)

with col3:
    st.markdown(render_kpi("Active Customers", f"{customers:,}", customers_change, "green"), unsafe_allow_html=True)

with col4:
    st.markdown(render_kpi("Avg Order Value", format_currency(aov), aov_change, "purple"), unsafe_allow_html=True)

# ============================================
# CHARTS ROW 1
# ============================================
st.markdown('<div class="section-header">📈 Revenue Trends</div>', unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    # Monthly Revenue Trend
    monthly = filtered_df.groupby(['Year', 'Month'])['TotalAmount'].sum().reset_index()
    monthly['YearMonth'] = monthly['Year'].astype(str) + '-' + monthly['Month'].astype(str).str.zfill(2)

    fig = px.line(
        monthly,
        x='YearMonth',
        y='TotalAmount',
        color='Year',
        title='Monthly Revenue',
        labels={'TotalAmount': 'Revenue', 'YearMonth': 'Month'},
        color_discrete_sequence=['#0058A3', '#999999']
    )
    fig.update_layout(
        plot_bgcolor='white',
        yaxis_tickformat='$,.0f',
        legend_title_text='',
        height=350
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(showgrid=True, gridcolor='#eee')
    st.plotly_chart(fig, use_container_width=True)

with col2:
    # Revenue by Country
    country_rev = filtered_df.groupby('Country')['TotalAmount'].sum().sort_values(ascending=True).tail(8)

    fig = px.bar(
        x=country_rev.values,
        y=country_rev.index,
        orientation='h',
        title='Revenue by Country',
        labels={'x': 'Revenue', 'y': 'Country'},
        color_discrete_sequence=['#0058A3']
    )
    fig.update_layout(
        plot_bgcolor='white',
        xaxis_tickformat='$,.0f',
        height=350,
        showlegend=False
    )
    fig.update_xaxes(showgrid=True, gridcolor='#eee')
    fig.update_yaxes(showgrid=False)
    st.plotly_chart(fig, use_container_width=True)

# ============================================
# CHARTS ROW 2
# ============================================
col1, col2 = st.columns(2)

with col1:
    # Revenue by Category
    cat_rev = filtered_df.groupby('Category')['TotalAmount'].sum().sort_values(ascending=False)

    fig = px.pie(
        values=cat_rev.values,
        names=cat_rev.index,
        title='Revenue by Category',
        hole=0.4,
        color_discrete_sequence=['#0058A3', '#FFDB00', '#0A8A00', '#E07000', '#9B59B6', '#3498DB', '#1ABC9C']
    )
    fig.update_layout(height=350)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    # Revenue by Segment
    seg_rev = filtered_df.groupby('CustomerSegment')['TotalAmount'].sum().sort_values(ascending=False)

    fig = px.pie(
        values=seg_rev.values,
        names=seg_rev.index,
        title='Revenue by Customer Segment',
        color_discrete_sequence=['#0058A3', '#4A4A4A', '#C4A600', '#0A8A00', '#E07000']
    )
    fig.update_layout(height=350)
    st.plotly_chart(fig, use_container_width=True)

# ============================================
# TOP PRODUCTS TABLE
# ============================================
st.markdown('<div class="section-header">🏆 Top Products</div>', unsafe_allow_html=True)

products = filtered_df.groupby('Description').agg({
    'TotalAmount': 'sum',
    'Quantity': 'sum',
    'InvoiceNo': 'nunique'
}).sort_values('TotalAmount', ascending=False).head(10).reset_index()

products.columns = ['Product', 'Revenue', 'Units Sold', 'Orders']
products['Avg Price'] = products['Revenue'] / products['Units Sold']

# Format columns
products['Revenue'] = products['Revenue'].apply(lambda x: f"${x:,.2f}")
products['Units Sold'] = products['Units Sold'].apply(lambda x: f"{x:,}")
products['Orders'] = products['Orders'].apply(lambda x: f"{x:,}")
products['Avg Price'] = products['Avg Price'].apply(lambda x: f"${x:.2f}")

st.dataframe(
    products,
    use_container_width=True,
    hide_index=True,
    column_config={
        "Product": st.column_config.TextColumn("Product", width="medium"),
        "Revenue": st.column_config.TextColumn("Revenue", width="small"),
        "Units Sold": st.column_config.TextColumn("Units Sold", width="small"),
        "Orders": st.column_config.TextColumn("Orders", width="small"),
        "Avg Price": st.column_config.TextColumn("Avg Price", width="small"),
    }
)

# ============================================
# FOOTER
# ============================================
st.markdown("---")
st.markdown(
    f"<p style='text-align: center; color: #666; font-size: 0.8rem;'>"
    f"Dashboard generated by Claude | Data: {len(filtered_df):,} filtered transactions | "
    f"Last updated: {datetime.now().strftime('%B %d, %Y')}</p>",
    unsafe_allow_html=True
)
