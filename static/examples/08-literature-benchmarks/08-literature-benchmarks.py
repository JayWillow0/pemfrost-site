"""Literature Benchmarks: Huo (2019) & Tajiri (2007) Validation — pemfrost Example Library (L4).

Compare direct-prediction and transparently calibrated macro presets against digitized Huo (2019) and Tajiri (2007) sub-zero cold-start curves with automated RMSE tables.
"""

# %% Cell 2
from pemfrost.viz import (
    default_huo_tajiri_cases,
    plot_macro_huo_tajiri_comparison,
    run_macro_huo_tajiri_cases,
)

# Reproduces Figure 06 and quantitative metrics CSV:
#   .venv/bin/python examples/plot_macro_tajiri_comparison.py --out runs/viz
cases = default_huo_tajiri_cases()
print(f"Configured {len(cases)} benchmark cases across -10 °C and -20 °C conditions.")
