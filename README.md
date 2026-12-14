# DATHEON: Superstore Sales Analysis

Analysis of customer purchase volume, monthly seasonality, category-wise revenue and discount sensitivity for the Superstore dataset (2015-2018, 9,994 line items, 5,009 orders, 793 customers), using Python (Pandas, Matplotlib, Seaborn).

## Repository structure

```
Superstore-Sales-Analysis/
├── task_1.py                  # Full pipeline as a script: clean -> aggregate -> plot
├── superstore_analysis.ipynb  # Same analysis as a notebook, with narrative and executive takeaways
├── superstore_sales.csv       # Source dataset
├── visualizations/            # Charts exported by the script and notebook (PNG)
├── requirements.txt
└── README.md
```

## How to run

```bash
pip install -r requirements.txt

python task_1.py                        # prints summaries, saves charts to visualizations/
jupyter notebook superstore_analysis.ipynb   # or open the notebook in VS Code
```

Both read `superstore_sales.csv` from the repository folder.

## Method

1. **Load and clean.** The CSV is a flattened export of the full Superstore workbook. Two lookup tables (regional managers, returned order IDs) are appended below the orders, which appear as ~800 empty rows. They are split out, not imputed. The returns list is kept and flagged on each order. The 11 missing Postal Codes (all Burlington, VT) are filled. No duplicate rows remain.
2. **Dates.** `Order Date` is parsed as `%m/%d/%Y`, then Year, Month and Year-Month are derived.
3. **Aggregate.** Sales, profit, margin, orders and units by Category, Region and Segment, plus sub-category, state, customer and discount-band views.
4. **Visualize.** Monthly sales velocity, seasonality, discount vs profit scatter, and more (below).
5. **Document.** Observations are written as Markdown in the notebook.

## Executive takeaways

Totals: sales **$2.30M**, profit **$286K**, margin **12.5%**.

1. **Strong seasonality.** September, November and December deliver **43.5%** of annual sales; January-February only 6.5%. November is the peak.
2. **Growing and more profitable.** Sales rose from $484K (2015) to $733K (2018), a 14.8% CAGR; margin improved from 10.2% to 12.7%.
3. **Furniture is the weak category.** It has nearly the same revenue as Office Supplies ($742K vs $719K) but a 2.5% margin ($18K profit). Tables (-$17.7K) and Bookcases (-$3.5K) lose money.
4. **Discounts above 20% destroy profit.** Margin is 29.5% with no discount, 11.6% at 11-20%, and negative above 20%. The 1,393 items discounted 30% or more lost **$135K**, equal to 47% of total profit.
5. **Central region underperforms.** 7.9% margin vs 14.9% in the West, and the heaviest discounting (24.0% on average vs 10.9% in the West). Texas, Ohio, Pennsylvania and Illinois are the largest loss-making states.
6. **Loyal but concentrated customers.** 98.5% are repeat buyers (median 6 orders); the top 20% of customers produce 48% of sales; 19.5% of customers have negative lifetime profit.
7. **Returns.** 5.9% of orders (7.9% of sales value) were returned.

Full write-up with supporting tables and caveats is in the notebook.

## Visualizations

| | |
|---|---|
| ![Sales and profit by category, region, segment](visualizations/01_sales_profit_by_category_region_segment.png) | ![Margin heatmap](visualizations/02_profit_margin_region_x_category.png) |
| ![Profit by sub-category](visualizations/03_profit_by_subcategory.png) | ![Monthly sales velocity](visualizations/04_monthly_sales_velocity.png) |
| ![Seasonality](visualizations/05_monthly_seasonality.png) | ![Customer purchase volume](visualizations/06_customer_purchase_volume.png) |
| ![Discount vs profit](visualizations/07_discount_vs_profit_scatter.png) | ![Profit by discount band](visualizations/08_discount_band_profit.png) |

## Notes and limitations

- Discount and profit are observational. Deep discounts may coincide with clearance of items already priced below cost, so the effect of a discount cap on sales volume cannot be read directly from this data.
- The data is a sample dataset, not a live retailer.

## Author

Yogesh Shah - [github.com/yogesh1548](https://github.com/yogesh1548)
