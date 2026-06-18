import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(page_title="Order Analysis Dashboard", layout="wide")

st.title("📊 Order Analysis Dashboard — Interactive Power BI Style")
st.markdown("Upload Excel/CSV or use the default local file. Filter, explore, and export data.")

uploaded = st.file_uploader("Upload Excel (.xlsx) or CSV", type=["xlsx", "csv"])

# try local fallback path used in your notebook
local_path = Path(r"C:\Users\gm.ppc\OneDrive - Atlas Export Enterprises\MD sir\LIVE REPORTS\PPC MIS FILES\Apm status.xlsx")
df = None
if uploaded is not None:
    try:
        if uploaded.name.lower().endswith('.csv'):
            df = pd.read_csv(uploaded)
        else:
            df = pd.read_excel(uploaded, engine="openpyxl")
    except Exception as e:
        st.error(f"Failed to read uploaded file: {e}")
elif local_path.exists():
    try:
        df = pd.read_excel(local_path, engine="openpyxl")
        st.info(f"Loaded local file: {local_path}")
    except Exception as e:
        st.error(f"Failed to read local file: {e}")

if df is None:
    st.stop()

# normalize columns
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

# suggest default columns present in notebook
default_cols = [
    'kora_planned','po_no','order_no','count','const','colour','product_name',
    'qty_in_mtrs','stitching_mtr','kora_received','bal._kora','balance','process_flow','kora_stage'
]

available = list(df.columns)
preselect = [c for c in default_cols if c in available]

with st.expander("📋 Column Selection", expanded=False):
    cols = st.multiselect("Select columns to keep for analysis", options=available, default=preselect)

if not cols:
    st.warning("Select at least one column to continue")
    st.stop()

df1 = df[cols].copy()

# Ensure numeric columns
numeric_cols = [c for c in ['qty_in_mtrs','stitching_mtr','kora_received','bal._kora','balance'] if c in df1.columns]
for c in numeric_cols:
    df1[c] = pd.to_numeric(df1[c], errors='coerce')

if 'order_no' not in df1.columns:
    st.warning('`order_no` column not found — dashboards require `order_no`.')
    st.stop()

df_summary = df1.groupby('order_no')[numeric_cols].sum().reset_index()

# ========== DASHBOARD TABS ==========
tab1, tab2, tab3, tab4 = st.tabs(["📊 Summary", "📈 Charts", "🔍 Filters & Details", "💾 Export"])

# TAB 1: Summary KPIs
with tab1:
    st.subheader("Key Performance Indicators")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Orders", df_summary['order_no'].nunique())
    with col2:
        if 'balance' in df_summary.columns:
            st.metric("Total Balance", f"₹ {df_summary['balance'].sum():,.0f}")
    with col3:
        if 'kora_received' in df_summary.columns:
            st.metric("Total Kora Received", f"{df_summary['kora_received'].sum():,.0f}")
    with col4:
        if 'qty_in_mtrs' in df_summary.columns:
            st.metric("Total Qty (Mtrs)", f"{df_summary['qty_in_mtrs'].sum():,.0f}")
    
    st.markdown("---")
    st.subheader("Data Preview")
    st.dataframe(df1.head(10), use_container_width=True)

# TAB 2: Interactive Charts (Power BI style)
with tab2:
    st.subheader("Interactive Visualizations")
    
    # Chart type selector
    chart_col1, chart_col2 = st.columns([1, 1])
    with chart_col1:
        top_n = st.slider("Top N orders to display", 5, 50, 20)
    with chart_col2:
        sort_by = st.selectbox("Sort by", options=numeric_cols if numeric_cols else ['order_no'])
    
    top = df_summary.sort_values(sort_by, ascending=False).head(top_n)
    
    # Chart 1: Bar chart
    if sort_by in df_summary.columns:
        fig1 = px.bar(top, x=sort_by, y='order_no', orientation='h', 
                      title=f'Top {top_n} Orders by {sort_by}', height=500, 
                      color=sort_by, color_continuous_scale='Viridis')
        st.plotly_chart(fig1, use_container_width=True)
    
    # Chart 2: Pie chart (if balance available)
    if 'balance' in df_summary.columns:
        pie_data = df_summary.sort_values('balance', ascending=False).head(10)
        fig2 = px.pie(pie_data, values='balance', names='order_no', 
                      title='Balance Distribution (Top 10 Orders)', height=500)
        st.plotly_chart(fig2, use_container_width=True)
    
    # Chart 3: Multi-line/Scatter plot
    if len(numeric_cols) >= 2:
        fig3 = px.scatter(df_summary, x='qty_in_mtrs' if 'qty_in_mtrs' in numeric_cols else numeric_cols[0],
                         y='balance' if 'balance' in numeric_cols else numeric_cols[1],
                         size='kora_received' if 'kora_received' in numeric_cols else numeric_cols[0],
                         hover_name='order_no', color='balance' if 'balance' in numeric_cols else numeric_cols[0],
                         title='Quantity vs Balance (bubble size = Kora Received)', height=500,
                         color_continuous_scale='Plasma')
        st.plotly_chart(fig3, use_container_width=True)
    
    # Chart 4: Comparison (side by side)
    cols_compare = [c for c in ['qty_in_mtrs','kora_received','balance'] if c in df_summary.columns]
    if len(cols_compare) >= 2:
        fig4 = px.bar(top, x='order_no', y=cols_compare, barmode='group',
                      title='Multi-column Comparison (Top Orders)', height=500)
        fig4.update_xaxes(title='Order No')
        st.plotly_chart(fig4, use_container_width=True)

