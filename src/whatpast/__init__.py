"""what-past: calibration-conditional coverage certificates for drifting time series.

A conformal threshold is a quantile of past scores. Its coverage of the next period, given the past, is

    level - (weighted mean displacement of the past) + (the next period's own displacement) - noise.

A certificate bounds the first at a margin no rule can avoid, by pooling only the past whose cost is below a water level
and raising the level by that much. This package implements the certificates, the plug-ins that state their inputs, the
lower bounds, and the paper's baselines.
"""
from . import baselines, bounds, core, forecast, plugins, simulate
from .certificates import (Certificate, FixedWeights, StateCertificate, StatedDrift, WaterFilling, imbalance,
                           plan_water_level)
from .learned import SDWF, SDWFPlus, local_guard
from .online import quarters, run_online, summary

__version__ = "0.1.0"

__all__ = ["Certificate", "WaterFilling", "FixedWeights", "StatedDrift", "StateCertificate", "plan_water_level", "imbalance",
           "SDWF", "SDWFPlus", "local_guard", "run_online", "quarters", "summary",
           "core", "bounds", "baselines", "plugins", "forecast", "simulate"]
