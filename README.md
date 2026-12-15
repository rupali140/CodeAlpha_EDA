# Retail Business Insights: Exploratory Data Analysis

**CodeAlpha Data Analytics Internship · Task 2** · by Rupali Jat

A complete exploratory data analysis of a retailer's sales records: data inspection, cleaning with documented reasons, statistical tests with their assumptions, nine charts, and 13 business insights. Every figure comes from a calculation in the notebook.

![Discount versus profit](visualizations/07_discount_vs_profit.png)

## Business problem

Revenue is growing, but revenue is not profit. Which months, categories, products, regions and customers drive sales, which parts of the business lose money, and what do discounts do to profit?

## Dataset

Tableau's **Sample - Superstore**, the sales records of a *fictional* US retailer (not real company data).

- Original source: https://public.tableau.com/app/learn/sample-data
- Copy used (saved as `data/dataset.csv`): https://raw.githubusercontent.com/leonism/sample-superstore/master/data/superstore.csv
- Size: 10,800 rows and 21 columns in the file; **9,994 order lines** after removing 806 rows that are not sales records. 5,009 orders, 793 customers, 1,850 products, 3 Jan 2015 to 30 Dec 2018.
- Licence note: the GitHub copy has no licence file, so its redistribution terms are unconfirmed. If you publish your own repository, download the original from Tableau and place it at `data/dataset.csv`.

| Column | Meaning |
|---|---|
| Row ID, Order ID | Line number; order (one order can have several lines) |
| Order Date, Ship Date | When the order was placed and shipped |
| Ship Mode | Standard, Second Class, First Class, Same Day |
| Customer ID, Customer Name, Segment | Buyer; Consumer, Corporate or Home Office |
| Country, State, City, Postal Code, Region | Delivery location; Region is Central, East, South or West |
| Product ID, Product Name, Category, Sub-Category | The product (3 categories, 17 sub-categories) |
| Sales, Quantity, Discount, Profit | Revenue (USD), units, discount fraction (0.2 = 20%), profit (USD, can be negative) |

## Technologies

Python, Pandas, NumPy, Matplotlib, Seaborn, Plotly, SciPy, Jupyter.

## Installation and execution

```bash
cd CodeAlpha_EDA
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
jupyter lab notebooks/retail_eda_analysis.ipynb
```

Run all cells (Run > Run All Cells). To see just the cleaning log:

```bash
python -m src.data_cleaning
```

## Project structure

```
CodeAlpha_EDA/
  data/dataset.csv                       the raw file
  notebooks/retail_eda_analysis.ipynb    the full analysis, executed, 13 sections
  src/data_cleaning.py                   cleaning rules with a log of what and why
  visualizations/                        9 required charts + Q-Q plots + 2 interactive HTML files
  docs/LINKEDIN_DEMO_SCRIPT.md           demo script
  docs/INTERVIEW_QA.md                   20 interview questions with answers
  README.md  requirements.txt  .gitignore
```

## Data cleaning summary

| Check | Result | Decision |
|---|---|---|
| Rows from other worksheets | 806 found (they hold 15,314 of the file's 15,325 empty cells and all 504 exact duplicates) | Removed, they are not sales |
| Non-numeric values, bad dates, sales or quantity of 0 or below, discount outside 0 to 100%, ship before order date | none found | Checks kept to prove validity |
| Repeated order line | 1 (same order, product, quantity, price) | Flagged and kept; removing it changes revenue by 0.012% |
| Missing postal code | 11 | Kept, labelled "Unknown"; not used in any calculation |
| Types | dates were text, postal codes lost leading zeros | Converted |
| Outliers (IQR rule) | 11.7% of sales lines, 18.8% of profit lines | Flagged, not deleted: they are real orders |

## Key findings

All numbers are calculated in the notebook.

1. September, November and December are 42.9% of all sales; November 2018 is the best month ($118,448).
2. 2018 sales rose 20.4% but profit only 14.2%; margin fell from 13.4% to 12.7%.
3. Furniture sells $742K but earns a 2.5% margin, against about 17% for Technology and Office Supplies.
4. Tables (-$17,725), Bookcases (-$3,473) and Supplies (-$1,189) lose money overall.
5. **Discounts above 20% destroy profit.** 13.9% of lines lose $135,376 (margin -37.3%); all other lines earn $421,773 (margin 21.8%). Mann-Whitney U p < 0.001; a random high-discount line out-earns another line only 4.2% of the time.
6. 301 of 1,850 products (16.3%) lose a combined $77,068.
7. Central has the lowest margin (7.9% against 14.9% in the West); Texas, Ohio and Pennsylvania lose the most.
8. The top 20% of customers give 48.1% of revenue; only 12 of 793 bought once.
9. The largest customer by sales, Sean Miller, generated a $1,981 loss.
10. The top 1% of lines produce 19.6% of sales; mean line $230 against median $54.
11. Consumers give 50.6% of sales, Home Office has the best margin (14.0%); typical line size does not differ between segments (p = 0.71).
12. One copier (Canon imageCLASS 2200) earns 8.8% of all profit from 20 units.
13. 18.7% of order lines lose money, offsetting 35.3% of the profit earned elsewhere.

## Statistical methods

| Question | Test | Result |
|---|---|---|
| Is profit normal? | Shapiro-Wilk, Q-Q plot | No, so rank-based tests are used |
| Discount vs profit | Spearman correlation | -0.54 (Pearson -0.22) |
| High discount (above 20%) earns less? | Mann-Whitney U | Yes, p < 0.001 |
| Profit differs by region? | Kruskal-Wallis | Yes, p < 0.001, small effect (epsilon-squared 0.023) |
| Line size differs by segment? | Kruskal-Wallis | No, p = 0.71 |
| Orders even across segments? | Chi-square | No, p < 0.001 (Consumer 51.6%) |

Each test's hypotheses and assumptions are written beside it in the notebook.

## Limitations

- The data is a fictional sample from 2015 to 2018, so the results demonstrate method, not real market facts.
- There is no cost, returns or marketing data, so the analysis shows *where* profit is lost but not *why*.
- Correlation is not causation: discounts may be given more often on already weak products.
- No forecasting is attempted. The data is US-only.

## Credits

Data: Tableau Software, Sample - Superstore.
