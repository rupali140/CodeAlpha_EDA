# 20 interview questions with answers

Answers use the numbers from this project, so you can defend each one.

## About the project

**1. What is EDA and why do it before modelling or reporting?**
EDA means looking at data carefully to understand its structure, quality and patterns before drawing conclusions. It catches data errors, shows which tests are valid, and prevents confident answers built on wrong data.

**2. Describe the dataset.**
Tableau's Sample Superstore, a fictional US retailer: 9,994 order lines, 5,009 orders, 793 customers, 1,850 products, 2015 to 2018, with sales, quantity, discount and profit per line.

**3. What was wrong with the file?**
It had 10,800 rows, of which 806 were not sales records (pasted in from other worksheets: no order date, non-numeric Row ID). They held 15,314 of the 15,325 empty cells and all 504 exact duplicates. Everything else was valid.

**4. Why did you load every column as text?**
So Pandas does not guess types and silently turn bad values into NaN. I inspect first, then convert deliberately.

## Cleaning

**5. How did you decide what to remove?**
Only rows that fail a clear definition of a sales record, with a written reason. Rows that were valid but unusual were kept. I also ran checks that found nothing (negative sales, bad dates) because a check that passes proves the data is valid.

**6. What did you do with the duplicate?**
One line repeated the same order, product, quantity and price. It could be a real second line, so I flagged and kept it. I showed that removing it changes revenue by 0.012%, so the choice does not affect any result.

**7. How did you handle outliers?**
I flagged them with the IQR rule (below Q1 minus 1.5 IQR or above Q3 plus 1.5 IQR) and kept them. 11.7% of sales lines and 18.8% of profit lines are flagged, and they hold most of the dollar value. They are real large orders and real losses, so deleting them would hide what the business needs to see.

## Statistics

**8. Mean versus median: which did you use for sales?**
The median. The mean line is $230 but the median is $54 because a few very large lines pull the mean up. The skew is about 13.

**9. Why did you use non-parametric tests?**
Profit is far from normal (Shapiro-Wilk W = 0.26, the Q-Q plot bends away from the line). Mann-Whitney and Kruskal-Wallis use ranks, so they do not need a bell curve and are robust to outliers.

**10. Explain Pearson versus Spearman. Why do they differ here?**
Pearson measures straight-line relationships and is pulled by extreme values; Spearman measures rank order. Discount versus profit is -0.22 (Pearson) and -0.54 (Spearman): the relationship is steady in direction but not a straight line, and extreme values blur Pearson.

**11. What does the Mann-Whitney result mean?**
Lines with a discount above 20% earn less profit than other lines: p < 0.001, medians -$18.25 against $11.54. The effect size says more than the p-value: a random high-discount line out-earns another line only 4.2% of the time.

**12. What is a p-value, and why report an effect size too?**
The p-value is the chance of seeing a difference this large if there were truly no difference. With 10,000 rows even tiny differences are significant. For regions, Kruskal-Wallis gives p < 0.001 but epsilon-squared is only 0.023, so region matters a little. Effect size shows how much it matters.

**13. You ran a test and found nothing. What did it mean?**
Segments do not differ in typical line size (Kruskal-Wallis p = 0.71). Failing to reject the null is a valid finding: segments differ in volume and margin, not in how large a typical purchase is. It does not prove they are identical.

**14. Does correlation prove that discounts cause losses?**
No. Discounts might be given more on products that were already weak. The analysis shows the pattern and the mechanism (lines above 20% discount have a -37.3% margin); a controlled test or cost data would be needed to prove cause.

## Business insight

**15. What was your most important insight?**
Discounts above 20%: 13.9% of lines lose $135,376, while all other lines earn $421,773. It is the biggest controllable source of lost profit, and the action is clear: cap discounts at 20% and require approval above it.

**16. Why use margin as a ratio of totals and not an average of line margins?**
An average of line margins gives a $2 line the same weight as a $2,000 line. Total profit divided by total sales weights each dollar equally and is the real business margin.

**17. A category has strong sales but weak profit. Which one, and what do you suggest?**
Furniture: $742K sales but a 2.5% margin, against about 17% for Technology and Office Supplies. Review pricing, supplier cost and discounting, especially for Tables (-$17,725).

**18. Why does ranking customers by revenue mislead?**
The top customer by sales, Sean Miller ($25,043), generated a $1,981 loss. Customers should be ranked by profit as well as sales.

## Technique and improvement

**19. How did you verify your numbers?**
I recomputed revenue, profit and order count with Python's `csv` module, independent of Pandas, and asserted they match. I also checked every chart against the table it comes from, and the notebook runs from top to bottom with no errors.

**20. What would you improve with more time?**
Add cost and returns data to explain why products lose money, forecast monthly sales with the seasonal pattern, build a Streamlit dashboard on the findings (I built one for Task 3), and add automated tests for the cleaning rules.
