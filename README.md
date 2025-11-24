# 📊 Inflation Forecasting Tool

An end-to-end data science project demonstrating a complete financial services workflow: data ingestion, SQL analysis, machine learning, and web dashboard deployment.

## 🎯 Project Overview

This tool forecasts inflation rates using real-time economic data from the Federal Reserve (FRED API). It simulates a typical financial services workflow where:
1. **Data Team** fetches economic indicators
2. **Analysts** query data using SQL views
3. **Data Scientists** build predictive models
4. **Stakeholders** view insights through an interactive dashboard

## 🏗️ Architecture

```
FRED API → SQLite Database → SQL Views → ML Model → Streamlit Dashboard
```

### Components

- **Data Layer**: FRED API integration + SQLite database
- **Analysis Layer**: SQL views for business analysts
- **ML Layer**: Simple linear regression model
- **Presentation Layer**: Streamlit web dashboard

## 📁 Project Structure

```
inflation-forecasting-tool/
├── data/
│   ├── fetch_data.py          # FRED API data fetcher
│   └── inflation.db           # SQLite database
├── sql/
│   └── create_views.sql       # Analyst SQL views
├── notebooks/
│   ├── model_development.ipynb # Full ML workflow
│   └── train_model.py          # Quick model training script
├── app/
│   └── streamlit_app.py       # Interactive dashboard
├── models/
│   ├── inflation_model.pkl    # Trained model
│   └── model_metadata.pkl     # Model metrics
├── requirements.txt
└── README.md
```

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- FRED API Key (free from [https://fred.stlouisfed.org](https://fred.stlouisfed.org))

### Installation

```bash
# Clone the repository
git clone https://github.com/kusholbhattacharjee/inflation-forecasting-tool.git
cd inflation-forecasting-tool

# Install dependencies
pip install -r requirements.txt
```

### Setup & Run

**Step 1: Fetch Data**
```bash
cd data
python fetch_data.py
```

**Step 2: Train Model**
```bash
cd ../notebooks
python train_model.py
```

**Step 3: Launch Dashboard**
```bash
cd ../app
streamlit run streamlit_app.py
```

The dashboard will open at `http://localhost:8501`

## 📊 Data Sources

### FRED Datasets Used

| Dataset | FRED Code | Description |
|---------|-----------|-------------|
| CPI | CPIAUCSL | Consumer Price Index (All Urban Consumers) |
| PCE | PCEPI | Personal Consumption Expenditures Price Index |

**Data Coverage**: 10 years of monthly data (~120 observations)

## 🗃️ SQL Views

The project includes 4 analyst-friendly SQL views:

### 1. `v_monthly_inflation`
Year-over-year inflation rates for both CPI and PCE

### 2. `v_inflation_moving_avg`
3-month moving averages for trend analysis

### 3. `v_inflation_momentum`
Month-over-month changes and trend classification

### 4. `v_ml_features`
Feature engineered data ready for machine learning

**Example Query:**
```sql
SELECT date, inflation_rate_yoy, cpi_3month_ma
FROM v_inflation_moving_avg
WHERE date >= '2023-01-01'
ORDER BY date DESC;
```

## 🤖 Machine Learning Model

### Model Type
**Simple Linear Regression**

### Features
- `lag_1`: Inflation rate 1 month ago
- `lag_2`: Inflation rate 2 months ago
- `lag_3`: Inflation rate 3 months ago

### Performance Metrics
- **R² Score**: 0.6226
- **RMSE**: 0.1944 percentage points
- **MAE**: 0.1584 percentage points

### Why Simple Linear Regression?
- ✅ Interpretable and explainable
- ✅ Fast training and prediction
- ✅ Sufficient accuracy for this use case
- ✅ Easy to update with new data

## 📈 Dashboard Features

### Interactive Visualizations
1. **Current Inflation Gauge** - Latest CPI reading with trend
2. **6-Month Forecast** - ML-based predictions
3. **Historical Trends** - 10-year inflation history
4. **Model Metrics** - Accuracy and performance stats

### Key Metrics Displayed
- Current inflation rate
- Predicted next-month inflation
- Model accuracy (R² score)
- Distance from Fed's 2% target
- Trend direction (rising/falling)

## 🔄 Workflow Simulation

This project simulates a real financial services workflow:

### 1. Data Engineering (data/fetch_data.py)
```python
# Data engineers fetch economic data daily
python fetch_data.py
# → Creates/updates SQLite database
```

### 2. Data Analysis (sql/create_views.sql)
```sql
-- Analysts query inflation trends
SELECT * FROM v_monthly_inflation
WHERE inflation_rate_yoy > 2.0;
```

### 3. Data Science (notebooks/model_development.ipynb)
```python
# Data scientists train predictive models
model = LinearRegression()
model.fit(X_train, y_train)
```

### 4. Business Intelligence (app/streamlit_app.py)
```python
# Stakeholders view forecasts on dashboard
streamlit run streamlit_app.py
```

## 🧪 Testing the Model

### Run Jupyter Notebook
```bash
cd notebooks
jupyter notebook model_development.ipynb
```

The notebook includes:
- Exploratory data analysis
- Feature engineering
- Model training and evaluation
- Visualizations
- Prediction examples

### Quick Model Training
```bash
cd notebooks
python train_model.py
```

Outputs:
- Trained model saved to `models/inflation_model.pkl`
- Performance metrics displayed
- Model metadata saved

## 📝 Technical Details

### Libraries Used
- **Data**: `pandas`, `numpy`, `fredapi`
- **Database**: `sqlite3`
- **ML**: `scikit-learn`
- **Visualization**: `plotly`, `matplotlib`, `seaborn`
- **Web App**: `streamlit`

### Model Training Approach
1. **Time-based train/test split** (80/20) to avoid data leakage
2. **Feature engineering** using lagged values
3. **No hyperparameter tuning** (intentionally simple)
4. **Rolling forecast** capability for multi-month predictions

### Database Schema
```sql
-- Raw data tables
cpi_data (date, value, created_at)
pce_data (date, value, created_at)

-- Analyst views
v_monthly_inflation
v_inflation_moving_avg
v_inflation_momentum
v_ml_features
```

## 🎓 Learning Outcomes

This project demonstrates:

✅ **Data Engineering**: API integration, database design
✅ **SQL Skills**: View creation, joins, window functions
✅ **Machine Learning**: Supervised learning, model evaluation
✅ **Data Visualization**: Interactive dashboards
✅ **Software Engineering**: Modular code, documentation
✅ **Business Intelligence**: Translating data to insights

## 🔮 Future Enhancements

Potential improvements for production use:

- [ ] Automated daily data updates (cron job)
- [ ] Add more economic indicators (unemployment, GDP)
- [ ] Implement ARIMA or Prophet models
- [ ] Add confidence intervals to forecasts
- [ ] Deploy to cloud (AWS/Azure/GCP)
- [ ] Add user authentication
- [ ] Create REST API endpoints
- [ ] Add email alerts for inflation thresholds

## 📊 Sample Output

### Model Predictions
```
Current Inflation: 3.24%
1-Month Forecast: 3.18%
3-Month Forecast: 3.02%
6-Month Forecast: 2.89%

Trend: 📉 Falling
Distance from Fed Target: 0.89pp
```

### SQL Query Example
```sql
-- Get recent inflation trends
SELECT
    date,
    inflation_rate_yoy,
    cpi_3month_ma,
    inflation_trend
FROM v_inflation_momentum
ORDER BY date DESC
LIMIT 12;
```

## 🤝 Contributing

This is a demonstration project, but improvements are welcome!

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 License

MIT License - Feel free to use this project for learning or as a template for your own work.

## 🙏 Acknowledgments

- **Data Source**: Federal Reserve Bank of St. Louis (FRED)
- **Inspiration**: Real financial services data science workflows
- **Tools**: Python ecosystem for data science

## 📞 Contact

For questions or suggestions about this project, please open an issue on GitHub.

---

**Built with Python, SQL, and Machine Learning** | **Data from FRED API**

*This project simulates a professional financial services workflow for educational purposes.*
