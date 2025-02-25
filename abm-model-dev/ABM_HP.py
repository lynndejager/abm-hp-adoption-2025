from mesa import Model, Agent
from mesa.datacollection import DataCollector
from mesa.batchrunner import batch_run
from mesa.space import MultiGrid
# from agent import HouseholdAgent, HpOwnerAgent, NonHpOwnerAgent
import networkx as nx
import random
import math
import matplotlib.pyplot as plt
import pandas as pd

class UrbanModel(Model):
    def __init__(self, num_agents, net=None):
        super().__init__()
        self.num_agents = num_agents
        self.urban_areas = self.create_urban_areas()
        self.grid_width, self.grid_height, self.area_cells = self.calculate_grid_size()
        self.grid = MultiGrid(self.grid_width, self.grid_height, torus=False)
        # Initialize cell_area_map
        self.cell_areas, self.cell_area_map = self.assign_urban_areas()
        
        # Create and place agents
        for i in range(self.num_agents):
            age = random.randint(0, 100)  # Example age assignment
         # Randomly select an area type based on urban percentages 
         # (treating the percentages as the relative likelihood of each area type being selected)
            area_type = random.choices(
                population=list(self.urban_areas.keys()),
                weights=list(self.urban_areas.values()),
                k=1)[0]
            if self.determine_hp_owner(area_type):
                a = HpOwnerAgent(self, area_type, age)
            else:
                a = NonHpOwnerAgent(self, area_type, age)
            self.agents.add(a)
            self.place_agent(a, area_type)

        # Create proximity-based small-world network
        self.net = nx.Graph()
        self.create_proximity_network()

        # Set up data collection
        self.datacollector = DataCollector(
            model_reporters={"W":"grid_width", "H": "grid_height"},
            agent_reporters={"HP owner": lambda a: isinstance(a, HpOwnerAgent),"Position": lambda a: a.pos, "Area Type": "area_type", "Age": "age"}
        )
        self.running = True  # Indicates if the model is running
        self.datacollector.collect(self)

    def determine_hp_owner(self, area_type):
        hp_probabilities = {
            1: 0.078,
            2: 0.062,
            3: 0.061,
            4: 0.08,
            5: 0.107
        }
        return random.random() < hp_probabilities[area_type]

    def create_urban_areas(self):
        # Define urban area popolation percentages based on CBS data
        urban_percentages = {
            1: 0.25,  # zeer stedelijk
            2: 0.25,  # sterk stedelijk
            3: 0.17,  # matig stedelijk
            4: 0.17,  # weinig stedelijk
            5: 0.16   # niet stedelijk
        }
        return urban_percentages

    def calculate_grid_size(self):
        # Define densities (agents per square m) for each urban area type
        densities = {
            1: 2500*1e-6,  # zeer sterk stedelijk
            2: 2000*1e-6,  # sterk stedelijk
            3: 1250*1e-6,  # matig stedelijk
            4: 750*1e-6,   # weinig stedelijk
            5: 250*1e-6    # niet stedelijk
        }
        total_area = 0
        area_cells = {}
        for area, percentage in self.urban_areas.items():
            num_agents_in_area = self.num_agents * percentage
            area_size = num_agents_in_area / densities[area]
            total_area += area_size
            area_cells[area] = math.ceil(area_size)
           
        grid_size = math.ceil(math.sqrt(total_area)) + 100  # Add some extra space
        return grid_size, grid_size, area_cells
    def assign_urban_areas(self):
        center_x, center_y = self.grid.width // 2, self.grid.height // 2
        self.cell_areas = {}
        self.cell_area_map = {}  # Dictionary to store cell to area type mapping

        def get_distance(cell):
            x, y = cell
            return ((x - center_x) ** 2 + (y - center_y) ** 2) ** 0.5

        all_cells = [(x, y) for x in range(self.grid.width) for y in range(self.grid.height)]
        all_cells.sort(key=get_distance)

        for area in range(1, 6):
            count = self.area_cells[area]
            for _ in range(count):
                if all_cells:
                    cell = all_cells.pop(0)
                    if cell in self.cell_areas:
                        self.cell_areas[cell].append(area)
                    else:
                        self.cell_areas[cell] = [area]
                    self.cell_area_map[cell] = area  # Record the cell to area type mapping
        return self.cell_areas, self.cell_area_map

    def place_agent(self, agent, area_type):
        possible_cells = [cell for cell, areas in self.cell_areas.items() if area_type in areas]
        if possible_cells:
            cell = random.choice(possible_cells)
            self.grid.place_agent(agent, cell)

    def create_proximity_network(self, rewiring_prob=0.1):
        for agent in self.agents:
            self.net.add_node(agent)
        for agent in self.agents:
            distances = []
            for other_agent in self.agents:
                if agent.pos is not None and other_agent.pos is not None:
                    dist = math.sqrt((agent.pos[0] - other_agent.pos[0]) ** 2 + (agent.pos[1] - other_agent.pos[1]) ** 2)
                    distances.append((dist, other_agent))
            distances.sort(key=lambda x: x[0])
            for _, neighbor in distances[:10]:  # Connect to up to 10 nearest neighbors
                if random.random() < rewiring_prob:
                    # Rewire to a random agent
                    random_agent = random.choice(self.agents)
                    while random_agent == agent or self.net.has_edge(agent, random_agent):
                        random_agent = random.choice(self.agents)
                    self.net.add_edge(agent, random_agent)
                else:
                    self.net.add_edge(agent, neighbor)
        # return self.network
    def step(self):
        self.agents.shuffle_do("step")
        self.datacollector.collect(self)

    def visualize_network(self):
        pos = {agent: (agent.pos[1], agent.pos[0]) for agent in self.agents}
        plt.figure(figsize=(10, 10))
        nx.draw(self.net, pos, with_labels=True, node_size=50, node_color="blue", edge_color="gray")
        plt.show()

