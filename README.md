# RetailMind-360
### Intelligent Demand Forecasting, Inventory Optimization & AI-Powered Retail Analytics

RetailMind-360 is an end-to-end retail analytics platform that combines demand forecasting, inventory replenishment recommendations, interactive business intelligence, and natural-language database analytics.

Built using the M5 Forecasting dataset, SQL Server, XGBoost, Gemini AI, and Streamlit, the platform transforms historical retail sales data into actionable business insights.

---

## 1. Project Overview

Retail businesses must make decisions about demand, inventory, replenishment, and product performance using large volumes of historical sales data.

RetailMind-360 addresses these challenges through five integrated modules:

- **Executive Dashboard:** Monitor retail performance through business KPIs and interactive visualizations.
- **Inventory Planner:** Evaluate product-store inventory positions and compare replenishment policies.
- **Demand Forecast Explorer:** Generate retrospective predictions and future demand forecasts.
- **AI Analytics:** Ask business questions in natural language and retrieve validated SQL-driven insights.
- **Home:** Centralized navigation and platform overview.
## System Architecture
<img width="1754" height="896" alt="RetailMind-360 Architecture Overview" src="https://github.com/user-attachments/assets/c087881f-ef5f-413d-97c4-322f43f41cbd" />

## 2. Key Features

### Executive Dashboard
- Revenue and unit-sales analysis.
- Category and store-level performance.
- Weekly sales trends.
- Product-level business insights.

### Inventory Planner
- Product-store inventory evaluation.
- Demand profile classification.
- Hybrid, forecast-informed, and historical demand policies.
- Reorder-point calculation.
- Replenishment recommendations.
- Policy comparison.

Inventory position is calculated as:

`Inventory Position = On-hand + On-order − Committed Stock`

Recommended reorder quantity:

`Recommended Reorder = max(0, Reorder Point − Inventory Position)`

The recommendation is a simple inventory top-up calculation, not an economic order quantity.

### Demand Forecast Explorer

Two forecasting approaches are implemented:

| Forecast horizon | Model strategy | Output |
|---|---|---|
| 4 weeks | Recursive XGBoost | Weekly forecast path |
| 8 weeks | Recursive XGBoost | Weekly forecast path |
| 13 weeks | Direct XGBoost | Single 13-week-ahead point forecast |

Additional capabilities:
- Historical test-period predictions.
- Actual versus predicted demand visualization.
- Naive baseline comparison.
- MAE, RMSE, and WAPE evaluation.
- Future forecast visualization.
- CSV export.

### AI Analytics

Natural-language analytics powered by Gemini.

Workflow:

`Business Question → Gemini → SQL Generation → SQL Validation → SQL Execution → Results → Visualization`

Features:
- Natural-language business queries.
- Gemini-powered SQL generation.
- SQL Server integration.
- SQL validation before execution.
- Read-only database access.
- Automatic chart detection.
- Interactive Plotly visualizations.
- SQL and CSV downloads.
- Query history.

### SQL Security

The AI analytics workflow includes:
- Approved database table and column restrictions.
- SQL validation using SQLGlot.
- Blocking of unsupported SQL operations.
- Read-only database credentials.
- Query execution safeguards.
- Result row limits and execution timeouts.

These controls provide application-level protection; they should not be considered a substitute for database permissions and infrastructure-level resource limits.

---

## 3. Dataset

**Dataset:** M5 Forecasting – Accuracy

**Source:** Kaggle – Walmart sales forecasting competition.

Dataset: https://www.kaggle.com/competitions/m5-forecasting-accuracy

### Dataset Scale

| Attribute | Value |
|---|---:|
| Products | 3,049 |
| Stores | 10 |
| Categories | 3 |
| Historical weeks | 274 |
| Fact table records | 8,354,260 |
| Historical coverage | 2011–2016 |

The dataset contains historical sales information across products, stores, categories, and time periods.

### Important Business Consideration

The dataset represents historical retail activity. Its forecasts are demonstrations based on historical observations and should not be interpreted as current operational demand predictions.

---

## 4. Technology Stack

