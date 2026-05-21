import streamlit as st
import pandas as pd
import plotly.express as px
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

# ----------------------------------
# Page Config
# ----------------------------------
st.set_page_config(
    page_title="Customer Segmentation Dashboard",
    layout="wide"
)

st.title("🧑‍🤝‍🧑 Customer Segmentation Dashboard")

# ----------------------------------
# Upload Dataset
# ----------------------------------
uploaded_file = st.file_uploader(
    "Upload CSV File",
    type=["csv"]
)

if uploaded_file is not None:

    # Read Data
    df = pd.read_csv(uploaded_file)

    st.subheader("Dataset Preview")
    st.dataframe(df.head())

    # ----------------------------------
    # Feature Selection
    # ----------------------------------
    features = ['Annual Income', 'Spending Score']

    X = df[features]

    # ----------------------------------
    # Data Scaling
    # ----------------------------------
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # ----------------------------------
    # K-Means Clustering
    # ----------------------------------
    kmeans = KMeans(
        n_clusters=5,
        random_state=42
    )

    df['Cluster'] = kmeans.fit_predict(X_scaled)

    # ----------------------------------
    # KPI Metrics
    # ----------------------------------
    col1, col2, col3 = st.columns(3)

    col1.metric("Total Customers", len(df))
    col2.metric("Total Clusters", df['Cluster'].nunique())
    col3.metric(
        "Average Spending Score",
        round(df['Spending Score'].mean(), 2)
    )

    # ----------------------------------
    # Cluster Visualization
    # ----------------------------------
    st.subheader("Customer Segments")

    fig = px.scatter(
        df,
        x='Annual Income',
        y='Spending Score',
        color='Cluster',
        hover_data=['CustomerID'],
        title="Customer Segmentation using K-Means"
    )

    st.plotly_chart(fig, use_container_width=True)

    # ----------------------------------
    # Cluster Summary
    # ----------------------------------
    st.subheader("Cluster Analysis")

    cluster_summary = df.groupby('Cluster')[
        ['Annual Income', 'Spending Score']
    ].mean()

    st.dataframe(cluster_summary)

    # ----------------------------------
    # Customer Insights
    # ----------------------------------
    st.subheader("Business Insights")

    for cluster in sorted(df['Cluster'].unique()):

        cluster_data = df[df['Cluster'] == cluster]

        avg_income = cluster_data['Annual Income'].mean()
        avg_spending = cluster_data['Spending Score'].mean()

        st.write(
            f"Cluster {cluster}: "
            f"Avg Income = {avg_income:.2f}, "
            f"Avg Spending Score = {avg_spending:.2f}"
        )

else:
    st.info("Please upload a customer dataset.")
