from model import UrbanModel

if __name__ == "__main__":
    num_agents = 100
    num_steps = 20
    model = UrbanModel(num_agents, seed=25)
    
    for i in range(num_steps):
        model.step()
    
    # Collect and print the results
    agent_data = model.datacollector.get_agent_vars_dataframe()
    print(agent_data)
