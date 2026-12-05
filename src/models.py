from __future__ import annotations

import numpy as np
from sklearn.linear_model import LinearRegression, Ridge


class LastValueBaseline:
    def fit(self, years: np.ndarray, values: np.ndarray):
        self.last_value = float(np.asarray(values)[-1])
        return self

    def predict(self, years: np.ndarray):
        return float(self.last_value)


class LinearTrendModel:
    def fit(self, years: np.ndarray, values: np.ndarray):
        self.model = LinearRegression()
        self.model.fit(np.asarray(years, dtype=float).reshape(-1, 1), np.asarray(values))
        return self

    def predict(self, years: np.ndarray):
        predictions = self.model.predict(np.asarray(years, dtype=float).reshape(-1, 1))
        return np.clip(predictions, 0.0, 100.0)


class RidgeTrendModel:
    def __init__(self, alpha: float = 1.0):
        self.alpha = alpha

    def fit(self, years: np.ndarray, values: np.ndarray):
        self.model = Ridge(alpha=self.alpha)
        self.model.fit(np.asarray(years, dtype=float).reshape(-1, 1), np.asarray(values))
        return self

    def predict(self, years: np.ndarray):
        predictions = self.model.predict(np.asarray(years, dtype=float).reshape(-1, 1))
        return np.clip(predictions, 0.0, 100.0)


def time_ordered_split(years: np.ndarray, values: np.ndarray, test_size: float = 0.2):
    years = np.asarray(years)
    values = np.asarray(values)
    order = np.argsort(years)
    years = years[order]
    values = values[order]

    split = max(1, int(round(len(years) * (1.0 - test_size))))
    if split >= len(years):
        split = len(years) - 1
    if split < 1:
        raise ValueError("not enough observations for time-ordered split")

    return years[:split], years[split:], values[:split], values[split:]


def mean_absolute_error(actual: np.ndarray, predicted: np.ndarray) -> float:
    return float(np.mean(np.abs(np.asarray(actual) - np.asarray(predicted))))
