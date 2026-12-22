# Northern Range audit · Issue 1

**First prediction test.** Using information available at the forecast date, do wolf and elk indices, winter conditions and harvest improve next-year predictions of Northern Range wolf and elk indices over repeating the latest available value?

Score mean absolute error separately for each species on identical target years. Compare a population-only model with the same model plus winter and harvest to isolate their predictive contribution. These comparisons cannot establish causation.

**Proposed timing for review.** Freeze inputs on 31 December of year t and forecast year t+1. Use the most recent observation actually available by that date. A December count published the following spring is unavailable for that forecast. Confirm how winter surveys map to calendar years before accepting this schedule.

## How to read the ledger

[Audit CSV](audit.csv) covers both species for 1995–2025. The reference column comes from [Mech Table 2](https://doi.org/10.1002/wlb3.01358) via the original project CSV. Other than the Tallian comparison below, source links are [NPS annual reports](https://www.nps.gov/yell/learn/science-publications-reports.htm). Page fragments use PDF page numbers. Links without page fragments are search leads only. Dates and areas describe comparators. A blank comparator means no tabulated or narrative comparison has been recorded. Chart estimates have separate columns. The 2024–25 rows extend the audit only.

Matching numbers alone do not verify identical spatial definitions or rule out retrospective revisions. Release dates, quantitative uncertainty and processing of the reference indices remain unresolved. All eligibility decisions await review. No model inputs have changed.

## Early-winter wolf estimates

[Figure 1 of the 2014 NPS report](https://www.nps.gov/yell/learn/nature/upload/2014-wolf-report.pdf#page=2) shows early-winter counts for 1995–2014. All 20 Northern Range bars agree with the reference to the nearest wolf, including the three disputed years. The figure may share underlying records with Mech. This establishes numerical consistency only. The six chart-only years still need pack-level checks.

For reproducibility, the PDF plot spans 326 drawing units for 200 wolves. Read the middle series of bars in year order, counting each filled and outlined rectangle once. The ledger preserves those heights and the rounded result of multiplying by 200/326. Treat a one-wolf difference cautiously because the chart has limited resolution. Do not overwrite annual totals with chart readings.

## Missing elk surveys

The [2015 NPS report, Figure 2, note b](https://www.nps.gov/yell/upload/WOLF-REPORT-2015-WEB-_R.PDF#page=2) identifies [three winters without official counts](elk_winters.csv). Both calendar years of each winter have entries in Table 2. We need the season convention and derivation before using these entries as direct observations. Missing surveys alone cannot tell us whether an index was smoothed or interpolated.

## First discrepancies to review

- [2001 report, PDF p.12](https://www.nps.gov/yell/learn/nature/upload/wolfrpt01.pdf#page=12) describes approximately 72 wolves in 2000 and 77 in 2001 versus 65 and 70 in the reference. Check pack assignments and subsequent revisions.
- [2008 report, PDF p.9](https://www.nps.gov/yell/learn/nature/upload/wolf-ar-2008.pdf#page=9) gives 48 adults and 8 pups versus 57 total in the reference. Verify any revised year-end total.
- [2023 report, PDF p.12](https://www.nps.gov/yell/learn/nature/upload/2023-Wolf-Report-final_web.pdf#page=12) lists 654 elk inside the park on 16 December 2022. The reference gives 1,727. The report's sector counts sum to 5,796 while the stated total is 5,976. Retain all figures separately until the original survey and the derivation of the index are available. The 2023 helicopter classification has different coverage and method. Leave the missing 2023 reference value blank.

## Remaining checks

1. Reconstruct the early wolf totals and 2014 pack geography. Resolve mismatches against original pack records.
2. Obtain sector-level elk trend surveys and the Yellowstone Center for Resources processing notes for Table 2. Record any detection correction, smoothing window, interpolation or future-year dependency. Do not infer processing from the numerical pattern.
3. Establish first usable release dates, observation uncertainty and applicable boundaries. Retain the historical experiments as retrospective comparisons until then.
4. A second reviewer should independently transcribe discrepancies, document the resolution and agree the forecast cutoff before refitting.

## Elk survey comparison, 1995–2015

[Tallian et al. (2017), Table S1](https://qanr.usu.edu/wild/labs/macnulty-lab/files/tallian-et-al-2017-functional-ecology.pdf#page=17) separates whole-herd and park values before and after correction for detection. The [comparison file](elk_survey_comparison.csv) retains all four columns. The ledger uses the park column before correction. Neither park series matches Mech in any of the 21 same-labelled years. This comparison alone cannot establish which series is more accurate.

- [Appendix S1](https://qanr.usu.edu/wild/labs/macnulty-lab/files/tallian-et-al-2017-functional-ecology.pdf#page=13) uses the entire series to estimate 1996, 1997, 2006 and 2014. Exclude those estimates from independent validation and from historical predictors. The extra 1997 gap relative to the NPS list needs reconciliation.
- Some park shares and detection adjustments use neighbouring years. Even a dated survey can have a derived park value. Obtain the year-specific processing history before admitting any of these predictors.
- Dates follow the paper's US format. Winter 1995 includes a December 1994 survey. The 1999 row lists both January 1998 and February 1999. Check the original logs before assigning dates. Blank dates indicate interpolation.
- These findings apply to Tallian's series only. Mech's processing and the first availability of the underlying records remain unknown. The comparison is for review only and does not feed the model.
