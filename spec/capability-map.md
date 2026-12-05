# Capability Map: World Bank Employment Outlook

| Module id | Responsibility | Depends on |
|---|---|---|
| data-pipeline | Ingest and validate annual World Bank employment and population indicators through a repeatable script | — |
| analysis | Explore coverage, trends, and missingness; produce EDA visualizations | data-pipeline |
| forecasting | Compare multiple forecasting models against a last-observation baseline using time-ordered evaluation | data-pipeline |
| prediction-api | Serve next-year predictions for one country or a population-weighted all-country estimate; expose health and Prometheus metrics | forecasting |
| delivery-quality | Unit-test API, models, and logging with isolated fixtures and temporary storage; provide one test command and a Docker image | data-pipeline, forecasting, prediction-api |

Build order: data-pipeline → analysis and forecasting → prediction-api → delivery-quality.

## Proposed Business Outcome

Give labor-market and economic-planning analysts a repeatable estimate of the next annual employment-to-population ratio (ages 15+, total) for an individual country or a population-weighted combined estimate. The forecast is an analytical aid, not a causal or policy recommendation.

## Proposed Verification

- One command runs all unit tests without reading production models or logs.
- Tests cover API responses and validation, model fit/predict behavior, and structured logging.
- Ingestion can be run independently and validates external World Bank responses.
- Multiple models are compared to a last-observation baseline with time-ordered evaluation and a visualization.
- EDA includes visualizations of coverage and employment trends.
- Docker builds and serves the API; `/health` and `/metrics` provide operational checks.
- API supports an individual country and the combined estimate.

## Decisions To Confirm

- Use next-year employment-to-population ratio as the prediction target.
- Use a population-weighted combination for the all-country estimate.
- Treat Docker as the deployment deliverable until a cloud host is specified.
- A public GitHub URL requires a GitHub repository and permission to publish; neither is configured in this empty workspace.