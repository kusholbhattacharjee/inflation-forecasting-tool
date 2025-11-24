"""
Inflation Forecasting Dashboard
Simple Streamlit app to display model predictions
"""
import streamlit as st
import pandas as pd
import numpy as np
import sqlite3
import pickle
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os

# Page configuration
st.set_page_config(
    page_title="Inflation Forecasting Dashboard",
    page_icon="📊",
    layout="wide"
)

# Cache data loading
@st.cache_data
def load_data():
    """Load inflation data from database"""
    db_path = '../data/inflation.db'
    conn = sqlite3.connect(db_path)

    # Load monthly inflation data
    query = "SELECT * FROM v_monthly_inflation ORDER BY date"
    df = pd.read_sql_query(query, conn)
    df['date'] = pd.to_datetime(df['date'])

    # Load ML features for predictions
    query_ml = "SELECT * FROM v_ml_features ORDER BY date"
    df_ml = pd.read_sql_query(query_ml, conn)
    df_ml['date'] = pd.to_datetime(df_ml['date'])

    conn.close()
    return df, df_ml

@st.cache_resource
def load_model():
    """Load trained ML model"""
    model_path = '../models/inflation_model.pkl'
    metadata_path = '../models/model_metadata.pkl'

    with open(model_path, 'rb') as f:
        model = pickle.load(f)

    with open(metadata_path, 'rb') as f:
        metadata = pickle.load(f)

    return model, metadata

def make_forecast(model, df_ml, n_months=6):
    """Generate n-month forecast"""
    # Get latest features
    latest = df_ml.tail(1)[['lag_1', 'lag_2', 'lag_3']].values

    forecasts = []
    current_features = latest.copy()

    for i in range(n_months):
        # Predict next month
        pred = model.predict(current_features)[0]
        forecasts.append(pred)

        # Update features for next prediction
        current_features = np.array([[pred, current_features[0][0], current_features[0][1]]])

    return forecasts

# Main app
def main():
    # Header
    st.title("📊 Inflation Forecasting Dashboard")
    st.markdown("### Real-time inflation analysis and ML-based predictions")
    st.markdown("---")

    # Load data and model
    df, df_ml = load_data()
    model, metadata = load_model()

    # Get latest values
    latest_inflation = df['inflation_rate_yoy'].iloc[-1]
    latest_date = df['date'].iloc[-1]
    prev_inflation = df['inflation_rate_yoy'].iloc[-2]
    inflation_change = latest_inflation - prev_inflation

    # Top metrics row
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Current Inflation (CPI)",
            f"{latest_inflation:.2f}%",
            f"{inflation_change:+.2f}%"
        )

    with col2:
        st.metric(
            "Model Accuracy (R²)",
            f"{metadata['test_r2']:.2%}",
            "Test Set"
        )

    with col3:
        st.metric(
            "Prediction Error (MAE)",
            f"{metadata['test_mae']:.2f}pp",
            "Test Set"
        )

    with col4:
        st.metric(
            "Data Updated",
            latest_date.strftime("%b %Y"),
            "Monthly"
        )

    st.markdown("---")

    # Forecast horizon selector
    st.subheader("🔮 Inflation Forecast")
    forecast_months = st.slider("Select forecast horizon (months)", 1, 12, 6)

    # Generate forecast
    forecasts = make_forecast(model, df_ml, forecast_months)

    # Create forecast dataframe
    last_date = df['date'].iloc[-1]
    forecast_dates = pd.date_range(start=last_date + pd.DateOffset(months=1), periods=forecast_months, freq='MS')
    forecast_df = pd.DataFrame({
        'date': forecast_dates,
        'forecast': forecasts
    })

    # Plotting section
    col_left, col_right = st.columns([2, 1])

    with col_left:
        # Historical + Forecast Chart
        fig = go.Figure()

        # Historical data (last 24 months)
        recent_df = df.tail(24)
        fig.add_trace(go.Scatter(
            x=recent_df['date'],
            y=recent_df['inflation_rate_yoy'],
            mode='lines+markers',
            name='Historical',
            line=dict(color='#1f77b4', width=3),
            marker=dict(size=6)
        ))

        # Forecast
        fig.add_trace(go.Scatter(
            x=forecast_df['date'],
            y=forecast_df['forecast'],
            mode='lines+markers',
            name='Forecast',
            line=dict(color='#ff7f0e', width=3, dash='dash'),
            marker=dict(size=8, symbol='diamond')
        ))

        # Fed target line
        fig.add_hline(
            y=2.0,
            line_dash="dot",
            line_color="red",
            annotation_text="Fed Target (2%)",
            annotation_position="right"
        )

        fig.update_layout(
            title="Inflation Rate: Historical & Forecast",
            xaxis_title="Date",
            yaxis_title="Inflation Rate (YoY %)",
            hovermode='x unified',
            height=400,
            showlegend=True
        )

        st.plotly_chart(fig, use_container_width=True)

    with col_right:
        # Forecast summary
        st.markdown("#### Forecast Summary")
        st.markdown(f"**Current:** {latest_inflation:.2f}%")
        st.markdown(f"**1-Month:** {forecasts[0]:.2f}%")
        st.markdown(f"**3-Month:** {forecasts[min(2, len(forecasts)-1)]:.2f}%")
        st.markdown(f"**6-Month:** {forecasts[min(5, len(forecasts)-1)]:.2f}%")

        # Trend indicator
        trend = "📈 Rising" if forecasts[-1] > latest_inflation else "📉 Falling"
        st.markdown(f"**Trend:** {trend}")

        # Distance from target
        target_distance = abs(forecasts[-1] - 2.0)
        st.markdown(f"**Distance from Target:** {target_distance:.2f}pp")

    st.markdown("---")

    # Historical trends
    st.subheader("📈 Historical Trends")

    # Long-term chart
    fig2 = go.Figure()

    fig2.add_trace(go.Scatter(
        x=df['date'],
        y=df['inflation_rate_yoy'],
        mode='lines',
        name='CPI Inflation',
        line=dict(color='#2ca02c', width=2),
        fill='tozeroy'
    ))

    fig2.add_hline(
        y=2.0,
        line_dash="dash",
        line_color="red",
        annotation_text="Fed Target"
    )

    fig2.update_layout(
        title="10-Year Inflation History",
        xaxis_title="Date",
        yaxis_title="Inflation Rate (YoY %)",
        height=300,
        showlegend=False
    )

    st.plotly_chart(fig2, use_container_width=True)

    # Statistics
    st.markdown("---")
    st.subheader("📊 Model Information")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("**Model Type**")
        st.write("Linear Regression")
        st.markdown("**Features**")
        st.write(", ".join(metadata['features']))

    with col2:
        st.markdown("**Training Metrics**")
        st.write(f"R² Score: {metadata['test_r2']:.4f}")
        st.write(f"RMSE: {metadata['test_rmse']:.4f}")
        st.write(f"MAE: {metadata['test_mae']:.4f}")

    with col3:
        st.markdown("**Data Sources**")
        st.write("FRED API")
        st.write(f"Records: {len(df)}")
        st.write(f"Date Range: {df['date'].min().year}-{df['date'].max().year}")

    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center'>
        <p style='color: #666; font-size: 0.9em;'>
            Built with Streamlit | Data from Federal Reserve Economic Data (FRED)
        </p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == '__main__':
    main()
