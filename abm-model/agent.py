from mesa import Agent
import random

class HouseholdAgent(Agent):
     
    def __init__(self, model, area_type, age):
        super().__init__(model)
        self.area_type = area_type
        self.age = age
        self.hp_owner = self.determine_hp_owner()
        self.attributes = self.initialize_attributes()
        self.active = False

    def determine_hp_owner(self):
        hp_probabilities = {
            1: 0.078,
            2: 0.062,
            3: 0.061,
            4: 0.08,
            5: 0.107
        }
        return random.random() < hp_probabilities[self.area_type]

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
            "recommendation": None
        }

    def match_home_suitability(self):
        return random.choice([0, 1])  # Example match

    def match_ease_of_adoption(self):
        return random.choice([0, 1])  # Example match

    def match_lack_of_affordability(self):
        return random.choice([0, 1])  # Example match

    def match_technical_maturity(self):
        return random.choice([0, 1])  # Example match

    def match_need_of_new_system(self):
        return random.choice([0, 1])  # Example match

    def step(self):
        # Define the behavior of the agent in each step
        pass