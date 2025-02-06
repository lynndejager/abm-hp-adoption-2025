from model import HouseholdModel
import pandas as pd

# Set up and run the model
model = HouseholdModel(N=100, width=10, height=10)
for i in range(100):
    model.step()

# Export the collected data to a CSV file
agent_data = model.datacollector.get_agent_vars_dataframe()
model_data = model.datacollector.get_model_vars_dataframe()

agent_data.to_csv("agent_data.csv")
model_data.to_csv("model_data.csv")
