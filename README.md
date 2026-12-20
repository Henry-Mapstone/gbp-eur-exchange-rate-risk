# GBP/EUR Exchange-Rate Risk

A quantitative student project investigating how historical exchange-rate movements can inform contingency budgeting for a UK business paying a euro-denominated invoice.

## Research question

How reliably can historical GBP/EUR exchange-rate movements be used to estimate an appropriate reserve for an invoice payable in three months?

## Method

- Downloaded 312 end-of-month EUR-per-GBP rates for January 2000 through December 2025.
- Calculated the initial GBP cost and the actual cost at settlement for hypothetical invoices.
- Calibrated an inclusive historical percentile using observations whose settlement dates were before 2020.
- Excluded observations crossing the training/testing boundary and tested the fixed buffer on invoices originating in 2020–2025.
- Cross-checked the Excel and Python models and compared seven scenarios.

## Key findings

For a €10,000 invoice payable in three months:

| Target historical coverage | Estimated buffer | Out-of-sample coverage | Average reserve | Maximum shortfall |
| --- | ---: | ---: | ---: | ---: |
| 50% | 0.03% | 52.17% | £2.32 | £393.65 |
| 75% | 2.52% | 91.30% | £216.78 | £179.51 |
| 90% | 5.70% | 100% | £490.52 | £0.00 |
| 95% | 6.89% | 100% | £593.49 | £0.00 |

Without a reserve, 36 of 69 test observations were covered. The 90% historical-percentile model covered all 69; however, this does not guarantee future coverage. Increasing the payment period from one to twelve months raised the 90% model's average reserve from £245.08 to £1,122.96.

## Reproduce the analysis

1. Download **XUMLERS**, the end-of-month exchange-rate series, from the [Bank of England database](https://www.bankofengland.co.uk/boeapps/database/FromShowColumns.asp?CategId=6&FromCategoryList=Yes&HighlightCatValueDisplay=Exchange+rate+%28spot%29+-+Euro+into+sterling&NewMeaningId=REURO&Travel=NIxAZxI1x).
2. Select January 2000 to December 2025 and export a CSV.
3. Save the downloaded file as `gbp_eur.csv` in the same folder as `fx_risk.py`.
4. Run:

```bash
python fx_risk.py
```

Choose option 1 to analyse a custom invoice or option 2 to automatically run the seven sensitivity scenarios. The script uses only the Python standard library.

The source CSV and the Excel workbook containing the full raw series are not included publicly while redistribution permissions for the exchange-rate data remain unconfirmed. The Bank of England's [data reuse terms](https://www.bankofengland.co.uk/legal) apply.

## Limitations

Historical performance isn't a promise of future performance. Three-month periods overlap, market volatility changes, and the number of test observations differs by payment horizon. Month-end rates do not incorporate transaction fees or intramonth variation. This is an educational historical analysis, not financial or trading advice.

## About the project

I built the Excel model and worked through the Python calculations step by step, cross-checking the results and testing different scenarios. My aim was to understand and explain the mathematics and its business application, rather than simply to produce a working program.

**Henry Mapstone | December 2026**