| Area | Technologies |
|---|---|
| Programming | Python |
| Frontend | Streamlit |
| Database | Microsoft SQL Server |
| Data Processing | Pandas, NumPy |
| Machine Learning | XGBoost |
| AI Integration | Google Gemini |
| SQL Validation | SQLGlot |
| Visualization | Plotly, Altair, Streamlit |
| Model Artifacts | XGBoost JSON, Joblib |
| Data Storage | Parquet, CSV |
| Version Control | Git, GitHub |

---

## 5. Database Architecture

RetailMind-360 uses a SQL Server star schema.

Database: `RetailMindDB`

### Dimension Tables

- `DimProduct`
- `DimStore`
- `DimWeek`

### Fact Table

- `FactWeeklySales`

The fact table contains product-store-week sales information, including weekly units sold, selling price, and weekly revenue.

### Core Business Metrics

**Total Revenue**

`SUM(weekly_revenue)`

**Total Units Sold**

`SUM(weekly_units_sold)`

**Weighted Average Selling Price**

`SUM(weekly_revenue) / SUM(weekly_units_sold)`

Revenue represents sales revenue, not profit or margin.

---

## 6. Forecasting Methodology

RetailMind-360 uses a global XGBoost forecasting model with engineered time-series features.

Features include:
- Historical demand lags.
- Rolling demand averages.
- Rolling standard deviations.
- Selling-price features.
- Calendar features.
- Product and store information.

### Recursive Forecasting

For 4- and 8-week horizons, predictions are generated sequentially. Each prediction becomes part of the demand history used to construct the next forecast.

The latest observed selling price is held constant throughout the forecast horizon.

### Direct Forecasting

For the 13-week horizon, a separately trained direct XGBoost model predicts demand at the target date 13 weeks after the latest historical observation.

It does not generate intermediate weekly predictions.

### Model Evaluation

The global model metadata reports:

| Metric | Value |
|---|---:|
| Model | Global XGBoost |
| Features | 43 |
| Best iteration | 247 |
| Test WAPE | 37.09% |

Performance varies across individual product-store combinations.

---

## 7. Application Screenshots

Screenshots will be added here after capturing the final application interface.

Suggested screenshots:

1. Home
2. Executive Dashboard
3. Inventory Planner
4. Demand Forecast Explorer
5. AI Analytics

---

## 8. Installation and Setup

### Prerequisites

- Python 3.11
- Microsoft SQL Server
- SQL Server Management Studio
- Git
- Google Gemini API credentials

### Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd RetailMind-360
```

### Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure Environment Variables

Create a local `.env` file containing the database and Gemini configuration required by the application.

Never commit API keys, passwords, or database credentials.

### Prepare the Database and Model Artifacts

Configure the SQL Server database and make sure the required forecasting data and model artifacts are available in their expected project directories.

### Run the Application

```bash
streamlit run app/Home.py
```

---

## 9. Project Structure

```text
RetailMind-360/
│
├── app/
│   ├── Home.py
│   ├── home_content.py
│   │
│   └── pages/
│       ├── 1_Executive_Dashboard.py
│       ├── 2_Inventory_Planner.py
│       ├── 3_Demand_Forecast_Explorer.py
│       └── 4_AI_Analytics.py
│
├── src/
│   ├── data/
│   ├── inventory/
│   └── text_to_sql/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── models/
│   ├── global_forecasting/
│   └── direct_forecasting/
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

*This is a high-level structure; update it to reflect the final repository contents before publishing.*

---

## 10. Limitations and Future Improvements

### Current Limitations

- Historical M5 data ends in April 2016.
- Forecasts are not live retail demand predictions.
- Historical backtests showed systematic underforecasting.
- Future recursive forecasts assume a constant selling price.
- Inventory recommendations do not incorporate supplier lead times, procurement costs, or economic order quantities.
- Revenue analysis does not represent profit or margin.

### Future Enhancements

- Cloud deployment.
- Automated forecasting pipelines.
- Model monitoring and drift detection.
- Advanced inventory optimization.
- Supplier lead-time integration.
- Real-time data ingestion.
- Forecast uncertainty estimation.
- Role-based application access.

---

## 11. Project Objective

RetailMind-360 demonstrates how machine learning, database engineering, business intelligence, and generative AI can be integrated into a unified analytics platform.

The project combines predictive analytics, decision support, and conversational data access to make retail insights more accessible and actionable.

---

**RetailMind-360 | Intelligent Retail Analytics**
