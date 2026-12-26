# Solar growth in Nigeria

How fast is solar growing in Nigeria, and what can the data really show? This project uses monthly
trade data from 2017 to November 2026, with a small scan of public posts on X and Facebook for context.

## Findings

All comparisons cover January to November, because the 2026 data ends in November.

- **Panels:** China shipped 2,772 MW of solar panels to Nigeria in 2026, up 86% on 2025 and about 14 times the 2021 level.
- **Rank:** Nigeria was Africa's second-largest destination for Chinese panels in 2026, behind South Africa.
- **Cells:** shipments of solar cells, the parts used to make panels, rose from 556 MW to 5,015 MW.
- **Recorded electricity:** solar was only 0.3% of Nigeria's recorded electricity in 2025.

![Panels by year](charts/1_panels_by_year.png)
![Panels and cells by month](charts/2_panels_and_cells_by_month.png)
![Africa ranking](charts/3_africa_ranking.png)
![Cells by country](charts/4_cells_by_country.png)

## What this does not show

- **Shipments are not installations.** No source here counts panels actually installed in Nigeria.
- **Nigeria may not be the final destination.** Customs data records the first country goods are shipped to.
  Cell shipments were about 17 times Nigeria's reported 300 MW panel-making capacity, and Kenya, Ghana,
  Tanzania and Djibouti saw similar jumps. The National Bureau of Statistics (NBS) also recorded
  ₦102 billion of solar panel *exports* from Nigeria in Q3 2026, mostly to the United States.
- **Part of the rise is timing.** China ended its solar export tax rebate on 1 April 2026, and buyers rushed to
  order before it. Leaving out March in both years, panel shipments still rose 73%.
- **MW figures are estimates.** Ember calculates them from export value and average prices.
- **China only.** Panels bought from other countries are not included.
- **Recorded solar electricity probably misses most rooftop systems**, so 0.3% is likely too low.

NBS figures point the same way: panel imports were worth ₦247.67 billion in Q3 2026, against ₦92.00 billion
in Q3 2025. They are higher than Ember's panel values and may not cover the same goods, so the two are not combined.

## The social media scan

I looked at 46 public results from web searches of X (26) and Facebook (20) in December 2026. They were read as search
previews, not collected from inside either site.

- 32 of the 46 came from sellers, including all 20 on Facebook.
- The reasons people and sellers gave were daily blackouts, fuel costs, falling equipment prices and paying in instalments.

This is a small sample shaped by the search words, so it gives context and is **not** evidence of growth.
`data/social_posts_sample.csv` holds only grouped counts. No names, handles or posts are stored.

## Run it

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python analysis.py
```

## Sources

- [Ember, China's solar PV exports](https://ember-energy.org/data/china-solar-exports-data/) (CC BY 4.0), updated
  22 December 2026. The file here keeps only African countries.
- [Our World in Data energy dataset](https://github.com/owid/energy-data) (CC BY 4.0), for recorded electricity.
- NBS and Rural Electrification Agency figures, read from news reports linked in `data/official_figures.csv`,
  not from the original releases.
- [pv magazine](https://www.pv-magazine.com/2026/01/09/china-to-abolish-solar-export-tax-rebates-from-april/), on the tax rebate.
