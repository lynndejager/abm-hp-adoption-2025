from mesa import Agent
import random
import math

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
            for neighbor in self.model.network.neighbors(self):
                if isinstance(neighbor, NonHpOwnerAgent):
                    neighbor.receive_recommendation()
            return True
        else:
            return False
    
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
        print(f"NonHpOwnerAgent step: {self.unique_id}, active: {self.active}, recommendations: {self.recommendations}, adopted_hp: {self.adopted_hp}")

if __name__ == "__main__":
    from model import UrbanModel  # Ensure this import is correct

    # Create an instance of the model with 10 agents
    model = UrbanModel(num_agents=10)

    # Run the model for 5 steps
    for i in range(5):
        print(f"Step {i+1}")
        model.step()