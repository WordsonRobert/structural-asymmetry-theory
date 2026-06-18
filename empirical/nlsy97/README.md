# NLSY97 Calibration

## Data Access

NLSY97 data is available free at: https://www.nlsinfo.org/investigator/pages/search

1. Register for a free account
2. Select Study: NLSY97 (National Longitudinal Survey of Youth 1997)
3. Go to Variable Search → Income, Assets & Program Participation → Income → Summary measures
4. Select across ALL rounds (1997–2023):
   - `YINC-1700` (Total income from wages and salary) — all rounds
   - `YINC-1800` (Estimated income from wages) — all rounds
   - `CV_INCOME_FAMILY` (Gross family income) — available rounds
5. PUBID is included automatically
6. Download tab → download as CSV
7. You receive a zip with: `2.csv` and `2.cdb` (plus .sas, .sps, .do files)

## Running the Pipeline

```bash
# Main pipeline
python nlsy97_pipeline.py \
  --csv ~/nlsy97_data/2.csv \
  --cdb ~/nlsy97_data/2.cdb \
  --output_dir ~/nlsy97_output

# Robustness figure (40th/50th/60th percentile)
python nlsy97_robust_figure.py \
  --csv ~/nlsy97_data/2.csv \
  --cdb ~/nlsy97_data/2.cdb \
  --output_dir ~/nlsy97_output
```

## Column Mapping

NLSY97 column names (e.g. `R0490200`) map to codebook keys via:
```python
col_key = col[0] + col[1:6] + '.' + col[6:8]
# R0490200 → R04902.00
```

This is handled automatically by the pipeline.

## Design Choices

- **Start year 2002**: cohort born 1980–84 is aged 21–22 in 2002, working age
- **min_waves=6**: requires 6+ waves with observed income
- **theta**: median of all positive income observations from 2002 onward
- **theta_norm**: robust normalization using p5/p95 of income distribution

## Results

| θ | θ ($) | N | β̂ | Phase | Status | Better |
|---|-------|---|---|-------|--------|--------|
| 40th | $20,000 | 6,541 | n/a | — | Not identified | — |
| 50th | $26,000 | 6,541 | 0.578 | I | Identified | NegBin |
| 60th | $32,000 | 6,541 | 1.071 | I | Identified | NegBin |

β_c = 1.875. Both identified → Phase I. NegBin preferred (vs PSID's ZIP)
— consistent with heterogeneous early-career trajectories before stabilization.
This distributional difference is consistent with Theorem 1: stabilization is
guaranteed but the timescale varies by cohort age and career stage.
