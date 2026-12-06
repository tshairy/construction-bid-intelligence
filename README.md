# Construction Bid Intelligence

**Which bids are worth the next estimating hour, and where does margin leak?**

Estimators can spend weeks pricing a project that was never going to land, while the bids that matter sit untouched. This project is a bid intelligence command center for a general contractor: connected Tableau dashboards backed by a Python win-probability model, built around five questions an owner asks every week.

[![Bid Intelligence Command Center](https://public.tableau.com/views/BidIntelligenceV6_1/BICommandCenter.png?:display_static_image=y&:showVizHome=no)](https://public.tableau.com/app/profile/tasnimshairy/viz/BidIntelligenceV6_1/BICommandCenter)

**[Open the live dashboard on Tableau Public](https://public.tableau.com/app/profile/tasnimshairy/viz/BidIntelligenceV6_1/BICommandCenter)** · [Case study](https://byshai.squarespace.com/projects)

> All data is **synthetic**, generated to behave like a real contractor's bid history.

## Five questions, one dashboard

| # | Question | View |
|---|---|---|
| 1 | Is the business healthy? | KPI cards for win rate, awarded value and open pipeline, with trends |
| 2 | Which markets pay off? | Market matrix of win rate vs. value; click a market to filter everything |
| 3 | Which open bids will win? | Open bids ranked by modelled win probability and expected value |
| 4 | Where does margin go? | Margin from first estimate to final, plus what-if sliders for markup and win rate |
| 5 | What's stuck? | Pipeline aging that flags bids sitting in one stage for 90+ days |

## Findings from the dashboard

- **Margin leaks one revision at a time.** Average margin slid from about **12.6% on the first estimate to 2.2% on the last** as revisions piled up.
- **About 28% of open pipeline value hadn't moved stage in months**, quietly using up estimating time.
- Some markets reward the effort and others just absorb it, which is the case for a go/no-go screen before estimating starts.

## Reproducible pipeline

The dashboard was built interactively. This repository adds a reproducible version of the data and model work, so the logic is reviewable and can be re-run:

```
src/generate_bids.py   synthetic bid history with market, project-type, revision and staleness effects
src/score_bids.py      logistic-regression win-probability model on closed bids; scores and ranks open bids
sql/bid_kpis.sql       the KPI queries behind each dashboard question (DuckDB)
```

```bash
pip install -r requirements.txt
python src/generate_bids.py      # data/bids.csv
python src/score_bids.py         # data/open_bids_scored.csv, the Tableau extract for question 3
duckdb -c ".read sql/bid_kpis.sql"
```

A freshly generated dataset reproduces the same patterns (margin falling with each revision, a stalled slice of the open pipeline, uneven market win rates). Exact figures differ from the published dashboard because the data is regenerated.

## Model notes

- **Features:** market, project type, client type (public, repeat private, new private), number of competitors, final margin, days to bid due, number of revisions
- **Model:** logistic regression, chosen because an estimator can read its coefficients ("each extra competitor lowers the odds")
- **Output:** win probability and expected value (probability × bid value) per open bid, so the team works the pipeline by value at stake rather than by who is loudest

## Built with

Tableau Public · Python (pandas, scikit-learn) · SQL (DuckDB). I started the project with step-by-step guidance from ChatGPT, then compared how far ChatGPT's agent and Claude's agent could take it. The questions, and what made sense for construction, were my calls.

---

[Tasnim Shairy](https://github.com/tshairy)
