from mesa import Agent
import random
import math


class HouseholdAgent(Agent):
    def __init__(self, model, area_type, age):
        super().__init__(model)
        self.area_type = area_type
        self.age = age
        self.hp_owner = self.determine_hp_owner()  # Assign ownership at initialization
        self.recommendations = 0
        self.active = False
        if self.hp_owner:
            self.noise_annoyance_weight = 3.0
            self.technical_failures_weight = 2.0
            self.performance_below_expectance_weight = 2.0
            self.has_recommended = False
            self.is_new_hp_owner = True  # Initialize the flag based on initial ownership
        else: 
            self.boiler_age = self.initialize_boiler_age()
            self.renovation_intention = random.random() < 0.02
            self.renovation_intention_steps = 0
            self.renovation_cooldown_steps = 0
        self.attributes = self.initialize_attributes()
        
        

    def initialize_boiler_age(self):
        """ This method assigns the boiler_age based on the house age, 
        assuming a new boiler is installed every 25 years.
        Should be reevaluated to consider the house age distribution.
        Also, we could add the age of the HP system in the future. 
        Transform to age of heating system. 
        Last thing to consider is to add an age after which the boiler needs to be replaced 
        and is replaced with another boiler if HP not adopted. 
        """	 
        if self.hp_owner:
            return None
        else:
            return self.age % 25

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
        if self.hp_owner:
            noise_annoyance = random.random() < 0.05
            technical_failures = random.random() < 0.24
            performance_below_expectance = random.random() < 0.3

            return {
                "noise_annoyance": self.noise_annoyance_weight if noise_annoyance else 0,
                "technical_failures": self.technical_failures_weight if technical_failures else 0,
                "performance_below_expectance": self.performance_below_expectance_weight if performance_below_expectance else 0
            }
        else:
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
                "renovation_intention":  random.random() < 0.02,
                "annoyance_noise_from_neighbor": random.random() < 0.02,
                "boiler_age": self.boiler_age,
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

    def match_ease_of_adoption(self):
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

    def make_recommendation(self):
        '''Need to reevaluate the method to make recommendations to neighbors. 
        The current implementation assumes that all agents that did not have a bad experience 
        would recommend the HP to their neighbors. More complex models could be implemented.
        '''
        if self.hp_owner and self.is_new_hp_owner and not self.has_recommended:
            total_impact = sum(self.attributes.values())
            threshold = 0
            if total_impact <= threshold and hasattr(self.model, "network"):
                for neighbor in self.model.network.neighbors(self):
                    if not neighbor.hp_owner:
                        neighbor.receive_recommendation()
                self.has_recommended = True  # Set the flag to True after making a recommendation
                self.is_new_hp_owner = False  # Reset the new hp owner flag after the first recommendation

    def receive_recommendation(self):
        """Need to reevaluate the method to receive recommendations from neighbors. 
        The step is every two weeks so this should be less frequent. 
        Maybe add a probability in the making recommendation method.
        Maybe reset after a while"""
        self.recommendations += 1


    def update_renovation_intention(self):
        """Update the renovation intention of the agent based on a probability of 2% per step. 
        Proposal is to reevaluate the intention after a month (can be dropped), after a year of renovation 
        the intention is dropped. For the next 10 years the intention is not considered."""
        if not self.hp_owner:
            if self.renovation_cooldown_steps > 0:
                self.renovation_cooldown_steps -= 1
                self.renovation_intention = False
            else:
                self.renovation_intention_steps += 1
                part_steps = 2  # 1 month (2 steps, each step is 2 weeks)
                tot_steps = 26  # 1 year
                if self.renovation_intention_steps >= part_steps:
                    self.renovation_intention = random.random() < 0.02
                    self.attributes["renovation_intention"] = self.renovation_intention
                    if self.renovation_intention_steps >= tot_steps:
                        self.renovation_intention = False
                        self.renovation_intention_steps = 0  # Reset the counter
                        self.renovation_cooldown_steps = 26 * 10  # 10 years cooldown
                    self.attributes["renovation_intention"] = self.renovation_intention

    def check_triggers(self):
        if self.attributes["boiler_age"] > 20 or self.attributes["renovation_intention"] == 1 or self.recommendations > 2:
            if not self.attributes["annoyance_noise_from_neighbor"]:
                self.active = True

    def prob_adoption(self):
        if self.active and not self.hp_owner:
            weights = {
                "attitude": 0.527,
                "environmental_concern": 0.454,
                "technical_knowledge": 0.404,
                "personal_norm": 0.528,
                "perceived_ease_of_use": 0.261,
                "home_suitability": 0.567,
                "ease_of_adoption": 0.567,
                "lack_of_affordability": -0.341,
                "perception_of_technical_maturity": 0.339,
                "need_of_new_system": 0.339,
            }
            weighted_sum = sum(weights[attr] * self.attributes[attr] for attr in weights)
            adoption_prob = 1 / (1 + math.exp(-weighted_sum))
            if adoption_prob > 0.5:
                self.hp_owner = True
                self.is_new_hp_owner = True  # Set the new hp owner flag when an agent adopts the HP
                self.has_recommended = False  # Initialize the has_recommended flag

    def step(self):   
        if self.hp_owner:
            self.has_recommended = False  # Reset the flag at the beginning of each step for hp_owner agents
            self.make_recommendation()
            self.boiler_age = None
            self.renovation_intention = None
        else:
            self.boiler_age += 1 / 26
            self.update_renovation_intention()
            self.check_triggers()
            self.prob_adoption()
