import numpy as np
from typing import Tuple


def generate_baseline_data(n_samples: int = 1000, n_features: int = 10, seed: int = 42) -> np.ndarray:
    np.random.seed(seed)
    data = np.random.normal(0, 1, (n_samples, n_features))
    return data


def generate_gradual_drift(base_data: np.ndarray, drift_strength: float = 0.5, seed: int = 42) -> Tuple[np.ndarray, np.ndarray]:
    np.random.seed(seed)
    n_samples, n_features = base_data.shape
    
    no_drift = base_data.copy()
    with_drift = base_data.copy() + np.random.normal(0, drift_strength, base_data.shape)
    
    return no_drift, with_drift


def generate_sudden_drift(base_data: np.ndarray, shift: float = 2.0, seed: int = 42) -> Tuple[np.ndarray, np.ndarray]:
    np.random.seed(seed)
    n_samples, n_features = base_data.shape
    
    no_drift = base_data.copy()
    with_drift = base_data.copy() + shift
    
    return no_drift, with_drift


def generate_covariate_shift(base_data: np.ndarray, mean_shift: float = 1.0, std_shift: float = 0.5, seed: int = 42) -> Tuple[np.ndarray, np.ndarray]:
    np.random.seed(seed)
    n_samples, n_features = base_data.shape
    
    no_drift = base_data.copy()
    with_drift = base_data * (1 + std_shift) + mean_shift
    
    return no_drift, with_drift


def generate_test_scenarios():
    baseline = generate_baseline_data(n_samples=1000, n_features=10)
    
    scenarios = {
        'no_drift': (baseline, baseline.copy()),
        'gradual_drift_weak': generate_gradual_drift(baseline, drift_strength=0.3),
        'gradual_drift_medium': generate_gradual_drift(baseline, drift_strength=0.5),
        'gradual_drift_strong': generate_gradual_drift(baseline, drift_strength=1.0),
        'sudden_drift_small': generate_sudden_drift(baseline, shift=0.5),
        'sudden_drift_medium': generate_sudden_drift(baseline, shift=1.0),
        'sudden_drift_large': generate_sudden_drift(baseline, shift=2.0),
        'covariate_shift': generate_covariate_shift(baseline, mean_shift=0.5, std_shift=0.3)
    }
    
    return baseline, scenarios
