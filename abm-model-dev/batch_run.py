from mesa.batchrunner import batch_run
from model import UrbanModel
import pandas as pd

def run_batch_simulation(num_runs, num_steps):
    params = {"num_agents": 100, "seed" : range(10), "total_received_recommendations_threshold": [1, 2, 3]} # Example fixed parameter with seed

    batch_runner = batch_run(
        UrbanModel,
        parameters=params,
        iterations=num_runs,
        max_steps=num_steps,
        number_processes=1,
        data_collection_period=1,
        display_progress=True,
    )
    return batch_runner

if __name__ == "__main__":
    num_runs = 1  # Number of simulations to run
    num_steps = 25 # Number of time steps for each simulation
    results = pd.DataFrame(run_batch_simulation(num_runs, num_steps))
    # Save results to a CSV file
    results.to_csv("batch_run_results3.csv", index=False)
