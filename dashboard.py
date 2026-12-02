import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import timedelta

# ========================================== PAGE CONFIGURATION ========================================

st.set_page_config(
    page_title="Swiggy | Business Intelligence",
    page_icon=r"C:\Users\Welcome\OneDrive\Desktop\projects\swiggy\swiggy_logo.jpeg",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ======================================THEME AND CUSTOM CSS ========================================

st.markdown(
    "<style>div.block-container{padding-top:2rem;}</style>", unsafe_allow_html=True
)


with open("style1.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# ============================== LOAD AND PREPARE DATA ======================================


@st.cache_data
def load_data():
    df = pd.read_csv("cleaned_swiggy_data.csv")

    df.columns = df.columns.str.strip()

    required_columns = [
        "State",
        "City",
        "Order Date",
        "Restaurant Name",
        "Location",
        "Category",
        "Dish Name",
        "Price (INR)",
        "Rating",
        "Rating Count",
    ]

    missing_columns = [col for col in required_columns if col not in df.columns]

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")

    for col in ["Price (INR)", "Rating", "Rating Count"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["Order Date", "Price (INR)"])

    df["Year"] = df["Order Date"].dt.year
    df["Month"] = df["Order Date"].dt.month
    df["Month Name"] = df["Order Date"].dt.strftime("%b")
    df["Month Year"] = df["Order Date"].dt.to_period("M").astype(str)

    return df


try:
    df = load_data()
except Exception as e:
    st.error(f"Unable to load dataset: {e}")
    st.stop()


# ==========================================HELPER FUNCTIONS ==================================
ORANGE = "#f97316"
TEAL = "#14b8a6"
BLUE = "#60a5fa"
PURPLE = "#a78bfa"

CHART_TEMPLATE = "plotly_dark"


def money(value):
    if pd.isna(value):
        return "₹0"

    value = float(value)

    if abs(value) >= 10000000:
        return f"₹{value / 10000000:.2f} Cr"
    elif abs(value) >= 100000:
        return f"₹{value / 100000:.2f} L"
    elif abs(value) >= 1000:
        return f"₹{value / 1000:.1f}K"
    else:
        return f"₹{value:,.0f}"


def kpi_card(title, value, note=""):
    st.markdown(
        f"""
    <div class="kpi-card">
        <div class="kpi-label">{title}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-note">{note}</div>
    </div>
    """,
        unsafe_allow_html=True,
    )


def style_chart(fig, height=380):
    fig.update_layout(
        template=CHART_TEMPLATE,
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color="#e5e7eb", size=12),
        margin=dict(l=15, r=15, t=45, b=15),
        legend=dict(bgcolor="rgba(0,0,0,0)", orientation="h", y=-0.2),
    )

    fig.update_xaxes(showgrid=False, zeroline=False)

    fig.update_yaxes(gridcolor="#29364b", zeroline=False)

    return fig


def show_empty_message():
    st.warning("No records match the selected filters. " "Please change your filters.")


def top_chart(data, x, y, title, color=ORANGE, horizontal=True):
    if data.empty:
        show_empty_message()
        return

    if horizontal:
        fig = px.bar(
            data,
            x=y,
            y=x,
            orientation="h",
            title=title,
            color=y,
            color_continuous_scale=["#7c2d12", ORANGE],
        )
        fig.update_layout(coloraxis_showscale=False)
    else:
        fig = px.bar(data, x=x, y=y, title=title, color_discrete_sequence=[color])

    fig = style_chart(fig)
    st.plotly_chart(fig, use_container_width=True)


def create_insights(data):
    if data.empty:
        return []

    insights = []

    city_sales = data.groupby("City")["Price (INR)"].sum()
    restaurant_sales = data.groupby("Restaurant Name")["Price (INR)"].sum()

    category_counts = data["Category"].value_counts()

    if not city_sales.empty:
        city = city_sales.idxmax()
        insights.append(
            f"🏙️ <b>{city}</b> has the highest recorded sales "
            f"among the selected cities: {money(city_sales.max())}."
        )

    if not restaurant_sales.empty:
        restaurant = restaurant_sales.idxmax()
        insights.append(
            f"🍽️ <b>{restaurant}</b> leads the selected restaurants "
            f"with {money(restaurant_sales.max())} in recorded sales."
        )

    if not category_counts.empty:
        category = category_counts.index[0]
        insights.append(
            f"📊 <b>{category}</b> is the most frequently appearing "
            f"category in the filtered dataset."
        )

    rating = data["Rating"].mean()

    if pd.notna(rating):
        insights.append(
            f"⭐ The average recorded restaurant rating is " f"<b>{rating:.2f}/5</b>."
        )

    return insights


# =================================== SIDEBAR NAVIGATION =====================================

st.sidebar.markdown(
    "<h2 style='color:#f97316;'>SWIGGY BI</h2>", unsafe_allow_html=True
)

st.sidebar.caption("BUSINESS INTELLIGENCE PLATFORM")

pages = [
    "Executive Overview",
    "Geographical Analysis",
    "Restaurant Intelligence",
    "Food & Category Analysis",
    "Customer Ratings",
    "Data Explorer",
]

page = st.sidebar.radio("NAVIGATION", pages)

st.sidebar.markdown("---")
st.sidebar.markdown("### FILTER DATA")

min_date = df["Order Date"].min().date()
max_date = df["Order Date"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date = min_date
    end_date = max_date

if start_date > end_date:
    st.sidebar.error("Start date cannot be after end date.")
    st.stop()


# =======================================CASCADING FILTERS ========================================

date_df = df[
    (df["Order Date"].dt.date >= start_date) & (df["Order Date"].dt.date <= end_date)
].copy()


def select_filter(label, options, key):
    options = sorted([x for x in options if pd.notna(x)], key=lambda x: str(x))

    return st.sidebar.multiselect(
        label,
        options,
        default=[],
        key=key,
        help="Leave blank to include all available values.",
    )


selected_states = select_filter("State", date_df["State"].unique(), "state_filter")

state_df = date_df.copy()

if selected_states:
    state_df = state_df[state_df["State"].isin(selected_states)]


selected_cities = select_filter("City", state_df["City"].unique(), "city_filter")

city_df = state_df.copy()

if selected_cities:
    city_df = city_df[city_df["City"].isin(selected_cities)]


selected_restaurants = select_filter(
    "Restaurant", city_df["Restaurant Name"].unique(), "restaurant_filter"
)

restaurant_df = city_df.copy()

if selected_restaurants:
    restaurant_df = restaurant_df[
        restaurant_df["Restaurant Name"].isin(selected_restaurants)
    ]


selected_categories = select_filter(
    "Category", restaurant_df["Category"].unique(), "category_filter"
)


filtered_df = restaurant_df.copy()

if selected_categories:
    filtered_df = filtered_df[filtered_df["Category"].isin(selected_categories)]


st.sidebar.markdown("---")
st.sidebar.caption(f"Dataset records: {len(df):,}")
st.sidebar.caption(f"Filtered records: {len(filtered_df):,}")

if st.sidebar.button("↻ Reset All Filters", use_container_width=True):
    st.session_state.clear()
    st.rerun()


# ============================================ HEADER ===============================================

st.markdown(
    '<div class="page-tag">SWIGGY BUSINESS INTELLIGENCE</div>', unsafe_allow_html=True
)

st.markdown(
    '<div class="main-title">Swiggy Analytics Dashboard</div>', unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Explore business performance, '
    "restaurant trends and food insights through interactive analytics.</div>",
    unsafe_allow_html=True,
)

if filtered_df.empty:
    show_empty_message()
    st.stop()


# ========================================COMMON METRICS ===============================================

total_sales = filtered_df["Price (INR)"].sum()
average_price = filtered_df["Price (INR)"].mean()
average_rating = filtered_df["Rating"].mean()
total_records = len(filtered_df)
unique_restaurants = filtered_df["Restaurant Name"].nunique()
total_rating_count = filtered_df["Rating Count"].sum()

st.markdown(
    f"**Showing {total_records:,} matching records** "
    f"from {start_date} to {end_date}"
)

st.markdown("---")


# =======================================PAGE 1: EXECUTIVE OVERVIEW ================================

if page == "Executive Overview":

    st.markdown("## 📊 Executive Overview")
    st.caption("A high-level view of the selected dataset.")

    col1, col2, col3 = st.columns(3)

    with col1:
        kpi_card("Total Recorded Sales", money(total_sales), "Sum of Price (INR)")

    with col2:
        kpi_card("Average Record Price", money(average_price), "Average Price (INR)")

    with col3:
        rating_text = f"{average_rating:.2f}/5" if pd.notna(average_rating) else "N/A"
        kpi_card("Average Rating", rating_text, "Mean recorded rating")

    st.write("")  

    col4, col5, col6 = st.columns(3)

    with col4:
        kpi_card("Total Records", f"{total_records:,}", "Rows in filtered dataset")

    with col5:
        kpi_card("Restaurants", f"{unique_restaurants:,}", "Unique restaurant names")

    with col6:
        kpi_card(
            "Rating Count", f"{total_rating_count:,.0f}", "Sum of Rating Count values"
        )

    st.markdown("---")

    st.markdown("### 📈 Recorded Sales Trend")

    trend_option = st.selectbox(
        "Choose trend interval", ["Monthly", "Quarterly", "Yearly"]
    )

    trend_df = filtered_df.copy()

    if trend_option == "Monthly":
        trend_df["Period"] = trend_df["Order Date"].dt.to_period("M").astype(str)
    elif trend_option == "Quarterly":
        trend_df["Period"] = trend_df["Order Date"].dt.to_period("Q").astype(str)
    else:
        trend_df["Period"] = trend_df["Order Date"].dt.year.astype(str)

    trend = trend_df.groupby("Period")["Price (INR)"].sum().reset_index()

    fig = px.area(
        trend,
        x="Period",
        y="Price (INR)",
        markers=True,
        title=f"{trend_option} Recorded Sales",
        color_discrete_sequence=[ORANGE],
    )

    fig.update_traces(fill="tozeroy", line=dict(width=3))

    fig = style_chart(fig, 420)
    st.plotly_chart(fig, use_container_width=True)

    left, right = st.columns(2)

    with left:
        city_sales = (
            filtered_df.groupby("City")["Price (INR)"].sum().nlargest(10).reset_index()
        )

        top_chart(city_sales, "City", "Price (INR)", "Top 10 Cities by Recorded Sales")

    with right:
        restaurant_sales = (
            filtered_df.groupby("Restaurant Name")["Price (INR)"]
            .sum()
            .nlargest(10)
            .reset_index()
        )

        top_chart(
            restaurant_sales,
            "Restaurant Name",
            "Price (INR)",
            "Top 10 Restaurants by Recorded Sales",
        )

    st.markdown("---")
    st.markdown("### 💡 Automatic Business Insights")

    insights = create_insights(filtered_df)

    for insight in insights:
        st.markdown(
            f'<div class="insight-card">{insight}</div>', unsafe_allow_html=True
        )


# =================================== PAGE 2: GEOGRAPHICAL ANALYSIS ==============================

elif page == "Geographical Analysis":

    st.markdown("## 🌍 Geographical Analysis")
    st.caption("Compare recorded sales across states and cities.")

    c1, c2, c3 = st.columns(3)

    c1.metric("States", filtered_df["State"].nunique())
    c2.metric("Cities", filtered_df["City"].nunique())
    c3.metric("Recorded Sales", money(total_sales))

    state_sales = (
        filtered_df.groupby("State")["Price (INR)"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )

    city_sales = (
        filtered_df.groupby("City")["Price (INR)"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )

    left, right = st.columns(2)

    with left:
        top_chart(
            state_sales.head(10),
            "State",
            "Price (INR)",
            "Top 10 States by Recorded Sales",
        )

    with right:
        top_chart(
            city_sales.head(10),
            "City",
            "Price (INR)",
            "Top 10 Cities by Recorded Sales",
        )

    st.markdown("### State-wise Performance")

    state_summary = (
        filtered_df.groupby("State")
        .agg(
            Records=("State", "size"),
            Cities=("City", "nunique"),
            Restaurants=("Restaurant Name", "nunique"),
            Recorded_Sales=("Price (INR)", "sum"),
            Average_Price=("Price (INR)", "mean"),
            Average_Rating=("Rating", "mean"),
        )
        .reset_index()
        .sort_values("Recorded_Sales", ascending=False)
    )

    st.dataframe(state_summary, use_container_width=True, hide_index=True)

    st.markdown("### City Performance Comparison")

    selected_city_metric = st.selectbox(
        "Compare cities using",
        ["Recorded Sales", "Number of Records", "Average Rating"],
    )

    if selected_city_metric == "Recorded Sales":
        city_metric = (
            filtered_df.groupby("City")["Price (INR)"].sum().reset_index(name="Value")
        )
    elif selected_city_metric == "Number of Records":
        city_metric = filtered_df.groupby("City").size().reset_index(name="Value")
    else:
        city_metric = (
            filtered_df.groupby("City")["Rating"].mean().reset_index(name="Value")
        )

    city_metric = city_metric.nlargest(15, "Value")

    fig = px.bar(
        city_metric,
        x="City",
        y="Value",
        color="Value",
        color_continuous_scale=["#7c2d12", ORANGE],
        title=f"Top Cities by {selected_city_metric}",
    )

    fig = style_chart(fig, 420)
    st.plotly_chart(fig, use_container_width=True)


# ============================= PAGE 3: RESTAURANT INTELLIGENCE =============================

elif page == "Restaurant Intelligence":

    st.markdown("## 🍽️ Restaurant Intelligence")
    st.caption("Understand restaurant performance and ratings.")

    restaurant_summary = (
        filtered_df.groupby("Restaurant Name")
        .agg(
            Records=("Restaurant Name", "size"),
            Recorded_Sales=("Price (INR)", "sum"),
            Average_Price=("Price (INR)", "mean"),
            Average_Rating=("Rating", "mean"),
            Rating_Count=("Rating Count", "sum"),
            Cities=("City", "nunique"),
        )
        .reset_index()
    )

    c1, c2, c3 = st.columns(3)

    c1.metric("Restaurants", f"{len(restaurant_summary):,}")

    c2.metric(
        "Highest Recorded Sales", money(restaurant_summary["Recorded_Sales"].max())
    )

    c3.metric(
        "Average Restaurant Rating",
        (
            f"{restaurant_summary['Average_Rating'].mean():.2f}/5"
            if restaurant_summary["Average_Rating"].notna().any()
            else "N/A"
        ),
    )

    left, right = st.columns(2)

    with left:
        top_sales = restaurant_summary.nlargest(10, "Recorded_Sales")

        top_chart(
            top_sales,
            "Restaurant Name",
            "Recorded_Sales",
            "Top Restaurants by Recorded Sales",
        )

    with right:
        top_rating = restaurant_summary.dropna(subset=["Average_Rating"]).nlargest(
            10, "Average_Rating"
        )

        top_chart(
            top_rating,
            "Restaurant Name",
            "Average_Rating",
            "Top Restaurants by Average Rating",
            color=TEAL,
        )

    st.markdown("### Restaurant Performance Explorer")

    restaurant_summary = restaurant_summary.sort_values(
        "Recorded_Sales", ascending=False
    )

    st.dataframe(restaurant_summary, use_container_width=True, hide_index=True)

    st.markdown("### Compare Two Restaurants")

    restaurant_names = sorted(filtered_df["Restaurant Name"].dropna().unique())

    if len(restaurant_names) >= 2:
        compare_col1, compare_col2 = st.columns(2)

        with compare_col1:
            restaurant_a = st.selectbox(
                "First Restaurant", restaurant_names, key="restaurant_a"
            )

        with compare_col2:
            restaurant_b = st.selectbox(
                "Second Restaurant", restaurant_names, index=1, key="restaurant_b"
            )

        comparison = restaurant_summary[
            restaurant_summary["Restaurant Name"].isin([restaurant_a, restaurant_b])
        ]

        fig = go.Figure()

        fig.add_trace(
            go.Bar(
                name="Recorded Sales",
                x=comparison["Restaurant Name"],
                y=comparison["Recorded_Sales"],
                marker_color=ORANGE,
            )
        )

        fig.update_layout(title="Restaurant Recorded Sales Comparison", barmode="group")

        fig = style_chart(fig)
        st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("At least two restaurants are required for comparison.")


# ============================ PAGE 4: FOOD AND CATEGORY ANALYSIS ==========================

elif page == "Food & Category Analysis":

    st.markdown("## 🍔 Food & Category Analysis")
    st.caption("Discover popular food categories and dishes.")

    c1, c2, c3 = st.columns(3)

    c1.metric("Categories", filtered_df["Category"].nunique())
    c2.metric("Unique Dishes", filtered_df["Dish Name"].nunique())
    c3.metric("Average Price", money(average_price))

    category_counts = filtered_df["Category"].value_counts().head(15).reset_index()

    category_counts.columns = ["Category", "Records"]

    dish_counts = filtered_df["Dish Name"].value_counts().head(15).reset_index()

    dish_counts.columns = ["Dish Name", "Records"]

    left, right = st.columns(2)

    with left:
        top_chart(
            category_counts,
            "Category",
            "Records",
            "Most Frequently Appearing Categories",
        )

    with right:
        top_chart(
            dish_counts, "Dish Name", "Records", "Most Frequently Appearing Dishes"
        )

    st.markdown("---")
    st.markdown("### Category Recorded Sales")

    category_sales = (
        filtered_df.groupby("Category")["Price (INR)"].sum().nlargest(15).reset_index()
    )

    top_chart(
        category_sales, "Category", "Price (INR)", "Top Categories by Recorded Sales"
    )

    st.markdown("### Dish Price Analysis")

    top_dishes = (
        filtered_df.groupby("Dish Name")
        .agg(
            Records=("Dish Name", "size"),
            Total_Recorded_Price=("Price (INR)", "sum"),
            Average_Price=("Price (INR)", "mean"),
        )
        .sort_values("Total_Recorded_Price", ascending=False)
        .head(20)
        .reset_index()
    )

    st.dataframe(top_dishes, use_container_width=True, hide_index=True)


# ================================= PAGE 5: CUSTOMER RATINGS =================================

elif page == "Customer Ratings":

    st.markdown("## ⭐ Customer Ratings Analysis")
    st.caption(
        "Explore the distribution of recorded ratings. "
        "Rating Count is treated as a dataset field, not as unique customers."
    )

    rating_data = filtered_df.dropna(subset=["Rating"]).copy()

    if rating_data.empty:
        st.warning("No rating data is available for these filters.")
    else:
        c1, c2, c3 = st.columns(3)

        c1.metric("Average Rating", f"{rating_data['Rating'].mean():.2f}/5")

        c2.metric("Highest Rating", f"{rating_data['Rating'].max():.1f}/5")

        c3.metric("Rated Records", f"{len(rating_data):,}")

        left, right = st.columns(2)

        with left:
            fig = px.histogram(
                rating_data,
                x="Rating",
                nbins=20,
                title="Rating Distribution",
                color_discrete_sequence=[ORANGE],
            )

            fig = style_chart(fig)
            st.plotly_chart(fig, use_container_width=True)

        with right:
            rating_distribution = (
                rating_data["Rating"].value_counts().sort_index().reset_index()
            )

            rating_distribution.columns = ["Rating", "Records"]

            fig = px.pie(
                rating_distribution,
                names="Rating",
                values="Records",
                hole=0.55,
                title="Rating Share",
                color_discrete_sequence=px.colors.sequential.Oranges,
            )

           fig = style_chart(fig)
            fig.update_traces(textposition="inside", textinfo="percent+label")
            fig.update_layout(
                showlegend=False,
                uniformtext_minsize=11,
                uniformtext_mode="hide",
            )
            st.plotly_chart(fig, use_container_width=True)


        st.markdown("### Ratings by Restaurant")

        rating_by_restaurant = (
            rating_data.groupby("Restaurant Name")
            .agg(
                Average_Rating=("Rating", "mean"),
                Rating_Records=("Rating", "count"),
                Rating_Count=("Rating Count", "sum"),
            )
            .reset_index()
            .sort_values("Average_Rating", ascending=False)
        )

        top_rated = rating_by_restaurant.head(15)

        fig = px.bar(
            top_rated,
            x="Average_Rating",
            y="Restaurant Name",
            orientation="h",
            title="Highest Average Restaurant Ratings",
            color="Average_Rating",
            color_continuous_scale=["#7c2d12", "#14b8a6"],
        )

        fig = style_chart(fig, 480)
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("### Rating Summary")

        st.dataframe(rating_by_restaurant, use_container_width=True, hide_index=True)


# ==============================  PAGE 6: DATA EXPLORER ====================================

elif page == "Data Explorer":

    st.markdown("## 🗂️ Data Explorer")
    st.caption("Explore, search and download the currently filtered dataset.")

    c1, c2, c3 = st.columns(3)

    c1.metric("Filtered Rows", f"{len(filtered_df):,}")
    c2.metric("Columns", f"{filtered_df.shape[1]}")
    c3.metric("Missing Values", f"{int(filtered_df.isna().sum().sum()):,}")

    st.markdown("### Search Dataset")

    search_text = st.text_input(
        "Search across restaurant, city, state or dish name",
        placeholder="Enter a restaurant, city, dish or keyword...",
    )

    explorer_df = filtered_df.copy()

    if search_text:
        searchable_columns = [
            "Restaurant Name",
            "City",
            "State",
            "Dish Name",
            "Category",
            "Location",
        ]

        search_mask = pd.Series(False, index=explorer_df.index)

        for col in searchable_columns:
            search_mask |= (
                explorer_df[col]
                .astype(str)
                .str.contains(search_text, case=False, na=False, regex=False)
            )

        explorer_df = explorer_df[search_mask]

    st.markdown(f"**{len(explorer_df):,} records found**")

    st.dataframe(explorer_df, use_container_width=True, hide_index=True, height=500)

    csv_data = explorer_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="⬇️ Download Filtered Data as CSV",
        data=csv_data,
        file_name="swiggy_filtered_data.csv",
        mime="text/csv",
        use_container_width=True,
    )

    st.markdown("---")
    st.markdown("### Dataset Structure")

    structure = pd.DataFrame(
        {
            "Column": df.columns,
            "Data Type": [str(df[col].dtype) for col in df.columns],
            "Missing Values": [int(df[col].isna().sum()) for col in df.columns],
            "Unique Values": [int(df[col].nunique()) for col in df.columns],
        }
    )

    st.dataframe(structure, use_container_width=True, hide_index=True)


# ====================================== FOOTER ==========================================

st.markdown("---")

st.markdown(
    """
    <div style="text-align:center; color:#6b7280; font-size:12px;">
        SWIGGY BUSINESS INTELLIGENCE DASHBOARD
        <br>
        Built using Python • Pandas • NumPy • Streamlit • Plotly
        <br>
        Data analytics and visualization project
    </div>
    """,
    unsafe_allow_html=True,
)
