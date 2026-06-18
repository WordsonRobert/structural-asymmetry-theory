# PSID Calibration

## Data Access

PSID data is available free of charge at: https://simba.isr.umich.edu

1. Register for a free account
2. Go to Data → Packaged Data → Main and Supplemental Studies
3. Download the following Family Files (1997–2021, biennial):
   - fam1997er.zip through fam2021er.zip (13 files)
4. Download: Cross-year Individual: 1968-2023
5. Unzip each into a folder named by year, e.g.:

```
psid_data/
├── crossyear/     ← IND2023ER.txt + IND2023ER.do
├── fam1997/       ← FAM1997ER.txt + FAM1997ER.do
├── fam1999/
...
└── fam2021/
```

**Important:** Rename all `*_formats.do` files to `*_formats.do.bak` in each
folder before running the pipeline — they will override the main .do file
and cause column parsing to fail.

## Running the Pipeline

```bash
# Main pipeline
python psid_pipeline.py \
  --psid_dir ~/psid_data \
  --output_dir ~/psid_output

# Robustness (40th/50th/60th percentile)
python psid_robust.py \
  --psid_dir ~/psid_data \
  --output_dir ~/psid_output

# Identification diagnostic
python psid_calibration_curves.py \
  --psid_dir ~/psid_data \
  --output_dir ~/psid_output
```

## Confirmed Variable Codes

| Wave | Interview ID | Income (OFUM Labor) |
|------|-------------|---------------------|
| 1997 | ER10002 | ER12069 |
| 1999 | ER13002 | ER16463 |
| 2001 | ER17002 | ER20456 |
| 2003 | ER21002 | ER24099 |
| 2005 | ER25002 | ER27931 |
| 2007 | ER36002 | ER40876 |
| 2009 | ER42002 | ER46935 |
| 2011 | ER47302 | ER52343 |
| 2013 | ER53002 | ER58152 |
| 2015 | ER60002 | ER65349 |
| 2017 | ER66002 | ER71426 |
| 2019 | ER72002 | ER77448 |
| 2021 | ER78002 | ER81471 |

Cross-year wave interview vars: ER33401 (1997) through ER34901 (2021).

## Results

| θ | θ ($) | N | β̂ | Phase | Status | Better |
|---|-------|---|---|-------|--------|--------|
| 40th | $31,044 | 36,584 | n/a | — | Not identified | — |
| 50th | $40,050 | 36,584 | 0.704 | I | IQ=0.871 | ZIP |
| 60th | $51,632 | 36,584 | 1.321 | I | IQ=0.576 | ZIP |

β_c = 1.875. Both identified estimates → Phase I (stable stratification).
