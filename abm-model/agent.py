from mesa import Agent
import random

class HouseholdAgent(Agent):
    def __init__(self, model, area_type, age):
        super().__init__(model)
        self.area_type = area_type
        self.age = age

    def determine_hp_owner(self):
        hp_probabilities = {
            1: 0.078,
            2: 0.062,
            3: 0.061,
            4: 0.08,
            5: 0.107
        }
        return random.random() < hp_probabilities[self.area_type]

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

        satisfaction = random.choices(
            ["satisfied", "neutral", "unsatisfied"],
            weights=[77.5, 17, 5.5],
            k=1
        )[0]

        return {
            "noise_annoyance": noise_annoyance_value,
            "technical_failures": technical_failures_value,
            "performance_below_expectance": performance_below_expectance_value,
            "satisfaction": satisfaction,
            "make_recommendation": None  # Placeholder for future function
        }
    
    def make_recommendation(self, noise_annoyance_value, technical_failures_value, performance_below_expectance_value, satisfaction):
        # Calculate the total impact from these factors
        total_impact = noise_annoyance_value + technical_failures_value + performance_below_expectance_value

        # Define a threshold for recommendation, still to be updated
        threshold = 7

        # Make recommendation based on the total impact being below the threshold and satisfaction
        if total_impact <= threshold and satisfaction == "satisfied":
            return True
        else:
            return False

class NonHpOwnerAgent(HouseholdAgent):
    def __init__(self, model, area_type, age):
        super().__init__(model, area_type, age)
        self.active = False
        self.attributes = self.initialize_attributes()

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
            "remaining_lifetime_heating_system": self.match_remaining_lifetime_heating_system(),
            "get_recommendation": None  # Placeholder for future function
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
    
    def match_renovation_intention(self):
        return random.choice([0, 1])  # Randomly 0 or 1

    def match_annoyance_noise_from_neighbor(self):
        return random.random() < 0.02  # 2% chance of being True
    
    def match_remaining_lifetime_heating_system(self):
        return random.randint(0, 25)  # Random value between 0 and 25

    def step(self):
        # Define the behavior of the agent in each step
        pass