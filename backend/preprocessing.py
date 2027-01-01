import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin


class IQROutlierTransformer(BaseEstimator, TransformerMixin):
    def __init__(self, multiplier=1.5):
        self.multiplier = multiplier

    def fit(self, X, y=None):
        values = np.asarray(X, dtype=float)
        q1 = np.nanquantile(values, 0.25, axis=0)
        q3 = np.nanquantile(values, 0.75, axis=0)
        iqr = q3 - q1
        self.lower_bound_ = q1 - self.multiplier * iqr
        self.upper_bound_ = q3 + self.multiplier * iqr
        self.n_features_in_ = values.shape[1]
        return self

    def transform(self, X):
        values = np.asarray(X, dtype=float)
        if values.shape[1] != self.n_features_in_:
            raise ValueError(
                f"Expected {self.n_features_in_} features, got {values.shape[1]}"
            )
        return np.clip(values, self.lower_bound_, self.upper_bound_)
