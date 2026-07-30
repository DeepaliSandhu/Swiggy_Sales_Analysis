import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(
    page_title="Swiggy Dashboard",
    layout="wide",
    page_icon=r"C:\Users\Welcome\OneDrive\Desktop\projects\swiggy\swiggy_logo.jpeg",
)
st.markdown(
    "<style>div.block-container{padding-top:2rem;}</style>", unsafe_allow_html=True
)


with open("style2.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

df = pd.read_excel(
    r"C:\Users\Welcome\OneDrive\Desktop\projects\swiggy\swiggy_data.xlsx"
)

# main page
st.title("🛵 Swiggy Dashboard")

mycolor = ["#29A395", "#51C7BF", "#80D7D4", "#9FDFDB", "#C7EEEA"]

# -----------KPI'S-----------
c1, c2, c3, c4, c5 = st.columns(5)

with c1:
    st.markdown(
        """
        <div class="kpi-card">
    
        <div class="kpi-value">
        53.01M
        </div>
    
        <div class="kpi-title">
        Total Revenue
        </div>
    
        </div>
        """,
        unsafe_allow_html=True,
    )
with c2:
    st.markdown(
        """
            <div class="kpi-card">
        
            <div class="kpi-value">
            4
            </div>
        
            <div class="kpi-title">
            Average Rating 
            </div>
        
            </div>
            """,
        unsafe_allow_html=True,
    )
with c3:
    st.markdown(
        """
            <div class="kpi-card">
        
            <div class="kpi-value">
            4.34
            </div>
        
            <div class="kpi-title">
            Average Order Value(AOV) 
            </div>
        
            </div>
            """,
        unsafe_allow_html=True,
    )
with c4:
    st.markdown(
        """
            <div class="kpi-card">
        
            <div class="kpi-value">
             857158
            </div>
        
            <div class="kpi-title">
            Ratings Count
            </div>
        
            </div>
            """,
        unsafe_allow_html=True,
    )
with c5:
    st.markdown(
        """
            <div class="kpi-card">
        
            <div class="kpi-value">
            197430
            </div>
        
            <div class="kpi-title">
            Total Orders
            </div>
        
            </div>
            """,
        unsafe_allow_html=True,
    )


col1, col2 = st.columns(2)
df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")

startdate = df["Order Date"].min()
enddate = df["Order Date"].max()

with col1:
    date1 = st.date_input(
        "Start Date",
        value=startdate,
        min_value=startdate,
        max_value=enddate,
    )

with col2:
    date2 = st.date_input(
        "End Date",
        value=enddate,
        min_value=date1,  # Prevents selecting an end date before the start date
        max_value=enddate,
    )

date1 = pd.to_datetime(date1)
date2 = pd.to_datetime(date2)

df = df[(df["Order Date"] >= date1) & (df["Order Date"] <= date2)].copy()
filtered_df = df.copy()
# sidebar
st.sidebar.header("Choose your filter:")


# state
state = st.sidebar.multiselect("Pick the State", sorted(df["State"].unique()))

if state:
    filtered_df = filtered_df[df["State"].isin(state)]

# city
city = st.sidebar.multiselect("Pick the City", sorted(df["City"].unique()))

if city:
    filtered_df = filtered_df[filtered_df["City"].isin(city)]

# Restaurant Name
Restaurant_name = st.sidebar.multiselect(
    "Pick the Restaurant Name", sorted(df["Restaurant Name"].unique())
)

if Restaurant_name:
    filtered_df = filtered_df[filtered_df["Restaurant Name"].isin(Restaurant_name)]


# Location
location = st.sidebar.multiselect("Pick the Location", df["Location"].unique())

if location:
    filtered_df = filtered_df[filtered_df["Location"].isin(location)]

# category
category = st.sidebar.multiselect("Pick the Category", df["Category"].unique())

if category:
    filtered_df = filtered_df[filtered_df["Category"].isin(category)]

# Dish Name
dish_name = st.sidebar.multiselect("Pick the Dish Name", df["Dish Name"].unique())

if dish_name:
    filtered_df = filtered_df[filtered_df["Dish Name"].isin(dish_name)]


# charts
with col1:
    st.markdown("#### Monthly Sales Trend ")
    filtered_df["Order Date"] = pd.to_datetime(filtered_df["Order Date"])
    filtered_df["month"] = filtered_df["Order Date"].dt.month_name()
    month_order = [
        "January",
        "February",
        "March",
        "April",
        "May",
        "June",
        "July",
        "August",
        "September",
        "October",
        "November",
        "December",
    ]
    filtered_df["month"] = pd.Categorical(filtered_df["month"], categories=month_order, ordered=True)

    Monthly_sales = (
        filtered_df.groupby("month", observed=False)["Price (INR)"]
        .sum()
        .reindex(month_order)
        .reset_index()
    )

    fig = px.bar(
        Monthly_sales,
        x="month",
        y="Price (INR)",
        title="Monthly Sales Trend",
        text="Price (INR)",
        color="Price (INR)",
        color_continuous_scale=mycolor,
    )

    fig.update_layout(
        xaxis_title="Month",
        yaxis_title="Total Sales (INR)",
        title_x=0.5,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    with st.container(border=True):
        st.plotly_chart(fig, use_container_width=True)


with col2:
    st.markdown("#### Total Sales by Food Type (Veg vs Non-Veg)")
    non_veg_keywords = [
        "anchovy",
        "bacon",
        "beef",
        "chicken",
        "crab",
        "duck",
        "egg",
        "fish",
        "ham",
        "lamb",
        "lobster",
        "meat",
        "mutton",
        "pork",
        "prawns",
        "salmon",
        "sardine",
        "sausage",
        "seafood",
        "shrimp",
        "tuna",
        "turkey",
    ]
    pattern = "|".join(non_veg_keywords).lower()
    filtered_df["Food_cat"] = np.where(
        filtered_df["Dish Name"].str.lower().str.contains(pattern, na=False), "Non-Veg", "Veg"
    )

    foodtype_sales = filtered_df.groupby("Food_cat")["Price (INR)"].sum().reset_index()

    fig = px.pie(
        foodtype_sales,
        names="Food_cat",
        values="Price (INR)",
        hole=0.5,
        title="Total sales by food type",
        color_discrete_sequence=mycolor,
    )

    fig.update_layout(
        xaxis_title="Veg vs Non-Veg",
        yaxis_title="Total Sales (INR)",
        title_x=0.5,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )

    with st.container(border=True):
        st.plotly_chart(fig, use_container_width=True)


with col1:
    st.markdown("#### Total Sales by State")
    state_sale = filtered_df.groupby("State")["Price (INR)"].sum().reset_index()

    fig = px.bar(
        state_sale,
        y="State",
        x="Price (INR)",
        title="Total Sales by State",
        text="Price (INR)",
        color="Price (INR)",
        color_continuous_scale=mycolor,
        orientation="h",
    )
    fig.update_layout(
        yaxis_title="States",
        xaxis_title="Total Sales (INR)",
        title_x=0.5,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    with st.container(border=True):
        st.plotly_chart(fig, use_container_width=True)

with col1:
    st.markdown("#### Quarterly Performance Summary")
    filtered_df["Quarter"] = filtered_df["Order Date"].dt.to_period("Q")
    Quartly_summary = (
        filtered_df.groupby("Quarter")
        .agg(
            total_Sales=("Price (INR)", "sum"),
            ratings=("Rating Count", "mean"),
            Orders=("Order Date", "count"),
        )
        .reset_index()
    )
    # (Quartly_summary)
    # 1. Create a subplot figure with a secondary y-axis
    fig = make_subplots(specs=[[{"secondary_y": True}]])

    # 2. Add Total Sales bar on the left axis
    fig.add_trace(
        go.Bar(
            x=Quartly_summary["Quarter"].astype(str),
            y=Quartly_summary["total_Sales"],
            name="Total Sales (INR)",
            marker_color="#29A395",
        ),
        secondary_y=False,
    )

    # 3. Add Total Orders bar on the left axis
    fig.add_trace(
        go.Bar(
            x=Quartly_summary["Quarter"].astype(str),
            y=Quartly_summary["Orders"],
            name="Total Orders",
            marker_color = "#80D7D4",
        ),
        secondary_y=False,
    )

    # 4. Add Average Rating line on the right axis
    fig.add_trace(
        go.Scatter(
            x=Quartly_summary["Quarter"].astype(str),
            y=Quartly_summary["ratings"],
            name="Avg Rating",
            line=dict(color="#51C7BF", width=3),
            marker=dict(size=8),
        ),
        secondary_y=True,
    )

    # 5. Format labels and axis ranges
    fig.update_layout(
        title_text="Quarterly Performance Dashboard",
        xaxis_title="Quarter",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        barmode="group",  # Places Sales and Orders bars side-by-side
    )

    fig.update_yaxes(title_text="Sales & Orders Volume", secondary_y=False)
    fig.update_yaxes(title_text="Average Rating (1-5)", range=[1, 5], secondary_y=True)
    with st.container(border=True):
        st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("#### Top 5 Cities by Sales")
    state_sale = filtered_df.groupby("City")["Price (INR)"].sum().reset_index()
    top = state_sale.sort_values(by="Price (INR)", ascending=False).head(5)
    fig = px.pie(
        top,
        names="City",
        values="Price (INR)",
        hole=0.5,
        title="Top 5 Cities by sales",
        color_discrete_sequence=mycolor,
    )
    fig.update_layout(
        xaxis_title="States",
        yaxis_title="Total Sales (INR)",
        title_x=0.5,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    with st.container(border=True):
        st.plotly_chart(fig, use_container_width=True)


with col2:
    st.markdown("#### Weekly Trend Analysis")
    filtered_df["Order Date"] = pd.to_datetime(filtered_df["Order Date"], errors="coerce")
    filtered_df["weekly"] = filtered_df["Order Date"].dt.strftime("%Y-%U")
    weekly_sales = (
        filtered_df.groupby("weekly")["Price (INR)"].sum().reset_index().sort_values("weekly")
    )

    fig = px.bar(
        weekly_sales,
        x="weekly",
        y="Price (INR)",
        title="weekly Sales Trend",
        text="Price (INR)",
    )
    # fig.update_traces(line_color="#1f77b4", textposition="top center", fill="tozeroy")

    fig.update_layout(
        xaxis_title="week's of year",
        yaxis_title="Total Sales (INR)",
        title_x=0.5,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    with st.container(border=True):
        st.plotly_chart(fig, use_container_width=True)

st.markdown("#### Daily Sales Trend ")
filtered_df["day_name"] = filtered_df["Order Date"].dt.day_name()
weekday_order = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
]
daily_sales = (
        filtered_df.groupby("day_name")["Price (INR)"].sum().reindex(weekday_order).reset_index()
    )

fig = px.line(
        daily_sales,
        x="day_name",
        y="Price (INR)",
        title="daily Sales Trend",
        text="Price (INR)",
        markers=True,
    )
fig.update_traces(
    line_color="#29A395",
    textposition="top center",
)
fig.update_layout(
        xaxis_title="day's of week",
        yaxis_title="Total Sales (INR)",
        title_x=0.5,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
fig.update_traces(fill="tozeroy")

with st.container(border=True):
        st.plotly_chart(fig, use_container_width=True)

# ----------Dataset Info-----------------------
with st.expander("View Data statics summary"):
    st.write(filtered_df.describe())
with st.expander("View Orignal Dataset"):
    st.write(df)
with st.expander("View Data"):
    st.write(filtered_df.iloc[:500, 1:20:2].style.background_gradient(cmap="Blues"))

# csv = df.to_csv(index=False).encode("utf-8")
csv = filtered_df.to_csv(index=False).encode("utf-8")
st.download_button(
    "Download Data",
    data=csv,
    file_name="Data.csv",
    mime="text/csv",
    key="download_original",
)
