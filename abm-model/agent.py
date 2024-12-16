from mesa import Agent
import random

class Household(Agent):
    def __init__(self, unique_id, model, area_type, age):
        super().__init__(unique_id, model)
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

    def recommend(self):
        if self.hp_owner:
            noise_annoyance = random.random() < 0.05
            technical_failures = random.random() < 0.24
            performance_below_expectation = random.random() < 0.7
            satisfaction = "VERY"  # Placeholder for satisfaction level

            if (noise_annoyance + technical_failures + performance_below_expectation) < 0.5 and satisfaction == "VERY":
                self.attributes["recommendation"] = True

    def get_recommendation(self, network):
        if not self.hp_owner:
            if any(agent.hp_owner and agent.attributes["recommendation"] for agent in network):
                self.attributes["recommendation"] = 1

    def trigger_check(self, boiler_age, renovation_intention):
        if not self.hp_owner:
            if boiler_age > 15 or renovation_intention == 1:
                self.active = True

    def prob_adoption(self):
        if self.active:
            baseline = 0  # Define baseline
            adoption_probability = 1 / (1 + random.expovariate(- (baseline + sum(self.attributes.values()))))
            if adoption_probability > 0.5:
                self.hp_owner = True  # Adopt heat pump