class HouseholdAgent(Agent):
    def __init__(self, model, area_type, age):
        super().__init__(model)
        self.area_type = area_type
        self.age = age

    # def determine_hp_owner(self):
    #     hp_probabilities = {
    #         1: 0.078,
    #         2: 0.062,
    #         3: 0.061,
    #         4: 0.08,
    #         5: 0.107
    #     }
    #     return random.random() < hp_probabilities[self.area_type]
    
    def step(self):
        print(f"HouseholdAgent step: {self.unique_id}")

class HpOwnerAgent(HouseholdAgent):
    def __init__(self, model, area_type, age):
        super().__init__(model, area_type, age)
        self.noise_annoyance_weight = 3.0  # installatiemonitor data
        self.technical_failures_weight = 2.0  # installatiemonitor data
        self.performance_below_expectance_weight = 2.0  # installatiemonitor data
        self.attributes = self.initialize_attributes()

    def initialize_attributes(self):
        noise_annoyance = random.random() < 0.05  # 5% chance of being True
        technical_failures = random.random() < 0.24  # 24% chance of being True
        performance_below_expectance = random.random() < 0.3  # 30% chance of being True

        noise_annoyance_value = self.noise_annoyance_weight if noise_annoyance else 0
        technical_failures_value = self.technical_failures_weight if technical_failures else 0
        performance_below_expectance_value = self.performance_below_expectance_weight if performance_below_expectance else 0

        return {
            "noise_annoyance": noise_annoyance_value,
            "technical_failures": technical_failures_value,
            "performance_below_expectance": performance_below_expectance_value,
            "make_recommendation": self.make_recommendation(noise_annoyance_value, technical_failures_value, performance_below_expectance_value)
        }
    
    def make_recommendation(self, noise_annoyance_value, technical_failures_value, performance_below_expectance_value):
        # Calculate the total impact from these factors
        total_impact = noise_annoyance_value + technical_failures_value + performance_below_expectance_value

        threshold = 3.5

        # Make recommendation based on the total impact being below the threshold
        if total_impact <= threshold:
            for neighbor in self.model.net.edges(self):
                if isinstance(neighbor, NonHpOwnerAgent):
                    neighbor.receive_recommendation()
            return True
        else:
            return False
        
    def receive_recommendation(self):
        self.recommendations += 1
        print(f"NonHpOwnerAgent {self.unique_id} received a recommendation. Total recommendations: {self.recommendations}")
    
    def step(self):
        recommendation = self.make_recommendation(
            self.attributes["noise_annoyance"],
            self.attributes["technical_failures"],
            self.attributes["performance_below_expectance"]
        )
        print(f"HpOwnerAgent step: {self.unique_id}, recommendation: {recommendation}")

