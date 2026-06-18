# manuscript/

Place paper.tex and paper.pdf here before making the repository public.

## Figures

Pre-generated figures are already in manuscript/figures/:
  figure1_phase_transition.png   ← Phase transition (3 panels)
  figure2_robustness.png         ← Robustness (4 panels)
  figure3_nlsy97_robustness.png  ← NLSY97 robustness (4 panels)

## Regenerating figures at publication DPI

Figure 1 (300 dpi):
  cd ../simulations
  python generate_figures.py --output ../manuscript/figures/figure1.png --dpi 300

Figure 2 (300 dpi):
  python robustness_figures.py --output ../manuscript/figures/figure2.png --dpi 300

Figure 3 (300 dpi):
  cd ../empirical/nlsy97
  python nlsy97_robust_figure.py \
    --csv ~/nlsy97_data/2.csv \
    --cdb ~/nlsy97_data/2.cdb \
    --output_dir ../../manuscript/figures
