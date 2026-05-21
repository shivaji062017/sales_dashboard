import streamlit as st
import pandas as pd
import plotly.express as px


st.set_page_config(
    page_title="Sales & Revenue Dashboard",
    layout="wide"
)

st.title("📊 Sales & Revenue Analysis Dashboard")


uploaded_file = st.file_uploader(
    "Upload Excel or CSV File",
    type=["csv", "xlsx"]
)

if uploaded_file is not None:

    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)

    st.subheader("Dataset Preview")
    st.dataframe(df.head())

    df['Order Date'] = pd.to_datetime(df['Order Date'])

    df['Revenue'] = df['Quantity'] * df['Unit Price']

    st.sidebar.header("Filters")

    region = st.sidebar.multiselect(
        "Select Region",
        options=df['Region'].unique(),
        default=df['Region'].unique()
    )

    category = st.sidebar.multiselect(
        "Select Category",
        options=df['Category'].unique(),
        default=df['Category'].unique()
    )

    filtered_df = df[
        (df['Region'].isin(region)) &
        (df['Category'].isin(category))
    ]

    total_sales = filtered_df['Quantity'].sum()
    total_revenue = filtered_df['Revenue'].sum()
    total_orders = filtered_df.shape[0]
    avg_order_value = filtered_df['Revenue'].mean()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Sales", f"{total_sales}")
    col2.metric("Total Revenue", f"₹ {total_revenue:,.2f}")
    col3.metric("Total Orders", f"{total_orders}")
    col4.metric("Avg Order Value", f"₹ {avg_order_value:,.2f}")

    st.subheader("Revenue Trend")

    revenue_trend = filtered_df.groupby(
        filtered_df['Order Date'].dt.date
    )['Revenue'].sum().reset_index()

    fig_line = px.line(
        revenue_trend,
        x='Order Date',
        y='Revenue',
        markers=True,
        title="Daily Revenue Trend"
    )

    st.plotly_chart(fig_line, use_container_width=True)

    st.subheader("Top Performing Products")

    top_products = filtered_df.groupby(
        'Product'
    )['Revenue'].sum().reset_index()

    top_products = top_products.sort_values(
        by='Revenue',
        ascending=False
    ).head(10)

    fig_bar = px.bar(
        top_products,
        x='Product',
        y='Revenue',
        color='Revenue',
        title="Top 10 Products"
    )

    st.plotly_chart(fig_bar, use_container_width=True)

    st.subheader("Regional Revenue Analysis")

    region_data = filtered_df.groupby(
        'Region'
    )['Revenue'].sum().reset_index()

    fig_pie = px.pie(
        region_data,
        names='Region',
        values='Revenue',
        title="Revenue by Region"
    )

    st.plotly_chart(fig_pie, use_container_width=True)

    st.subheader("Category Analysis")

    category_data = filtered_df.groupby(
        'Category'
    )['Revenue'].sum().reset_index()

    fig_category = px.bar(
        category_data,
        x='Category',
        y='Revenue',
        color='Revenue',
        title="Revenue by Category"
    )

    st.plotly_chart(fig_category, use_container_width=True)

    st.subheader("Filtered Data")
    st.dataframe(filtered_df)

else:
    st.info("Please upload a CSV or Excel file.")
