# Data Source Catalog

Every ingested dataset must record: Source Name, Source URL, Retrieval Date, Date Coverage, Frequency, Units, Missing-Value Info, and Licensing/Usage Notes.

## Planned Sources (To Be Verified & Populated in Phase 1)

| Category | Source Name | Official URL | Target Series | Status |
|---|---|---|---|---|
| Commodity | World Bank Commodity Markets (Pink Sheet) | https://www.worldbank.org/en/research/commodity-markets | Coal (Australia, South Africa), Iron ore (`CMO Historical Data Monthly.xlsx`) | Pending Phase 1 |
| Freight | Baltic Dry Index (BDI) or approved open proxy | https://www.balticexchange.com/ | Dry-bulk freight benchmark (index points) | Pending licensing check in Phase 1 |
| Macro Indicators | FRED (Federal Reserve Economic Data) | https://fred.stlouisfed.org/docs/api/fred/ | Brent crude oil, USD/INR exchange rate | Optional until `FRED_API_KEY` is provided |
| Indian Ports | Ministry of Ports, Shipping and Waterways | https://shipmin.gov.in/ | Paradip, Visakhapatnam, Chennai port context | Pending Phase 1 |
