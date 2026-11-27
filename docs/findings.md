# Findings

## Summary

Shoppers are informed and say they want healthier food, yet most buy unhealthy products.
The barriers they report are structural (price perception, time), and the supply chain
rarely offers healthy products to stores. Healthy products are usually stocked but often
not prominently displayed.

## Results by analysis

**1. Linear regression.** Demographics and budget do not predict spending
(mean CV R² = 0.032).

**2. Shoppers, shopkeepers and supply** (MIT LiftLab).

| Measure | Value |
|---|---|
| Shoppers buying ≥1 unhealthy product | 60.8% |
| Shoppers buying only unhealthy products | 50.3% |
| Shoppers buying ≥1 healthy product | 23.7% |
| Agree unhealthy food affects their health | 85.3% |
| Would choose healthier options (likely / very likely) | 62.8% |
| Want more healthy options in stores | 64.6% |
| Perceive healthy products as more expensive | 65.8% |
| Random forest ROC-AUC for healthy purchase | 0.54 |
| Last-mile deliveries that did not offer healthy products | 66.0% |
| Shopkeepers stocking ≥1 healthy category | 94.9% |

Most-purchased categories (shoppers, multiple answers): sugary drinks 431, salty snacks 304,
bread/tortillas 289, dairy 240, fruit and vegetables 170, bakery 117, bottled water 111,
cigarettes 89.

**3. Own survey** (San Luis Potosí, 98 rows).
- Most common reason for not cooking often: lack of time due to work.
- Most-requested solutions: better access to affordable healthy food, shorter working
  hours, nutrition education.
- 80 of 94 respondents would change their eating habits with more time or resources.

**4. Simulation** (`act4_montecarlo_v2.py`, 5,000 runs).

| Scenario | Difference in obesity vs. no intervention, year 3 | Year 5 |
|---|---|---|
| Long-term null | 0.00 pp (−0.23 to +0.23) | 0.00 pp |
| Conservative | −0.64 pp (−1.07 to −0.21) | 0.00 pp |
| Central | −0.85 pp (−1.42 to −0.28) | −0.22 pp (−0.37 to −0.07) |
| Optimistic | −3.06 pp (−4.92 to −1.04) | −3.10 pp (−5.01 to −1.05) |

Medians with 95% uncertainty intervals; baseline obesity 17.2%. The result depends most on
whether the effect persists after the program ends.

## Limitations

- Shopper data describe adults; the program targets adolescents.
- The team survey is regional, non-probability and skewed toward young adults and students.
- Intent is measured as a general disposition, purchase as a single visit.
- The simulation relies on literature effect sizes whose sources still need verification
  (see `montecarlo_v2_paper_text.md`), and on assumptions about adherence and persistence.
- Free-text fields in the MIT data are noisy; structured variables were used instead.