# TAB 3: Filters & Detailed Data
with tab3:
    st.subheader("Filter & Explore Data")
    
    # Add filters
    filter_col1, filter_col2 = st.columns([1, 1])
    df1_filtered = df1.copy()
    
    def safe_multiselect(label, values):
        values = [v for v in pd.unique(values) if pd.notna(v)]
        if not values:
            return None
        default = values[:5]
        return st.multiselect(label, options=values, default=default)
    
    with filter_col1:
        if 'process_flow' in df1.columns:
            selected_flow = safe_multiselect("Process Flow", df1['process_flow'])
            if selected_flow is not None:
                df1_filtered = df1_filtered[df1_filtered['process_flow'].isin(selected_flow)]
    
    with filter_col2:
        if 'kora_stage' in df1.columns:
            selected_stage = safe_multiselect("Kora Stage", df1['kora_stage'])
            if selected_stage is not None:
                df1_filtered = df1_filtered[df1_filtered['kora_stage'].isin(selected_stage)]
    
    # Summary by selected filters
    if len(df1_filtered) > 0:
        st.markdown(f"**Showing {len(df1_filtered)} records** from {len(df1)} total")
        st.dataframe(df1_filtered, use_container_width=True, height=400)
        
        # Summary stats for filtered data
        st.subheader("Summary Stats (Filtered)")
        summary_stats = df1_filtered[numeric_cols].describe().T
        st.dataframe(summary_stats, use_container_width=True)
    else:
        st.warning("No data matches the selected filters.")

# TAB 4: Export & Download
with tab4:
    st.subheader("Export Data")
    
    export_col1, export_col2, export_col3 = st.columns(3)
    
    with export_col1:
        # Download full data
        csv_full = df1.to_csv(index=False).encode('utf-8')
        st.download_button('📥 Download Full Data (CSV)', 
                          data=csv_full, 
                          file_name='order_data_full.csv', 
                          mime='text/csv')
    
    with export_col2:
        # Download summary
        csv_summary = df_summary.to_csv(index=False).encode('utf-8')
        st.download_button('📥 Download Summary (CSV)', 
                          data=csv_summary, 
                          file_name='order_summary.csv', 
                          mime='text/csv')
    
    with export_col3:
        # Download as Excel
        try:
            from openpyxl import Workbook
            from io import BytesIO
            
            buffer = BytesIO()
            with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                df1.to_excel(writer, sheet_name='Full Data', index=False)
                df_summary.to_excel(writer, sheet_name='Summary', index=False)
            buffer.seek(0)
            st.download_button('📥 Download Excel', 
                              data=buffer.getvalue(), 
                              file_name='order_analysis.xlsx', 
                              mime='application/vnd.ms-excel')
        except:
            st.info("Excel export requires openpyxl library")
    
    st.markdown("---")
    st.markdown("### 🚀 Deploy Options\n**Streamlit Cloud** (Current) — Free, automatic updates from GitHub\n\n**Power BI / Tableau Integration** — For enterprise dashboards, export CSV and connect to Power BI Desktop or Tableau Public")

st.markdown("---")
st.markdown("Built with Streamlit. [Share this dashboard](https://streamlit.io/cloud) or [learn more](https://docs.streamlit.io)")
