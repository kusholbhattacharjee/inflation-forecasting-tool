"""
Quick script to train the model without running full notebook
"""
import pandas as pd
import numpy as np
import sqlite3
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import pickle
import os

print("Training Inflation Forecasting Model...")
print("="*60)

# Load data
db_path = '../data/inflation.db'
conn = sqlite3.connect(db_path)
query = "SELECT * FROM v_ml_features ORDER BY date"
df = pd.read_sql_query(query, conn)
conn.close()

df['date'] = pd.to_datetime(df['date'])
print(f"✓ Loaded {len(df)} records")

# Prepare features
feature_cols = ['lag_1', 'lag_2', 'lag_3']
target_col = 'target'

df_clean = df.dropna(subset=feature_cols + [target_col])
X = df_clean[feature_cols]
y = df_clean[target_col]

# Train-test split (80/20)
split_idx = int(len(X) * 0.8)
X_train, X_test = X[:split_idx], X[split_idx:]
y_train, y_test = y[:split_idx], y[split_idx:]

print(f"✓ Training set: {len(X_train)} samples")
print(f"✓ Test set: {len(X_test)} samples")

# Train model
model = LinearRegression()
model.fit(X_train, y_train)
print(f"✓ Model trained")

# Evaluate
y_test_pred = model.predict(X_test)
test_rmse = np.sqrt(mean_squared_error(y_test, y_test_pred))
test_mae = mean_absolute_error(y_test, y_test_pred)
test_r2 = r2_score(y_test, y_test_pred)

print(f"\nModel Performance:")
print(f"  RMSE: {test_rmse:.4f}")
print(f"  MAE:  {test_mae:.4f}")
print(f"  R²:   {test_r2:.4f}")

# Save model
model_path = '../models/inflation_model.pkl'
with open(model_path, 'wb') as f:
    pickle.dump(model, f)

metadata = {
    'features': feature_cols,
    'target': target_col,
    'test_r2': test_r2,
    'test_rmse': test_rmse,
    'test_mae': test_mae
}

metadata_path = '../models/model_metadata.pkl'
with open(metadata_path, 'wb') as f:
    pickle.dump(metadata, f)

print(f"\n✓ Model saved to: {model_path}")
print("="*60)
