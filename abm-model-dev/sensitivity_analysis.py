from model import UrbanModel
import numpy as np
import pandas as pd

# Function to run the model with specific parameters
def run_model(noise_annoyance_prob, technical_failures_prob, performance_below_expectance_prob, recommendation_probability, weibull_scale, renovation_cooldown_steps, weights, seed_value):
    np.random.seed(seed_value)
    
    num_agents = 100
    num_steps = 25
    seed=56
    # Create the model with the given probabilities
    model = UrbanModel(num_agents, noise_annoyance_prob, technical_failures_prob, performance_below_expectance_prob, recommendation_probability, weibull_scale, renovation_cooldown_steps, weights)

    for _ in range(num_steps):
        model.step()

    return model.datacollector.get_model_vars_dataframe()["Total HP Owners"].values[-1]  # Return only the last step's total HP owners

seed_value = 9

# # Baseline probabilities and parameters
baseline_probs = {
    "noise_annoyance": 0.05,
    "technical_failures": 0.24,
    "performance_below_expectance": 0.30,
    "recommendation_probability": 0.9,
    "weibull_scale": 28.5,
    "renovation_cooldown_steps": 15
}

baseline_weights = {
    "home_suitability": 0.567,
    "ease_of_adoption": 0.567,
    "lack_of_affordability": -0.341,
    "perception_of_technical_maturity": 0.339,
    "need_of_new_system": 0.339
}

# Function to modify probabilities by a given factor (while ensuring values stay within [0,1])
def modify_probability(value, factor):
    return min(1.0, max(0.0, value * factor))

# Function to modify weights
def modify_weight(value, factor):
    return value * factor

# Sensitivity variations (-25%, baseline, +25%)
variation_factors = [0.75, 1.0, 1.25]

# Batch size
batch_size = 50  # Adjust this as needed for your environment

# Run sensitivity tests for each parameter independently
results = []

# Create a list of all combinations of tests to perform
all_tests = []

# Test each parameter while keeping others at baseline
for param_name, base_value in baseline_probs.items():
    for factor in variation_factors:
        varied_value = modify_probability(base_value, factor) if "probability" in param_name else modify_weight(base_value, factor)
        all_tests.append((
            param_name, varied_value, baseline_probs["noise_annoyance"] if param_name != "noise_annoyance" else varied_value,
            baseline_probs["technical_failures"] if param_name != "technical_failures" else varied_value,
            baseline_probs["performance_below_expectance"] if param_name != "performance_below_expectance" else varied_value,
            baseline_probs["recommendation_probability"] if param_name != "recommendation_probability" else varied_value,
            baseline_probs["weibull_scale"] if param_name != "weibull_scale" else varied_value,
            baseline_probs["renovation_cooldown_steps"] if param_name != "renovation_cooldown_steps" else varied_value,
            baseline_weights
        ))

# Test each weight while keeping others at baseline
for weight_name, base_value in baseline_weights.items():
    for factor in variation_factors:
        varied_weights = baseline_weights.copy()
        varied_weights[weight_name] = modify_weight(base_value, factor)
        all_tests.append((
            weight_name, varied_weights[weight_name],
            baseline_probs["noise_annoyance"],
            baseline_probs["technical_failures"],
            baseline_probs["performance_below_expectance"],
            baseline_probs["recommendation_probability"],
            baseline_probs["weibull_scale"],
            baseline_probs["renovation_cooldown_steps"],
            varied_weights
        ))

# Now we can run the tests in batches
for i in range(0, len(all_tests), batch_size):
    batch = all_tests[i:i + batch_size]
    
    # Process the batch
    for test in batch:
        param_name, value, noise_annoyance_prob, technical_failures_prob, performance_below_expectance_prob, recommendation_probability, weibull_scale, renovation_cooldown_steps, weights = test
        result = run_model(noise_annoyance_prob, technical_failures_prob, performance_below_expectance_prob, recommendation_probability, weibull_scale, renovation_cooldown_steps, weights, seed_value)
        results.append((param_name, value, result))

    # Optionally save results for the batch and clear the list to free memory
    batch_results_df = pd.DataFrame(results, columns=["Parameter", "Value", "Total HP Owners"])
    batch_results_df.to_csv(f"sensitivity_analysis_batch_{i // batch_size + 1}.csv", index=False)
    results.clear()  # Clear the results to free up memory after each batch

# After all batches, you can merge the CSV files if needed or work with individual batch files
print("Sensitivity Analysis Batches Completed.")