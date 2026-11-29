# Explainable Machine Learning for Vegetable Price Forecasting in Sri Lanka

## 1. Project Overview

This repository contains the implementation and supporting datasets for the MSc research project titled:

**"Explainable Machine Learning for Vegetable Price Forecasting in Sri Lanka: Benchmarking Predictive Performance and Exogenous Drivers under Economic Shocks."**

The study investigates the application of machine learning techniques to forecast vegetable market prices in Sri Lanka and uses Explainable Artificial Intelligence (XAI) techniques to interpret model predictions and examine the contributions of environmental and economic factors.

The study covers three selected vegetables: tomato, carrot, and pumpkin, across three major markets: Pettah, Kandy, and Dambulla, over the period 2019–2025.

## 2. Research Objectives

1. To develop a machine learning framework for forecasting vegetable market prices in Sri Lanka.
2. To evaluate forecasting performance across pre-crisis, crisis, and post-crisis economic regimes.
3. To analyse the individual contributions of weather conditions and economic factors to vegetable market price predictions.
4. To investigate the combined contributions and interaction patterns among selected predictive features.
5. To apply SHAP-based explainability to interpret model predictions and examine variations across economic regimes.

## 3. Research Scope

### Selected Vegetables
- Tomato
- Carrot
- Pumpkin

### Selected Markets
- Pettah
- Kandy
- Dambulla

### Study Period
2019-2025

### Economic Regimes
- Pre-crisis: 2019-2021
- Crisis: 2022
- Post-crisis: 2023-2025

## 4. Data Sources

| Data Category | Source |
| Vegetable market prices | Hector Kobbekaduwa Agrarian Research and Training Institute (HARTI) |
| Supplementary vegetable price records | Central Bank of Sri Lanka |
| Diesel prices | Ceylon Petroleum Corporation (CPC) |
| Inflation rates | Department of Census and Statistics (DCS), National Consumer Price Index (NCPI) |
| Weather data | Open-Meteo |

Refer to `docs/data_sources.md` for further details.

## 5. Repository Structure

- `data/` – Raw, intermediate, and processed datasets.
- `src/` – Python implementation of data processing, feature engineering, modelling, evaluation, and explainability.
- `outputs/` – Generated figures, tables, and reports.
- `models/` – Saved model artefacts, where applicable.
- `docs/` – Data dictionary, methodology, data sources, and experiment documentation.
- `tests/` – Tests for selected project components.

## 6. Methodology Overview

The research workflow consists of the following stages:

1. Data collection and integration.
2. Data quality assessment and preprocessing.
3. Missing-value analysis and handling.
4. Feature engineering.
5. Dataset preparation and chronological splitting.
6. Machine learning model development.
7. Model performance evaluation.
8. SHAP-based explainability and feature interaction analysis.
9. Comparison across economic regimes.

## 7. Installation and Environment Setup

Clone the repository:

```
git clone https://github.com/YOUR-USERNAME/explainable-vegetable-price-forecasting-sri-lanka.git
cd explainable-vegetable-price-forecasting-sri-lanka
```

Create a virtual environment:

```
python -m venv .venv
```

Activate the environment on Windows:

```
.venv\Scripts\activate
```

Install the required dependencies:

```
pip install -r requirements.txt
```

## 8. Running the Project

The project code is organised into separate stages.

Run the relevant scripts or notebooks in the following order:

1. Data preprocessing
2. Feature engineering
3. Dataset integration
4. Model development
5. Model evaluation
6. SHAP explainability analysis

Refer to the individual folders and documentation for execution instructions and configuration details.

## 9. Results and Outputs

The repository includes supporting research outputs such as:

- Exploratory data analysis figures.
- Data quality and missing-value summaries.
- Model performance evaluation tables.
- Actual versus predicted price visualisations.
- SHAP summary and dependence plots.
- Feature interaction analysis.

## 10. Reproducibility

The repository provides the source code, environment dependencies, data documentation, and experiment configurations to support reproducibility.

Some original datasets or external data files may not be redistributed due to source-provider conditions. Refer to `data/README.md` for dataset availability and access instructions.

## 11. Limitations

The findings are based on the selected vegetables, markets, study period, and available secondary data. Missing observations, data-source differences, and the temporal availability of external variables are considered in the data preparation and interpretation processes.

## 12. Author and Academic Project

MSc in Computer Science

This repository is maintained for academic research purposes.

