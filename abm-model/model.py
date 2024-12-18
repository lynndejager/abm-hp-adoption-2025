from mesa import Model
from mesa.datacollection import DataCollector
from mesa.space import MultiGrid
from agent import HouseholdAgent
import random
import math

class UrbanModel(Model):
    def __init__(self, num_agents):
        super().__init__()
        self.num_agents = num_agents
        self.urban_areas = self.create_urban_areas()
        self.grid_width, self.grid_height = self.calculate_grid_size()
        self.grid = MultiGrid(self.grid_width, self.grid_height, torus=False)
        # Set up data collection
        self.datacollector = DataCollector(
            model_reporters={"H": "households"},
            agent_reporters={"HP owner": "hp_owner"},
        )
        self.running = True  # Indicates if the model is running
        self.datacollector.collect(self)

        # Assign urban areas
        self.assign_urban_areas()

        # Create and place agents
        self.households = self.create_households(num_agents)

    def create_urban_areas(self):
        # Define urban area percentages based on CBS data
        urban_percentages = {
            1: 0.15,  # zeer stedelijk
            2: 0.25,  # sterk stedelijk
            3: 0.20,  # matig stedelijk
            4: 0.25,  # weinig stedelijk
            5: 0.15   # niet stedelijk
        }
        return urban_percentages

    def calculate_grid_size(self):
        # Define densities (agents per square meter) for each urban area type
        densities = {
            1: 2500,  # zeer sterk stedelijk
            2: 2000,  # sterk stedelijk
            3: 1250,  # matig stedelijk
            4: 750,   # weinig stedelijk
            5: 250    # niet stedelijk
        }

        total_area = 0
        for area, percentage in self.urban_areas.items():
            num_agents_in_area = self.num_agents * percentage
            area_size = num_agents_in_area / densities[area]
            total_area += area_size

        grid_size = math.ceil(math.sqrt(total_area))
        return grid_size, grid_size

    def assign_urban_areas(self):
        total_cells = self.grid.width * self.grid.height
        area_counts = {area: int(total_cells * percentage) for area, percentage in self.urban_areas.items()}
        
        center_x, center_y = self.grid.width // 2, self.grid.height // 2
        self.cell_areas = {}

        def get_distance(cell):
            x, y = cell
            return abs(x - center_x) + abs(y - center_y)

        all_cells = [(x, y) for x in range(self.grid.width) for y in range(self.grid.height)]
        all_cells.sort(key=get_distance)

        for area, count in area_counts.items():
            for _ in range(count):
                cell = all_cells.pop(0)
                self.cell_areas[cell] = area

    def create_households(self, n):
        densities = {
            1: 2500,  # zeer sterk stedelijk
            2: 2000,  # sterk stedelijk
            3: 1250,  # matig stedelijk
            4: 750,   # weinig stedelijk
            5: 250    # niet stedelijk
        }

        households = []
        area_counts = {area: int(n * percentage) for area, percentage in self.urban_areas.items()}

        for area, count in area_counts.items():
            for i in range(count):
                age = random.randint(0, 100)  # Example age assignment
                household = HouseholdAgent(self, area, age)
                households.append(household)
                self.place_agent(household, area)
        return households

    def place_agent(self, agent, area_type):
        possible_cells = [cell for cell, area in self.cell_areas.items() if area == area_type]
        if possible_cells:
            cell = random.choice(possible_cells)
            self.grid.place_agent(agent, cell)

    def step(self):
        self.agents.shuffle_do("step")
        self.datacollector.collect(self)
