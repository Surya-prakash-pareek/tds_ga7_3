# 22f2001613@ds.study.iitm.ac.in
# Marimo interactive notebook demonstrating relationships between variables.
# This file is a self-contained Marimo app. Run with: `pip install marimo` then `marimo run analysis.py`
# Data flow guide:
# - Cell 2 defines interactive widgets: `rho_slider` and `n_slider`.
# - Cell 3 consumes widget values to generate synthetic data `df` and compute `r`.
# - Cell 4 consumes `df` to render a scatter plot.
# - Cell 5 consumes widget values and `r` to render dynamic markdown.
# Thus, cells 3–5 *depend* on values from earlier cells, illustrating reactive dependencies.

import marimo as mo

app = mo.App(width="medium")


@app.cell
def _():
    import numpy as np
    import pandas as pd
    import matplotlib.pyplot as plt
    return np, pd, plt


@app.cell
def _():
    # --- Widgets (sources of reactivity) ---
    # Slider 1: desired population correlation coefficient (rho)
    rho_slider = mo.ui.slider(
        start=-0.9, stop=0.9, step=0.1, value=0.5, label="Correlation (ρ)"
    )
    # Slider 2: number of points to sample
    n_slider = mo.ui.slider(
        start=100, stop=5000, step=100, value=1000, label="Number of points (n)"
    )

    # Display widgets together for convenience
    controls = mo.hstack([rho_slider, n_slider], gap="2rem")
    controls
    return n_slider, rho_slider


@app.cell
def _(np, pd, n_slider, rho_slider):
    # --- Data generation (depends on sliders) ---
    # Using a bivariate normal with mean 0 and unit variances, covariance = rho
    rng = np.random.default_rng(7)  # fixed seed for reproducibility
    rho = float(rho_slider.value)
    n = int(n_slider.value)

    cov = np.array([[1.0, rho], [rho, 1.0]])
    mean = np.array([0.0, 0.0])

    xy = rng.multivariate_normal(mean=mean, cov=cov, size=n)
    df = pd.DataFrame(xy, columns=["x", "y"])

    # Sample Pearson correlation (observable relationship)
    r = float(df["x"].corr(df["y"]))
    # Output both df and r so downstream cells can consume them.
    return df, r


@app.cell
def _(df, plt):
    # --- Visualization (depends on df from previous cell) ---
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.scatter(df["x"], df["y"], alpha=0.6, s=12)
    ax.set_title("Scatter: x vs y")
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.grid(True, linestyle="--", linewidth=0.5, alpha=0.4)

    # Returning `fig` renders the figure in Marimo.
    fig
    return


@app.cell
def _(n_slider, rho_slider, r):
    # --- Dynamic markdown (depends on widgets and computed r) ---
    rho = float(rho_slider.value)
    n = int(n_slider.value)
    mo.md(
        f"""
### Relationship Summary

- **Target correlation (ρ):** `{rho:.1f}`  
- **Sample size (n):** `{n}`  
- **Observed sample correlation (r):** `{r:.3f}`

As you adjust the sliders above, the dataset regenerates with the chosen population correlation and sample size. The observed correlation will fluctuate due to sampling variability but will, on average, track the target ρ.
"""
    )
    return


if __name__ == "__main__":
    app.run()
