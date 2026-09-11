# Data Provenance

## Primary source

FDA openFDA Drug Adverse Event API:

https://api.fda.gov/drug/event.json

Documentation:

https://open.fda.gov/apis/drug/event/

## Reporting window

The project intentionally fixes the analysis window to:

- start: `2024-01-01`
- end: `2024-12-31`

This avoids silently mixing different time windows between runs.

## Dynamic-data caveat

FDA adverse-event data can be updated over time. A query run later may not produce exactly the same totals as an earlier query, even for the same historical received-date window.

For that reason, every extraction writes:

`data/snapshot/extraction_metadata.json`

including:

- access timestamp
- endpoint
- date window
- API metadata returned with the query
- watchlist
- exact analytical configuration

The committed CSV outputs should be interpreted as a **dated analytical snapshot**.

## Aggregate queries

The project uses aggregate/count queries rather than publishing patient-level records.

Core fields:

- `receivedate`
- `patient.drug.openfda.generic_name`
- `patient.reaction.reactionmeddrapt`

The `.exact` suffix is used when counting full reaction phrases, following openFDA documentation.

## API key

The workload is intentionally small. The script works without an API key under normal openFDA public limits.

If the environment variable below exists, the script sends it:

`OPENFDA_API_KEY`

The key is never committed to the repository.

## Official interpretation warning

FDA/openFDA explicitly states that adverse-event reports do not prove causation and cannot be used to estimate incidence. Those limitations are part of the analytical design of this project.
