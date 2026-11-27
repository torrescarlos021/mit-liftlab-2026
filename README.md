# From Nanostores to Classrooms

Analysis code and data for a study of healthy-food purchasing in Mexican nanostores
(independent corner shops), developed for the MIT LiftLab 2026 national competition
by a team from Tecnológico de Monterrey, Campus San Luis Potosí.

**Research question.** What prevents shoppers from buying healthy products in Mexican
nanostores, and what could a school-based program achieve?

## Contents

| Path | Description |
|---|---|
| `data/` | Cleaned MIT LiftLab datasets, the team's own survey, and simulation parameters |
| `src/act1_linear_regression.py` | Baseline: linear regression of shopper spending on demographics |
| `src/act2_ml_insights.py` | Product mix, intention–action gap, random-forest classifier, supply-side rates |
| `src/act3_own_survey.py` | Descriptive analysis of the San Luis Potosí survey |
| `src/act4_montecarlo_v2.py` | Monte Carlo scenario analysis of the school program (current version) |
| `src/act4_montecarlo_intervention.py` | First version of the simulation, kept for traceability (superseded) |
| `docs/methodology.md` | Methods for each analysis |
| `docs/findings.md` | Summary of results |
| `docs/curricular_proposal.md` | Description of the proposed school program |
| `docs/montecarlo_v2_paper_text.md` | Notes on the v1 → v2 simulation revision and replacement text for the manuscript |
| `docs/references.bib` | Bibliography |
| `web/index.html` | Static project dashboard (Spanish) |

## Data

| File | Source | Records |
|---|---|---|
| `nanostore_clean_v2.csv` | MIT LiftLab store audits | 221 |
| `shopper_clean_v2.csv` | MIT LiftLab shopper intercept survey | 1,135 |
| `shopkeeper_clean_v2.csv` | MIT LiftLab shopkeeper survey | 236 |
| `lastmile_clean_v2.csv` | MIT LiftLab last-mile delivery records | 1,448 |
| `own_survey_104.csv` | Team survey, San Luis Potosí, Dec 2025 – Jan 2026 (`;`-delimited) | 98 rows* |
| `literature_parameters.json` | Parameters for the v1 simulation | — |
| `montecarlo_v2_parameters.json` | Parameters for the v2 simulation | — |

\* The file name refers to 104 collected responses; the file contains 98 rows.

The MIT LiftLab data are used under the competition's terms. All datasets are anonymised.

## Main results

- 94.9% of shopkeepers stock at least one healthy category; 48.7% display it in high-visibility positions.
- Among shoppers, 85.3% agree that unhealthy food affects their health and 62.8% say they would choose healthier options, but 23.7% bought a healthy product (fruit/vegetables or bottled water) on the surveyed visit.
- 65.8% of shoppers perceive healthy products as more expensive; 66.0% of recorded last-mile deliveries did not offer healthy products to the store.
- Neither demographics (linear regression, CV R² = 0.03) nor a random forest (ROC-AUC = 0.54) predict healthy purchasing well.
- In the simulation, using effects from the Cochrane review of adolescent obesity prevention, the program reduces adolescent obesity by a median 0.74 pp (95% UI −1.54 to +0.07) by the end of a three-year program in the central scenario; close to 3 pp only under optimistic assumptions (effects accumulate and are fully sustained).

See `docs/findings.md` for details and limitations.

## Reproducing the results

Requires Python 3.10+.

```bash
pip install -r requirements.txt
python src/act1_linear_regression.py
python src/act2_ml_insights.py
python src/act3_own_survey.py
python src/act4_montecarlo_v2.py          # ~1 min; --runs and --seed are optional
```

Outputs (figures, tables and Markdown summaries) are written to `results/`, which is not tracked.
Random seeds are fixed, so results are reproducible.

## Team

Fernanda Ita (educational research, curriculum), Alexis Marcos (fieldwork, survey),
Carlos Torres (quantitative modelling, dashboard).

## License

MIT — see `LICENSE`.
