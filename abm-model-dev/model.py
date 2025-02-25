from mesa import Model
from mesa.datacollection import DataCollector
from mesa.space import MultiGrid
from agent import HouseholdAgent
import networkx as nx
import random
import math
import matplotlib.pyplot as plt
import pandas as pd
from SALib.sample import saltelli
from SALib.analyze import sobol

historical_data = pd.read_csv("historical_data_hp_adoption_cbs.csv")
# # historical_data["TimeStep"] = historical_data["Perioden"] - historical_data["Perioden"].min()
print(historical_data.head())

class UrbanModel(Model):
    def __init__(self, num_agents, noise_annoyance_prob=0.05, technical_failures_prob=0.24, performance_below_expectance_prob=0.30, recommendation_probability=0.9, weibull_scale=28.5, renovation_cooldown_steps=15, weights=None, intention_to_behavior_gap=0.28, adoption_intention_threshold=0.7, 
                 renovation_probability=0.01, boiler_age_threshold=20, recommendations_threshold=2):
        super().__init__()
        self.num_agents = num_agents
        self.noise_annoyance_prob = noise_annoyance_prob
        self.technical_failures_prob = technical_failures_prob
        self.performance_below_expectance_prob = performance_below_expectance_prob
        self.recommendation_probability = recommendation_probability
        self.weibull_scale = weibull_scale
        self.renovation_cooldown_steps = renovation_cooldown_steps
        self.weights = weights if weights is not None else {
            "home_suitability": 0.567,
            "ease_of_adoption": 0.567,
            "lack_of_affordability": -0.341,
            "perception_of_technical_maturity": 0.339,
            "need_of_new_system": 0.339
        }
        self.intention_to_behavior_gap = intention_to_behavior_gap
        self.adoption_intention_threshold = adoption_intention_threshold
        self.renovation_probability = renovation_probability
        self.boiler_age_threshold = boiler_age_threshold
        self.recommendations_threshold = recommendations_threshold

        self.urban_areas = self.create_urban_areas()
        self.grid_width, self.grid_height, self.area_cells = self.calculate_grid_size()
        self.grid = MultiGrid(self.grid_width, self.grid_height, torus=False)
        # Initialize cell_area_map
        self.cell_areas, self.cell_area_map = self.assign_urban_areas()
        self.network = nx.Graph()

        # Create and place agents
        for i in range(self.num_agents):
            # Randomly select an area type based on urban percentages 
            # (treating the percentages as the relative likelihood of each area type being selected)
            area_type = random.choices(
                population=list(self.urban_areas.keys()),
                weights=list(self.urban_areas.values()),
                k=1)[0]
            a = HouseholdAgent(self, area_type)
            self.agents.add(a)
            self.place_agent(a, area_type)

        # Create proximity-based small-world network
        self.create_proximity_network()

        # Initialize annoyance noise from neighbor before the first step
        self.initialize_annoyance_noise()

        # Set up data collection
        self.datacollector = DataCollector(
            model_reporters={"Total HP Owners": self.count_hp_owners}
                            #  "Total Activated Agents": self.count_activated_agents},
            # agent_reporters={"HP owner": "hp_owner",
            #                  "Total received recommendations": "total_received_recommendations",
            #                  "Renovation": "renovation",
            #                  "Position": lambda a: a.pos, 
            #                  "Area Type": "area_type", 
            #                  "Construction year": "construction_year",
            #                  "Age boiler": "boiler_age",
            #                  "House age": "age",
            #                  "Num Connections": "num_connections",
            #                  "Active": "active",
            #                  "Made Positive Recommendation": "made_positive_recommendation",
            #                  "Received Positive Recommendation": "received_positive_recommendation",
            #                  "Made Negative Recommendation": "made_negative_recommendation",
            #                  "Received Negative Recommendation": "received_negative_recommendation",
            #                  "Annoyance Noise from Neighbor": "annoyance_noise_from_neighbor",
            #                  "Ready for Adoption": "ready_for_adoption"}
        )
        self.running = True  # Indicates if the model is running
        self.datacollector.collect(self)

    def count_hp_owners(self):
        return sum(1 for agent in self.agents if agent.hp_owner) # Count HP owners 

    def count_activated_agents(self):
        return sum(1 for agent in self.agents if agent.active)  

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
            self.network.add_node(agent)
        for agent in self.agents:
            distances = []
            for other_agent in self.agents:
                if agent.pos is not None and other_agent.pos is not None:
                    dist = math.sqrt((agent.pos[0] - other_agent.pos[0]) ** 2 + (agent.pos[1] - other_agent.pos[1]) ** 2)
                    distances.append((dist, other_agent))
            distances.sort(key=lambda x: x[0])
            num_connections = random.randint(6, 10)  # Varying number of connections between 6 and 10
            agent.num_connections = num_connections  # Store the number of connections for the agent
            for _, neighbor in distances[:num_connections]:
                if random.random() < rewiring_prob:
                    # Rewire to a random agent
                    random_agent = random.choice(self.agents)
                    while random_agent == agent or self.network.has_edge(agent, random_agent):
                        random_agent = random.choice(self.agents)
                    self.network.add_edge(agent, random_agent)
                else:
                    self.network.add_edge(agent, neighbor)
        return self.network

    def initialize_annoyance_noise(self):
        # self.agents.annoyance_noise_from_neighbor = False  # Initialize annoyance attribute for all agents

        hp_owners = [agent for agent in self.agents if agent.hp_owner]
        non_hp_owners = [agent for agent in self.agents if not agent.hp_owner]

        # Step 1: Calculate initial annoyance percentage (2%)
        initial_annoyance_percentage = 0.02

        # Step 2: Determine number of annoyed non-HP owners
        num_annoyed = math.ceil(initial_annoyance_percentage * len(non_hp_owners))

        # Step 3: Calculate distances between HP and non-HP owners
        distances = []
        for hp_owner in hp_owners:
            for non_hp_owner in non_hp_owners:
                if hp_owner.pos is not None and non_hp_owner.pos is not None:
                    dist = math.sqrt((hp_owner.pos[0] - non_hp_owner.pos[0]) ** 2 + (hp_owner.pos[1] - non_hp_owner.pos[1]) ** 2)
                    distances.append((dist, non_hp_owner))

        # Step 4: Sort distances and annoy the closest non-HP owners
        distances.sort(key=lambda x: x[0])
        for _, non_hp_owner in distances[:num_annoyed]:
            non_hp_owner.annoyance_noise_from_neighbor = True
    
    def step(self):
        for agent in self.agents:
            agent.made_positive_recommendation = False
            agent.received_positive_recommendation = False
            agent.made_negative_recommendation = False
            agent.received_negative_recommendation = False
            # if not agent.hp_owner:
            #     agent.annoyance_noise_from_neighbor = False  # Reset annoyance attribute for non-HP owners

        hp_owners = [agent for agent in self.agents if agent.hp_owner]
        non_hp_owners = [agent for agent in self.agents if not agent.hp_owner]

        # Step 1: Calculate dynamic annoyance percentage
        base_annoyance = 0.02
        k = 0.5  # Scaling factor for dynamic growth
        max_annoyance = 0.5  # Optional cap for maximum annoyance percentage
        hp_owner_ratio = len(hp_owners) / self.num_agents
        annoyance_percentage = base_annoyance + k * hp_owner_ratio
        annoyance_percentage = min(annoyance_percentage, max_annoyance)  # Optional cap

        # Step 2: Determine number of annoyed non-HP owners
        num_annoyed = math.ceil(annoyance_percentage * len(non_hp_owners))

        # Step 3: Calculate distances between HP and non-HP owners
        distances = []
        for hp_owner in hp_owners:
            for non_hp_owner in non_hp_owners:
                if hp_owner.pos is not None and non_hp_owner.pos is not None:
                    dist = math.sqrt((hp_owner.pos[0] - non_hp_owner.pos[0]) ** 2 + (hp_owner.pos[1] - non_hp_owner.pos[1]) ** 2)
                    distances.append((dist, non_hp_owner))

        # Step 4: Sort distances and annoy the closest non-HP owners
        distances.sort(key=lambda x: x[0])
        for _, non_hp_owner in distances[:num_annoyed]:
            non_hp_owner.annoyance_noise_from_neighbor = True

        self.agents.shuffle_do("step")

        # for agent in self.agents:
        #     if not agent.hp_owner:
        #         agent.annoyance_noise_from_neighbor = False  # Reset annoyance attribute for non-HP owners after step function to prevent interference

        self.datacollector.collect(self)

    def visualize_network(self):
        pos = {agent: (agent.pos[1], agent.pos[0]) for agent in self.agents}
        plt.figure(figsize=(10, 10))
        nx.draw(self.network, pos, with_labels=True, node_size=50, node_color="blue", edge_color="gray")
        plt.show()

# if __name__ == "__main__":
#     # Initialize the model
#     num_agents = 100
#     model = UrbanModel(num_agents)

#     # Run the model for a specified number of steps
#     num_steps = 30
#     for step in range(num_steps):
#         model.step()
#         print(f"Step {step + 1} completed.")

#     # Collect and print the data
#     model_data = model.datacollector.get_model_vars_dataframe()
#     agent_data = model.datacollector.get_agent_vars_dataframe()
#     print(model_data)
#     print(agent_data)

#     model_data["HP Growth Rate"] = model_data["Total HP Owners"].pct_change() * 100

#     # Plot comparison
#     plt.figure(figsize=(10, 5))
#     plt.plot(model_data.index, model_data["HP Growth Rate"], label="Model Growth Rate", marker="o")
#     plt.plot(historical_data["Perioden"], historical_data["Groei"], label="Historical Growth Rate", marker="s")

#     plt.xlabel("Perioden")
#     plt.ylabel("HP Growth Rate (%)")
#     plt.title("Comparison of HP Growth Rate: Model vs. Historical Data")
#     plt.legend()
#     plt.show()
