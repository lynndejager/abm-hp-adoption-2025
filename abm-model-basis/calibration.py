from mesa.batchrunner import batch_run
from model import UrbanModel
import pandas as pd
import matplotlib.pyplot as plt

"""Run batch simulations for parameters for which we have no empirical data to calibrate the model."""


def run_calibration():
    params = {
        "home_unsuitable": [ 0.21, 0.31, 0.41, 0.51, 0.61 ]

    }

