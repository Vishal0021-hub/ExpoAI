# Model Evaluation Report (Walk-Forward Validation)

Generated: 2026-11-26T17:04:40.255845+00:00

Each target is evaluated independently using rolling-origin walk-forward validation across 1, 3, and 6-month horizons.
Every candidate model is benchmarked directly against the **Naive** baseline.

## Freight Index Proxy (US Deep Sea Freight PPI) (`freight_proxy`, Index (Jun 1988 = 100))
- **Rolling Origins:** 13 (`2025-04-01` to `2026-04-01`)
- **Selected Model (Lowest Overall RMSE):** `arima` (Beats Naive RMSE: **True**)

| Model | Overall MAE | Overall RMSE | Overall MAPE (%) | Error Std | 1m RMSE | 3m RMSE | 6m RMSE | vs Naive RMSE |
|---|---|---|---|---|---|---|---|---|
| `naive` | 34.6576 | 45.4473 | 7.24% | 29.5894 | 15.0555 | 31.8039 | 71.9941 | Baseline |
| `arima` | 34.6959 | 45.2036 | 7.27% | 29.1627 | 16.0690 | 31.6323 | 71.5856 | -0.54% |
| `sarima` | 36.5585 | 47.0951 | 7.68% | 29.8810 | 15.3265 | 33.5436 | 73.9438 | +3.63% |
| `prophet` | 36.6759 | 45.3744 | 8.18% | 26.8884 | 37.2552 | 40.7338 | 57.0163 | -0.16% |

## Coal, Australian (`coal_australia`, $/mt)
- **Rolling Origins:** 13 (`2025-04-01` to `2026-04-01`)
- **Selected Model (Lowest Overall RMSE):** `naive` (Beats Naive RMSE: **False**)

| Model | Overall MAE | Overall RMSE | Overall MAPE (%) | Error Std | 1m RMSE | 3m RMSE | 6m RMSE | vs Naive RMSE |
|---|---|---|---|---|---|---|---|---|
| `naive` | 10.4846 | 14.0376 | 8.16% | 9.3947 | 7.5369 | 12.6677 | 18.8660 | Baseline |
| `arima` | 11.5133 | 14.6377 | 9.09% | 9.0977 | 7.8832 | 13.4943 | 19.0384 | +4.27% |
| `sarima` | 12.0757 | 15.4318 | 9.53% | 9.6704 | 7.9038 | 14.1885 | 20.1901 | +9.93% |
| `prophet` | 42.6372 | 45.3705 | 36.86% | 15.6103 | 49.1365 | 46.2485 | 40.5822 | +223.21% |
