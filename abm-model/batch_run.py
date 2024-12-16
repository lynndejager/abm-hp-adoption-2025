from mesa import Model
from mesa.batchrunner import batch_run
from model import ABMModel

def run_batch_simulation(num_runs, num_steps):
    model = ABMModel()
    batch_runner = batch_run(
        model,
        variable_name="adoption_rate",
        iterations=num_runs,
        max_steps=num_steps,
        data_collection_period=1,
    )
    batch_runner.run_all()
    return batch_runner.get_results()

if __name__ == "__main__":
    num_runs = 1  # Number of simulations to run
    num_steps = 500  # Number of time steps for each simulation
    results = run_batch_simulation(num_runs, num_steps)
    print(results)