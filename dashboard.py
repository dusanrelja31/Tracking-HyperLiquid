"""
Hyperliquid Vault Dashboard - Web UI with Charts
Interactive web dashboard similar to Hyperliquid homepage
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import time
from datetime import datetime
from hyperliquid_api_example import HyperliquidAPI

# Page configuration
st.set_page_config(
    page_title="Hyperliquid Vault Dashboard",
    page_icon="🏆",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern, clean design
st.markdown("""
<style>
    /* Main background - Clean dark theme */
    .main {
        background: linear-gradient(135deg, #f5f7fa 0%, #e8ecf1 100%);
        color: #2b4c7e;
    }
    
    /* Metric cards - Modern glass morphism */
    .stMetric {
        background: rgba(255, 255, 255, 0.9);
        backdrop-filter: blur(10px);
        padding: 20px;
        border-radius: 12px;
        border: 1px solid rgba(88, 166, 255, 0.3);
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
        transition: transform 0.2s;
    }
    .stMetric:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(88, 166, 255, 0.3);
    }
    .stMetric label {
        color: #2b4c7e !important;
        font-weight: 500 !important;
        font-size: 0.9em !important;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .stMetric [data-testid="stMetricValue"] {
        color: #58a6ff !important;
        font-weight: 700 !important;
        font-size: 1.8em !important;
    }
    
    /* Headings - Modern and clean */
    h1 {
        color: #ffffff !important;
        font-weight: 800 !important;
        font-size: 2.5em !important;
        margin-bottom: 1rem !important;
        background: linear-gradient(90deg, #58a6ff, #7ee787);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    h2 {
        color: #58a6ff !important;
        font-weight: 700 !important;
        font-size: 1.8em !important;
        margin: 1.5rem 0 1rem 0 !important;
        padding-left: 12px;
        border-left: 4px solid #58a6ff;
    }
    
    h3 {
        color: #2b4c7e !important;
        font-weight: 600 !important;
        font-size: 1.3em !important;
        margin: 1rem 0 0.5rem 0 !important;
    }
    
    /* Profit/Loss colors */
    .profit {
        color: #3fb950 !important;
        font-weight: 600 !important;
    }
    .loss {
        color: #f85149 !important;
        font-weight: 600 !important;
    }
    
    /* DataFrames - Modern table styling */
    .stDataFrame {
        background: rgba(255, 255, 255, 0.95);
        border-radius: 8px;
        border: 1px solid rgba(88, 166, 255, 0.2);
    }
    
    /* Sidebar - Clean and modern */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #ffffff 0%, #f5f7fa 100%);
        border-right: 1px solid rgba(88, 166, 255, 0.2);
    }
    
    [data-testid="stSidebar"] * {
        color: #2b4c7e !important;
    }
    
    /* Buttons - Modern and clickable */
    .stButton button {
        background: linear-gradient(135deg, #58a6ff 0%, #4a93e0 100%);
        color: #ffffff !important;
        border: none;
        border-radius: 8px;
        padding: 0.6rem 1.5rem;
        font-weight: 600;
        font-size: 1em;
        box-shadow: 0 4px 12px rgba(88, 166, 255, 0.3);
        transition: all 0.2s;
    }
    .stButton button:hover {
        background: linear-gradient(135deg, #4a93e0 0%, #3a7bc0 100%);
        box-shadow: 0 6px 16px rgba(88, 166, 255, 0.4);
        transform: translateY(-2px);
    }
    
    /* Number input - Clean styling */
    .stNumberInput input {
        background: rgba(255, 255, 255, 0.95);
        border: 1px solid rgba(88, 166, 255, 0.3);
        border-radius: 8px;
        color: #2b4c7e !important;
        padding: 0.6rem;
        font-size: 1em;
    }
    
    /* Selectbox - Modern dropdown */
    .stSelectbox select {
        background: rgba(255, 255, 255, 0.95);
        border: 1px solid rgba(88, 166, 255, 0.3);
        border-radius: 8px;
        color: #2b4c7e !important;
        padding: 0.6rem;
    }
    
    /* Info/Warning boxes - Modern alerts */
    .stAlert {
        background: rgba(88, 166, 255, 0.1);
        border-left: 4px solid #58a6ff;
        border-radius: 8px;
        padding: 1rem;
    }
    
    /* Status widget */
    .stStatus {
        background: rgba(255, 255, 255, 0.95) !important;
        border-radius: 12px;
        border: none;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
    }
    
    .stStatus * {
        color: #0a0e17 !important;
    }
    
    /* Page navigation section */
    div[data-testid="column"] {
        gap: 0.5rem;
    }
    
    /* Make text readable */
    p, span, div, label {
        color: #2b4c7e !important;
    }
</style>
""", unsafe_allow_html=True)

# Auto-refresh function
if 'refresh_interval' not in st.session_state:
    st.session_state.refresh_interval = 10

@st.cache_data(ttl=300, show_spinner=False)
def fetch_vault_data(vault_address, use_accumulated=True, num_fetches=0):
    """Fetch vault data with caching - optimized"""
    api = HyperliquidAPI()
    vault_data = api.get_vault_details(vault_address)
    if not vault_data:
        return None, None
    
    # Use accumulated followers if enabled, otherwise use regular API call
    if use_accumulated and num_fetches == 0:
        # Just load from cache without making API calls
        import pickle
        import os
        if os.path.exists('followers_cache.pkl'):
            with open('followers_cache.pkl', 'rb') as f:
                accumulated = pickle.load(f)
            leaderboard = sorted(accumulated.values(), key=lambda x: float(x.get('allTimePnl', 0)), reverse=True)
        else:
            leaderboard = api.get_vault_leaderboard(vault_address)
    elif use_accumulated:
        leaderboard = api.get_accumulated_followers(vault_address, num_fetches=num_fetches)
    else:
        leaderboard = api.get_vault_leaderboard(vault_address)
    
    return vault_data, leaderboard

def create_leaderboard_df(leaderboard, top_n=50):
    """Convert leaderboard to pandas DataFrame - optimized"""
    if not leaderboard:
        return pd.DataFrame()
    
    # Pre-allocate lists for better performance
    ranks, users, equities, current_pnls, all_time_pnls, rois, days_list = [], [], [], [], [], [], []
    
    for i, entry in enumerate(leaderboard[:top_n], 1):
        user = entry.get('user', 'N/A')
        equity = float(entry.get('vaultEquity', 0))
        current_pnl = float(entry.get('pnl', 0))
        all_time_pnl = float(entry.get('allTimePnl', 0))
        days = entry.get('daysFollowing', 0)
        roi = (all_time_pnl / equity * 100) if equity > 0 else 0
        
        ranks.append(i)
        users.append(f"{user[:8]}...{user[-6:]}")
        equities.append(equity)
        current_pnls.append(current_pnl)
        all_time_pnls.append(all_time_pnl)
        rois.append(roi)
        days_list.append(days)
    
    return pd.DataFrame({
        'Rank': ranks,
        'User': users,
        'Equity': equities,
        'Current PnL': current_pnls,
        'All-Time PnL': all_time_pnls,
        'ROI (%)': rois,
        'Days': days_list
    })

def create_pnl_distribution_chart(df):
    """Create PnL distribution histogram - optimized"""
    if df.empty:
        return go.Figure()
    
    fig = px.histogram(
        df, 
        x='All-Time PnL',
        nbins=30,
        title='PnL Distribution',
        color_discrete_sequence=['#58a6ff']
    )
    fig.update_layout(
        plot_bgcolor='#0d1117',
        paper_bgcolor='#161b22',
        font_color='#e1e4e8',
        xaxis_title='All-Time PnL ($)',
        yaxis_title='Number of Followers',
        height=400
    )
    return fig

def create_roi_vs_equity_chart(df):
    """Create ROI vs Equity scatter plot - optimized"""
    if df.empty:
        return go.Figure()
    
    # Create a copy with absolute value for size (plotly requires positive values)
    df_plot = df.copy()
    # Use absolute value and add small minimum to avoid zero/negative values
    df_plot['Size'] = df_plot['All-Time PnL'].abs() + 1
    
    fig = px.scatter(
        df_plot,
        x='Equity',
        y='ROI (%)',
        size='Size',
        hover_data=['User', 'Days', 'All-Time PnL'],
        title='ROI vs Equity',
        color='ROI (%)',
        color_continuous_scale=['#f85149', '#ffa657', '#3fb950']
    )
    fig.update_layout(
        plot_bgcolor='#0d1117',
        paper_bgcolor='#161b22',
        font_color='#e1e4e8',
        xaxis_title='Equity ($)',
        yaxis_title='ROI (%)',
        height=400
    )
    return fig

def create_top_performers_bar_chart(df):
    """Create top performers bar chart - optimized"""
    if df.empty:
        return go.Figure()
    
    top_10 = df.head(10)
    colors = ['#ffd700' if i < 3 else '#58a6ff' for i in range(len(top_10))]
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=top_10['User'],
        y=top_10['All-Time PnL'],
        marker_color=colors,
        text=top_10['All-Time PnL'].apply(lambda x: f'${x:,.0f}'),
        textposition='outside',
        hovertemplate='<b>%{x}</b><br>PnL: $%{y:,.2f}<extra></extra>'
    ))
    
    fig.update_layout(
        title='Top 10 Performers by All-Time PnL',
        plot_bgcolor='#0d1117',
        paper_bgcolor='#161b22',
        font_color='#e1e4e8',
        xaxis_title='User',
        yaxis_title='All-Time PnL ($)',
        showlegend=False,
        height=400
    )
    return fig

def create_equity_distribution_pie(df):
    """Create equity distribution pie chart - optimized"""
    if df.empty:
        return go.Figure()
    
    # Group by equity ranges
    bins = [0, 100000, 500000, 1000000, 5000000, float('inf')]
    labels = ['<$100K', '$100K-$500K', '$500K-$1M', '$1M-$5M', '>$5M']
    df_copy = df.copy()
    df_copy['Equity Range'] = pd.cut(df_copy['Equity'], bins=bins, labels=labels)
    
    equity_dist = df_copy.groupby('Equity Range', observed=True).size().reset_index(name='Count')
    
    fig = px.pie(
        equity_dist,
        values='Count',
        names='Equity Range',
        title='Equity Distribution',
        color_discrete_sequence=px.colors.sequential.Blues_r
    )
    fig.update_layout(
        plot_bgcolor='#0d1117',
        paper_bgcolor='#161b22',
        font_color='#e1e4e8',
        height=400
    )
    return fig

def create_metrics_over_time(df):
    """Create combined metrics chart"""
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=('ROI Distribution', 'Days Following Distribution')
    )
    
    # ROI histogram
    fig.add_trace(
        go.Histogram(x=df['ROI (%)'], nbinsx=20, marker_color='#3fb950', name='ROI'),
        row=1, col=1
    )
    
    # Days histogram
    fig.add_trace(
        go.Histogram(x=df['Days'], nbinsx=20, marker_color='#58a6ff', name='Days'),
        row=1, col=2
    )
    
    fig.update_layout(
        height=400,
        plot_bgcolor='#0d1117',
        paper_bgcolor='#161b22',
        font_color='#e1e4e8',
        showlegend=False
    )
    return fig

def style_dataframe(df):
    """Apply styling to dataframe"""
    def color_pnl(val):
        if isinstance(val, (int, float)):
            color = '#3fb950' if val >= 0 else '#f85149'
            return f'color: {color}'
        return ''
    
    def highlight_top_3(row):
        if row['Rank'] <= 3:
            return ['background-color: rgba(255, 215, 0, 0.1)'] * len(row)
        return [''] * len(row)
    
    styled = df.style.applymap(
        color_pnl, 
        subset=['Current PnL', 'All-Time PnL', 'ROI (%)']
    ).apply(highlight_top_3, axis=1).format({
        'Equity': '${:,.2f}',
        'Current PnL': '${:,.2f}',
        'All-Time PnL': '${:,.2f}',
        'ROI (%)': '{:.2f}%'
    })
    
    return styled

# Main Dashboard
def main():
    # Header with modern design
    st.markdown("""
    <div style='text-align: center; padding: 2rem 0 1rem 0;'>
        <h1 style='
            font-size: 3em;
            font-weight: 800;
            background: linear-gradient(90deg, #58a6ff, #7ee787);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.5rem;
        '>🏆 Hyperliquid Vault Dashboard</h1>
        <p style='color: #a8b4c0; font-size: 1.1em;'>Real-time Performance Analytics & Leaderboard</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Top action bar
    col1, col2, col3 = st.columns([2, 2, 1])
    with col1:
        st.markdown(f"**⏰ Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    with col3:
        if st.button("🔄 Refresh Data", use_container_width=True):
            st.cache_data.clear()
            st.rerun()
    
    st.markdown("---")
    
    # Sidebar with modern design
    st.sidebar.markdown("""
    <div style='text-align: center; padding: 1rem;'>
        <h2 style='
            color: #58a6ff;
            font-size: 1.5em;
            font-weight: 700;
            margin: 0;
        '>⚙️ Settings</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar
    st.sidebar.markdown("---")
    
    # Vault selection
    vault_address = st.sidebar.text_input(
        "Vault Address",
        value="0xdfc24b077bc1425ad1dea75bcb6f8158e10df303",
        help="Enter HLP vault or any other vault address"
    )
    
    # Display settings
    st.sidebar.subheader("📊 Display Options")
    
    # Use cached data only (2000 test followers)
    use_accumulated = True
    num_fetches = 0  # Don't make API calls, just load from cache
    
    st.sidebar.info("📊 Displaying 2000 followers from cache")
    
    # Default items per page (hidden from user)
    items_per_page = 100
    
    # Filters
    st.sidebar.subheader("🔍 Filters")
    min_equity = st.sidebar.number_input(
        "Min Equity ($)",
        min_value=0,
        value=0,
        step=100000,
        format="%d"
    )
    
    min_roi = st.sidebar.number_input(
        "Min ROI (%)",
        min_value=-100.0,
        value=0.0,
        step=5.0
    )
    
    # Auto-refresh
    st.sidebar.subheader("🔄 Auto-Refresh")
    auto_refresh = st.sidebar.checkbox("Enable Auto-Refresh", value=False)
    if auto_refresh:
        refresh_interval = st.sidebar.slider("Refresh Interval (seconds)", 5, 60, 10)
    
    # Fetch data with status indicator
    with st.status("🔄 Loading vault data...", expanded=True) as status:
        st.markdown("**📊 Loading 2000 followers from cache...**")
        
        vault_data, leaderboard = fetch_vault_data(vault_address, use_accumulated, num_fetches)
        
        if not vault_data or not leaderboard:
            status.update(label="❌ Failed to load data", state="error")
            st.error("❌ Failed to fetch vault data. Please check the vault address.")
            return
        
        st.markdown(f"**✅ Loaded {len(leaderboard)} followers**")
        st.markdown("**📊 Processing leaderboard data...**")
        status.update(label="✅ Data loaded successfully!", state="complete")
    
    # Vault Info Cards
    st.subheader("📈 Vault Overview")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Vault Name",
            vault_data.get('name', 'N/A')
        )
    
    with col2:
        apr = vault_data.get('apr', 0)
        apr_percent = apr * 100 if isinstance(apr, float) else 0
        st.metric(
            "APR",
            f"{apr_percent:.2f}%",
            delta=None
        )
    
    with col3:
        st.metric(
            "Total Followers",
            len(leaderboard)
        )
    
    with col4:
        total_tvl = sum(float(f.get('vaultEquity', 0)) for f in leaderboard)
        st.metric(
            "Total TVL",
            f"${total_tvl:,.0f}"
        )
    
    # Create DataFrame with progress
    with st.spinner("📈 Creating leaderboard..."):
        df = create_leaderboard_df(leaderboard, len(leaderboard))  # Get all followers
    
    # Apply filters
    original_count = len(df)
    if min_equity > 0:
        df = df[df['Equity'] >= min_equity]
    if min_roi > 0:
        df = df[df['ROI (%)'] >= min_roi]
    
    if len(df) < original_count:
        st.info(f"🔍 Filtered from {original_count} to {len(df)} followers")
    
    st.markdown("---")
    
    # Charts Section
    st.subheader("📊 Performance Analytics")
    
    # Row 1: Top performers and PnL distribution
    with st.spinner("📊 Rendering charts..."):
        col1, col2 = st.columns(2)
        with col1:
            with st.spinner("Creating top performers chart..."):
                st.plotly_chart(create_top_performers_bar_chart(df), use_container_width=True)
        with col2:
            with st.spinner("Creating PnL distribution..."):
                st.plotly_chart(create_pnl_distribution_chart(df), use_container_width=True)
        
        # Row 2: ROI vs Equity and Equity Distribution
        col1, col2 = st.columns(2)
        with col1:
            with st.spinner("Creating ROI analysis..."):
                st.plotly_chart(create_roi_vs_equity_chart(df), use_container_width=True)
        with col2:
            with st.spinner("Creating equity distribution..."):
                st.plotly_chart(create_equity_distribution_pie(df), use_container_width=True)
        
        # Row 3: Metrics distributions
        with st.spinner("Creating metrics distribution..."):
            st.plotly_chart(create_metrics_over_time(df), use_container_width=True)
    
    st.markdown("---")
    
    # Leaderboard Table with Pagination
    st.subheader(f"🏅 Leaderboard (Total: {len(df)} followers)")
    
    # Sort options
    col1, col2 = st.columns([1, 3])
    with col1:
        sort_by = st.selectbox(
            "Sort by",
            ['All-Time PnL', 'ROI (%)', 'Equity', 'Current PnL', 'Days']
        )
    
    # Sort data
    with st.spinner("🔄 Sorting leaderboard..."):
        df_sorted = df.sort_values(by=sort_by, ascending=False).reset_index(drop=True)
        df_sorted['Rank'] = range(1, len(df_sorted) + 1)
    
    # Pagination
    total_items = len(df_sorted)
    total_pages = max(1, (total_items - 1) // items_per_page + 1) if total_items > 0 else 1
    
    # Initialize page number in session state
    if 'page_number' not in st.session_state:
        st.session_state.page_number = 1
    
    # Ensure page number is within valid range
    if st.session_state.page_number > total_pages:
        st.session_state.page_number = total_pages
    if st.session_state.page_number < 1:
        st.session_state.page_number = 1
    
    # Page navigation with enhanced UI
    st.markdown("---")
    st.markdown("### 📄 Page Navigation")
    
    col1, col2, col3 = st.columns([2, 2, 3])
    
    with col1:
        # Direct page input with better styling
        new_page = st.number_input(
            "🔢 Jump to Page",
            min_value=1,
            max_value=total_pages,
            value=st.session_state.page_number,
            step=1,
            key="page_input",
            help=f"Enter a page number between 1 and {total_pages}"
        )
        if new_page != st.session_state.page_number:
            st.session_state.page_number = new_page
            st.rerun()
    
    # Calculate slice for current page
    start_idx = (st.session_state.page_number - 1) * items_per_page
    end_idx = min(start_idx + items_per_page, total_items)
    
    with col2:
        st.markdown("")
        st.markdown("")
        st.markdown(f"""
        <div style='
            text-align: center; 
            padding: 12px 24px; 
            background: linear-gradient(135deg, #58a6ff 0%, #4a93e0 100%);
            border-radius: 8px;
            font-size: 1.1em;
            font-weight: 700;
            color: #ffffff;
            box-shadow: 0 4px 12px rgba(88, 166, 255, 0.3);
        '>
            Page {st.session_state.page_number} of {total_pages}
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("")
        st.markdown("")
        st.markdown(f"""
        <div style='
            text-align: center;
            padding: 12px;
            background: rgba(255, 255, 255, 0.05);
            border-radius: 8px;
            border: 1px solid rgba(88, 166, 255, 0.3);
        '>
            <span style='color: #a8b4c0; font-size: 0.9em;'>Displaying</span><br/>
            <span style='color: #58a6ff; font-size: 1.2em; font-weight: 700;'>{start_idx + 1} - {end_idx}</span>
            <span style='color: #a8b4c0; font-size: 0.9em;'>of</span>
            <span style='color: #7ee787; font-size: 1.2em; font-weight: 700;'>{total_items}</span>
        </div>
        """, unsafe_allow_html=True)
    
    # Display current page
    df_page = df_sorted.iloc[start_idx:end_idx] if total_items > 0 else df_sorted
    
    # Enhanced row range display
    st.info(f"📊 Showing rows **{start_idx + 1}** to **{end_idx}** of **{total_items}** total followers")
    
    # Display styled table
    with st.spinner("🎨 Styling table..."):
        st.dataframe(
            style_dataframe(df_page),
            use_container_width=True,
            height=600
        )
    
    # Download button
    csv = df_sorted.to_csv(index=False)
    st.download_button(
        label="📥 Download Leaderboard as CSV",
        data=csv,
        file_name=f"hyperliquid_leaderboard_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv"
    )
    
    # Auto-refresh logic
    if auto_refresh:
        time.sleep(refresh_interval)
        st.cache_data.clear()
        st.rerun()

if __name__ == "__main__":
    main()
