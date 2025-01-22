from mesa import Agent
import random
import math


class HouseholdAgent(Agent):
    def __init__(self, model, area_type):
        super().__init__(model)
        self.area_type = area_type
        self.construction_year = self.assign_construction_year()  # Assign construction year based on given percentages
        self.age = 2025 - self.construction_year  # Calculate house age
        self.hp_owner = self.determine_hp_owner()  # Assign ownership at initialization
        self.recommendations = 0
        # self.recommendation_expiry_steps = 0  # Initialize the recommendation expiry steps
        self.renovation = None
        self.active = False
        self.num_connections = 0  # Initialize the number of connections
        self.made_recommendation = False  # Track if the agent made a recommendation
        self.received_recommendation = False  # Track if the agent received a recommendation
        if self.hp_owner:
            self.noise_annoyance_weight = 3.0
            self.technical_failures_weight = 2.0
            self.performance_below_expectance_weight = 2.0
            self.is_new_hp_owner = True
            self.boiler_age = None
        else:
            self.boiler_age = self.initialize_boiler_age()
            self.renovation_cooldown_steps = 0
        self.attributes = self.initialize_attributes()
        
        # Check if the agent should be active
        self.check_initial_activation()

    def assign_construction_year(self):
        """Assign construction year based on given percentages."""
        age_ranges = {
            (1000, 1850): 0.0084,
            (1850, 1905): 0.0347,
            (1905, 1925): 0.0544,
            (1925, 1945): 0.0846,
            (1945, 1955): 0.0432,
            (1955, 1965): 0.0952,
            (1965, 1975): 0.1573,
            (1975, 1985): 0.1411,
            (1985, 1995): 0.1255,
            (1995, 2005): 0.1020,
            (2005, 2015): 0.0819,
            (2015, 2024): 0.0717
        }
        cumulative_prob = 0
        rand = random.random()
        for (start_year, end_year), prob in age_ranges.items():
            cumulative_prob += prob
            if rand < cumulative_prob:
                return random.randint(start_year, end_year)
        # This point should never be reached if the probabilities sum to 1
        raise ValueError("The probabilities do not sum to 1.")

    def initialize_boiler_age(self):
        """ This method assigns the boiler_age based on the construction year, 
        assuming a new boiler is installed every 15 years.
        Should be reevaluated to consider the construction year distribution.
        Transform to age of heating system. 
        """	 
        if self.hp_owner:
            return None
        else:
            return self.age % 15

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
                "renovation":  self.renovate(),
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
        The current implementation assumes that 50% of the agents that did not have a bad experience 
        would recommend the HP to their neighbors.
        Only new hp owners can make recommendations, this ensures that the recommendation is only made once.
        Recommendations are only made to some neighbors in the network with a probability of 0.5.
        '''
        if self.hp_owner and self.is_new_hp_owner:
            weighted_sum_hp_annoyances = sum(self.attributes.values())
            threshold = 0
            neighbor_recommendation_rate = 1 # Set the probability of making a recommendation to a neighbor
            make_recommendation_probability = 1 # Set the probability of making a recommendation

            if weighted_sum_hp_annoyances <= threshold and random.random() < make_recommendation_probability and hasattr(self.model, "network"):
                self.made_recommendation = True
                for neighbor in self.model.network.neighbors(self):
                    if not neighbor.hp_owner and random.random() < neighbor_recommendation_rate:
                        neighbor.receive_recommendation()
            self.is_new_hp_owner = False

    def receive_recommendation(self):
        """Receive recommendations from neighbors. 
        Recommendations expire after 3 years (3 steps).
        """
        self.recommendations += 1
        # self.recommendation_expiry_steps = 3  # Set the expiry steps to 3 years
        self.received_recommendation = True

    def renovate(self):
        """
        Initialized renovation decision based on a probability of 1% per step.
        """
        if not self.hp_owner:  # Only update for non-HP owners
            if random.random() < 0.01:  # 1% chance to trigger renovation
                self.renovation = True
                self.renovation_cooldown_steps = 15  # 15 years in steps
            else:
                self.renovation = False
        else:   
            self.renovation = None

    def update_renovation(self):
        """
        Update the renovation decision of the agent. After a year, the renovation is dropped. 
        For the next 15 years, renovation is not considered.
        """
        if not self.hp_owner:  # Only update for non-HP owners
            if self.renovation_cooldown_steps > 0:
                # If in cooldown period, reduce the cooldown and reset renovation 
                self.renovation_cooldown_steps -= 1
                self.renovation = False
            else:
                # If not in cooldown, probabilistically determine renovation 
                if random.random() < 0.01:  # 1% chance to trigger renovation 
                    self.renovation = True
                    self.renovation_cooldown_steps = 15  # 15 years in steps
                else:
                    self.renovation = False
        self.attributes["renovation"] = self.renovation

    def check_initial_activation(self):
        if (self.boiler_age is not None and self.boiler_age > 12) or self.renovation == True:
            self.active = True

    def check_triggers(self):
        if (self.boiler_age is not None and self.boiler_age > 12) or self.renovation == True or self.recommendations > 2:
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
            adoption_intention = 1 / (1 + math.exp(-weighted_sum))
            intention_to_behavior_gap = 0.28  # Only 30% of intentions turn into actual adoption. Value derived from meta-analysis by Sheeran (2002).
            if adoption_intention > 0.8 and random.random() < intention_to_behavior_gap: 
                self.hp_owner = True
                self.is_new_hp_owner = True

    def step(self):  
        self.age += 1 
        if self.hp_owner:
            self.has_recommended = False  # Reset the flag at the beginning of each step for hp_owner agents
            self.make_recommendation()
            self.boiler_age = None
            self.renovation = None
        else: 
            self.boiler_age += 1
            self.update_renovation()
            self.check_triggers()
            self.prob_adoption()
            # if self.recommendation_expiry_steps > 0:
            #     self.recommendation_expiry_steps -= 1  # Decrease the expiry steps
            #     if self.recommendation_expiry_steps == 0:
            #         self.recommendations = 0  # Reset recommendations if expired
            if self.boiler_age > 15 and not self.hp_owner: # If the boiler age exceeds 15 but no heat pump was adopted, a new boiler is adopted and thus the boiler age becomes 0 and the agent is inactive again
                self.boiler_age = 0  # Reset boiler age
                self.active = False  # Deactivate the agent
