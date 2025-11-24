-- SQL Views for Analyst Queries
-- These views provide business-friendly interfaces to the raw data

-- View 1: Monthly Inflation Rate (Year-over-Year %)
CREATE VIEW IF NOT EXISTS v_monthly_inflation AS
SELECT
    c1.date,
    c1.value as cpi_current,
    c2.value as cpi_year_ago,
    ROUND(((c1.value - c2.value) / c2.value) * 100, 2) as inflation_rate_yoy,
    p1.value as pce_current,
    p2.value as pce_year_ago,
    ROUND(((p1.value - p2.value) / p2.value) * 100, 2) as pce_inflation_yoy
FROM cpi_data c1
LEFT JOIN cpi_data c2
    ON DATE(c1.date, '-12 months') = c2.date
LEFT JOIN pce_data p1
    ON c1.date = p1.date
LEFT JOIN pce_data p2
    ON DATE(p1.date, '-12 months') = p2.date
WHERE c2.value IS NOT NULL
ORDER BY c1.date DESC;

-- View 2: 3-Month Moving Average
CREATE VIEW IF NOT EXISTS v_inflation_moving_avg AS
SELECT
    date,
    inflation_rate_yoy,
    pce_inflation_yoy,
    ROUND(AVG(inflation_rate_yoy) OVER (
        ORDER BY date
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ), 2) as cpi_3month_ma,
    ROUND(AVG(pce_inflation_yoy) OVER (
        ORDER BY date
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ), 2) as pce_3month_ma
FROM v_monthly_inflation
ORDER BY date DESC;

-- View 3: Rate of Change (Month-over-Month)
CREATE VIEW IF NOT EXISTS v_inflation_momentum AS
SELECT
    c1.date,
    ROUND(((c1.value - c2.value) / c2.value) * 100, 2) as cpi_mom_change,
    ROUND(((p1.value - p2.value) / p2.value) * 100, 2) as pce_mom_change,
    CASE
        WHEN ((c1.value - c2.value) / c2.value) > 0.002 THEN 'Accelerating'
        WHEN ((c1.value - c2.value) / c2.value) < -0.002 THEN 'Decelerating'
        ELSE 'Stable'
    END as inflation_trend
FROM cpi_data c1
LEFT JOIN cpi_data c2 ON DATE(c1.date, '-1 month') = c2.date
LEFT JOIN pce_data p1 ON c1.date = p1.date
LEFT JOIN pce_data p2 ON DATE(p1.date, '-1 month') = p2.date
WHERE c2.value IS NOT NULL
ORDER BY c1.date DESC;

-- View 4: ML Feature View (for model training)
CREATE VIEW IF NOT EXISTS v_ml_features AS
SELECT
    m1.date,
    m1.inflation_rate_yoy as target,
    m2.inflation_rate_yoy as lag_1,
    m3.inflation_rate_yoy as lag_2,
    m4.inflation_rate_yoy as lag_3,
    m1.cpi_3month_ma as feature_ma3,
    mom.cpi_mom_change as feature_momentum
FROM v_inflation_moving_avg m1
LEFT JOIN v_inflation_moving_avg m2
    ON DATE(m1.date, '-1 month') = m2.date
LEFT JOIN v_inflation_moving_avg m3
    ON DATE(m1.date, '-2 months') = m3.date
LEFT JOIN v_inflation_moving_avg m4
    ON DATE(m1.date, '-3 months') = m4.date
LEFT JOIN v_inflation_momentum mom
    ON m1.date = mom.date
WHERE m2.inflation_rate_yoy IS NOT NULL
  AND m3.inflation_rate_yoy IS NOT NULL
  AND m4.inflation_rate_yoy IS NOT NULL
ORDER BY m1.date;
