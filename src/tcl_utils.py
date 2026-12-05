"""Reusable metrics and simple forecasting utilities for the TCL validations project.

These functions reproduce the definitions used in the project notebook.
Original data loading, exploratory analysis and model fitting remain in the notebook.
"""

import numpy as np
import pandas as pd


def regression_scores(actual, predicted):
    """Return MAE, RMSE, WAPE (%) and signed bias (%) for validation counts."""
    y = np.asarray(actual, dtype=float)
    pred = np.asarray(predicted, dtype=float)
    if y.shape != pred.shape:
        raise ValueError("actual and predicted must have the same shape")
    if not np.isfinite(y).all() or not np.isfinite(pred).all():
        raise ValueError("actual and predicted must be finite")
    if np.sum(y) <= 0:
        raise ValueError("WAPE/bias require a positive observed total")
    error = pred - y
    return {
        "MAE": float(np.abs(error).mean()),
        "RMSE": float(np.sqrt(np.mean(error**2))),
        "WAPE (%)": float(100 * np.abs(error).sum() / y.sum()),
        "Biais (%)": float(100 * error.sum() / y.sum()),
    }


def historical_baselines(frame):
    """Make the four notebook baselines from an already prepared feature table."""
    return {
        "Semaine précédente (J+1)": frame["semaine_prec"],
        "Veille (J+1)": frame["veille"],
        "Habituel (J+1)": frame["habituel"],
        "Habituel recalé (H+1)": frame["habituel"] * frame["ratio_heure_prec"],
    }


def day_bootstrap_wape_difference(frame, model_prediction, reference_prediction,
                                  repetitions=2000, random_state=0):
    """Resample full days and return differences in WAPE percentage points.

    Negative values indicate that the model performs better than the reference.
    Index alignment must be consistent across all three inputs.
    """
    y = frame["y"].to_numpy(dtype=float)
    p_model = np.asarray(model_prediction, dtype=float)
    p_ref = np.asarray(reference_prediction, dtype=float)
    if len(y) != len(p_model) or len(y) != len(p_ref):
        raise ValueError("Prediction lengths do not match frame")
    errors = pd.DataFrame({
        "model": np.abs(p_model - y),
        "reference": np.abs(p_ref - y),
        "volume": y,
        "day": frame["jour"].to_numpy(),
    })
    daily = errors.groupby("day")[["model", "reference", "volume"]].sum().to_numpy()
    if not len(daily):
        raise ValueError("No days to resample")
    rng = np.random.default_rng(random_state)
    samples = daily[rng.integers(len(daily), size=(repetitions, len(daily)))].sum(axis=1)
    return 100 * (samples[:, 0] - samples[:, 1]) / samples[:, 2]