class NonHpOwnerAgent(HouseholdAgent):
    def __init__(self, model, area_type, age):
        super().__init__(model, area_type, age)
        self.active = False
        self.attributes = self.initialize_attributes()
        self.weights = self.initialize_weights()
        self.recommendations = 0
        self.adopted_hp = False

    def initialize_attributes(self):
        return {
            "attitude": random.random(),
            "environmental_concern": random.random(),
            "technical_knowledge": random.random(),
            "personal_norm": random.random(),
            "perceived_ease_of_use": random.random(),
            "home_suitability": self.match_home_suitability(),
            "ease_of_adoption": self.match_ease_of_adoption(),
            "lack_of_affordability": self.match_lack_of_affordability(),
            "perception_of_technical_maturity": self.match_technical_maturity(),
            "need_of_new_system": self.match_need_of_new_system(),
            "renovation_intention": self.match_renovation_intention(),
            "annoyance_noise_from_neighbor": self.match_annoyance_noise_from_neighbor(),
            "boiler_age": self.match_boiler_age(),
            "get_recommendation": None  # Placeholder for future function
        }
    
    def initialize_weights(self):
        return {
            "attitude": 0.527,
            "environmental_concern": 0.454,
            "technical_knowledge": 0.404,
            "personal_norm": 0.528,
            "perceived_ease_of_use": 0.261,
            "home_suitability": 0.567,
            "ease_of_adoption": 0.567,
            "lack_of_affordability": -0.341,
            "perception_of_technical_maturity": 0.339,
            "need_of_new_system": 0.339
        }

    def match_home_suitability(self):
        home_suitability_probs = {
            1: 0.314,
            2: 0.235,
            3: 0.247,
            4: 0.253,
            5: 0.308
        }
        return random.random() < home_suitability_probs[self.area_type]
    
    def match_ease_of_adoption(self): # lange wachttijd
        ease_of_adoption_probs = {
            1: 0.022,
            2: 0.019,
            3: 0.007,
            4: 0.016,
            5: 0.029
        }
        return random.random() < ease_of_adoption_probs[self.area_type]

    def match_lack_of_affordability(self):
        lack_of_affordability_probs = {
            1: 0.19,
            2: 0.23,
            3: 0.196,
            4: 0.233,
            5: 0.185
        }
        return random.random() < lack_of_affordability_probs[self.area_type]

    def match_technical_maturity(self):
        technical_maturity_probs = {
            1: 0.25,
            2: 0.3,
            3: 0.27,
            4: 0.22,
            5: 0.2
        }
        return random.random() < technical_maturity_probs[self.area_type]

    def match_need_of_new_system(self):
        need_of_new_system_probs = {
            1: 0.15,
            2: 0.2,
            3: 0.18,
            4: 0.17,
            5: 0.12
        }
        return random.random() < need_of_new_system_probs[self.area_type]   
    
    def match_renovation_intention(self):
        return random.choice([0, 1])  # Randomly 0 or 1

    def match_annoyance_noise_from_neighbor(self):
        return random.random() < 0.02  # 2% chance of being True
    
    def match_boiler_age(self):
        return random.randint(0, 25)  # Random value between 0 and 25
    
    def check_triggers(self): # still to be added: network includes HP owner/received recommendation as trigger
        if self.match_boiler_age() > 15 or self.match_renovation_intention() == 1 or self.recommendations > 0:
            if not self.match_annoyance_noise_from_neighbor():
                self.active = True
    
    def prob_adoption(self):
        if self.active:
            baseline = 0  # Adjust as needed
            weighted_sum = sum(self.weights[attr] * self.attributes[attr] for attr in self.weights)
            adoption_prob = 1 / (1 + math.exp(-(baseline + weighted_sum)))
            if adoption_prob > 0.5:  # Threshold for adoption
                self.adopted_hp = True

    def step(self):
        self.check_triggers()
        self.prob_adoption()

def run_batch_simulation(num_runs, num_steps):
    params = {"num_agents": 100}  # Example fixed parameter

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
    num_steps = 5  # Number of time steps for each simulation
    results = pd.DataFrame(run_batch_simulation(num_runs, num_steps))
    # Save results to a CSV file
    results.to_csv("batch_run_results.csv", index=False)
    
    print(results)
