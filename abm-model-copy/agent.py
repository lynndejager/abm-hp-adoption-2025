from mesa import Agent
import random
import math
import numpy as np

class HouseholdAgent(Agent):
    def __init__(self, model, area_type):
        super().__init__(model)
        self.area_type = area_type
        self.construction_year = self.assign_construction_year()  # Assign construction year based on given percentages
        self.age = 1993 - self.construction_year  # Calculate house age
        self.hp_owner = self.determine_hp_owner()  # Assign ownership at initialization
        # self.hp_owner = False  # Initialize the HP ownership flag
        self.total_received_recommendations = 0
        self.recommendation_expiry_steps = 0  # Initialize the recommendation expiry steps
        self.renovation = None
        self.active = False
        self.ready_for_adoption = False  # Initialize the ready_for_adoption flag
        self.annoyance_noise_from_neighbor = False
        self.num_connections = 0  # Initialize the number of connections
        self.made_positive_recommendation = False  # Track if the agent made a positive recommendation
        self.received_positive_recommendation = False  # Track if the agent received a positive recommendation
        self.made_negative_recommendation = False  # Track if the agent made a negative recommendation
        self.received_negative_recommendation = False  # Track if the agent received a negative recommendation
        self.is_new_hp_owner = self.hp_owner  # Initialize the flag based on initial HP ownership
        if self.hp_owner:
            self.is_new_hp_owner = True
            self.boiler_age = None
            self.replacement_age = None
        else:
            self.boiler_age, self.replacement_age = self.initialize_boiler_age()
            self.renovation_cooldown_steps = 0
        self.attributes = self.initialize_attributes()
        
        # Check if the agent should be active
        self.check_initial_activation()

    def assign_construction_year(self):
        """Assign construction year based on given percentages."""
        age_ranges = {
            # (1000, 1850): 0.0084,
            # (1850, 1905): 0.0347,
            # (1905, 1925): 0.0544,
            # (1925, 1945): 0.0846,
            # (1945, 1955): 0.0432,
            # (1955, 1965): 0.0952,
            # (1965, 1975): 0.1573,
            # (1975, 1985): 0.1411,
            # (1985, 1995): 0.1255,
            # (1995, 2005): 0.1020,
            # (2005, 2015): 0.0819,
            # (2015, 2024): 0.0717
            (1000, 1850): 0.01,
            (1850, 1905): 0.05,
            (1905, 1925): 0.07,
            (1925, 1945): 0.11,
            (1945, 1955): 0.06,
            (1955, 1965): 0.13,
            (1965, 1975): 0.21,
            (1975, 1985): 0.19,
            (1985, 1993): 0.17,
        }
        cumulative_prob = 0
        rand = random.random()
        for (start_year, end_year), prob in age_ranges.items():
            cumulative_prob += prob
            if rand < cumulative_prob:
                construction_year = random.randint(start_year, end_year)
                return min(construction_year, 1993)  # Cap the construction year at 2025

    def initialize_boiler_age(self):
        """ This method assigns the boiler_age based on the construction year, 
        assuming a new boiler is installed using a Weibull distribution.
        """
        if self.hp_owner:
            return None, None
        else:
            if self.construction_year < 1965:
                # Assume boiler installed between 1965 and 1975
                installation_year = random.randint(1965, 1975)
            else:
                installation_year = self.construction_year
            current_year = 1993
            boiler_age = current_year - installation_year

            # Calculate the initial boiler age using Weibull distribution
            weibull_scale = 28.5
            weibull_shape = 2.39
            replacement_age = np.random.weibull(weibull_shape) * weibull_scale

            # Handle extreme boiler ages by simulating past replacements to adjust the age until it makes sense 
            max_replacements = 10 # Prevent infinite loop
            replacements = 0
            while boiler_age > replacement_age and replacements < max_replacements:
                boiler_age -= replacement_age
                replacement_age = np.random.weibull(weibull_shape) * weibull_scale
                replacements += 1

            return max(round(boiler_age), 0), replacement_age  # Ensure boiler_age is not negative

    def determine_hp_owner(self):
        # hp_probabilities = {
        #     1: 0.078,
        #     2: 0.062,
        #     3: 0.061,
        #     4: 0.08,
        #     5: 0.107
        # }
        hp_probabilities = {
            1: 0.00000005,  # Very low probability for rural areas
            2: 0.00000007,  # Slightly higher for suburban
            3: 0.0000001,   # A bit more for semi-urban areas
            4: 0.00000012,  # Moderate for more urbanized areas
            5: 0.00000015,  # Highest for urban areas, but still very low
        }
        return random.random() < hp_probabilities[self.area_type]

    def initialize_attributes(self):
        if self.hp_owner:
            noise_annoyance = random.random() < 0.05
            technical_failures = random.random() < 0.24
            performance_below_expectance = random.random() < 0.3
            # noise_annoyance = True
            # technical_failures = True
            # performance_below_expectance = True
            # noise_annoyance = False
            # technical_failures = False
            # performance_below_expectance = False

            return {
                "noise_annoyance": noise_annoyance,
                "technical_failures": technical_failures,
                "performance_below_expectance": performance_below_expectance
            }
        else:
            return {
                # "attitude": random.random(),
                # "environmental_concern": random.random(),
                # "technical_knowledge": random.random(),
                # "personal_norm": random.random(),
                # "perceived_ease_of_use": random.random(),
                "home_suitability": self.match_home_suitability(),
                "ease_of_adoption": self.match_ease_of_adoption(),
                "lack_of_affordability": self.match_lack_of_affordability(),
                "perception_of_technical_maturity": self.match_technical_maturity(),
                "need_of_new_system": self.match_need_of_new_system(),
                "renovation":  self.renovate(),
                "annoyance_noise_from_neighbor": False,  # Initialize with False
                "boiler_age": self.boiler_age,
                "replacement_age": self.replacement_age,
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

    def make_positive_recommendation(self):
        '''90% of HP owners will make a positive recommendation to a random number of non-HP owners in their network.
        The non-HP owners on the receiving end of this positive recommendation add +1 to their positive recommendation count.
        If the HP owner does not make a positive recommendation, they will make a negative recommendation.
        '''
        if self.hp_owner:
            recommendation_probability = 0.9
            if self.attributes.get("noise_annoyance", False):
                recommendation_probability = min(recommendation_probability, 0.675)
            elif self.attributes.get("technical_failures", False):
                recommendation_probability = min(recommendation_probability, 0.818)
            elif self.attributes.get("performance_below_expectance", False):
                recommendation_probability = min(recommendation_probability, 0.818)

            if random.random() < recommendation_probability:
                neighbors = list(self.model.network.neighbors(self))
                non_hp_neighbors = [neighbor for neighbor in neighbors if not neighbor.hp_owner]
                if non_hp_neighbors: # Ensure there are valid targets
                    num_recommendations = random.randint(1, len(non_hp_neighbors))
                    recommended_neighbors = random.sample(non_hp_neighbors, num_recommendations)
                    for neighbor in recommended_neighbors:
                        neighbor.receive_positive_recommendation()
                    self.made_positive_recommendation = True  # Track that the agent made a positive recommendation
            else:
                self.make_negative_recommendation()

    def make_negative_recommendation(self):
        '''HP owners who do not make a positive recommendation will make a negative recommendation to a random number of non-HP owners in their network.
        The non-HP owners on the receiving end of this negative recommendation deduct 2 from their total recommendation count.
        '''
        if self.hp_owner:
            neighbors = list(self.model.network.neighbors(self))
            non_hp_neighbors = [neighbor for neighbor in neighbors if not neighbor.hp_owner]
            if non_hp_neighbors:  # Ensure there are valid targets
                num_recommendations = random.randint(1, len(non_hp_neighbors))
                recommended_neighbors = random.sample(non_hp_neighbors, num_recommendations)
                for neighbor in recommended_neighbors:
                    neighbor.receive_negative_recommendation()
                self.made_negative_recommendation = True  # Track that the agent made a negative recommendation

    def receive_positive_recommendation(self):
        """Receive positive recommendations from neighbors. 
        Positive recommendations expire after 3 years (3 steps).
        """
        self.total_received_recommendations += 1
        self.recommendation_expiry_steps = 3  # Set the expiry steps to 3 years
        self.received_positive_recommendation = True

    def receive_negative_recommendation(self):
        """Receive negative recommendations from neighbors. 
        Deduct 2 from the total recommendation count.
        """
        self.total_received_recommendations -= 2
        self.received_negative_recommendation = True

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
        if self.annoyance_noise_from_neighbor:
            self.active = False
        elif (self.boiler_age is not None and self.boiler_age > 20) or self.renovation == True:
            self.active = True
            # self.ready_for_adoption = True  # Set the ready_for_adoption flag

    def check_triggers(self):
        if self.annoyance_noise_from_neighbor:
            self.active = False
        elif (self.boiler_age is not None and self.boiler_age > 20) or self.renovation == True or self.total_received_recommendations > 2:
            self.active = True
            # self.ready_for_adoption = True  # Set the ready_for_adoption flag

    def prob_adoption(self):
        if self.active and not self.hp_owner and self.boiler_age >= 7:
            weights = {
                # "attitude": 0.527,
                # "environmental_concern": 0.454,
                # "technical_knowledge": 0.404,
                # "personal_norm": 0.528,
                # "perceived_ease_of_use": 0.261,
                "home_suitability": 0.567,
                "ease_of_adoption": 0.567,
                "lack_of_affordability": -0.341,
                "perception_of_technical_maturity": 0.339,
                "need_of_new_system": 0.339,
            }
            weighted_sum = sum(weights[attr] * self.attributes[attr] for attr in weights)
            adoption_intention = 1 / (1 + math.exp(-weighted_sum))
            intention_to_behavior_gap = 0.28  # Only 30% of intentions turn into actual adoption. Value derived from meta-analysis by Sheeran (2002).
            if adoption_intention > 0.7 and random.random() < intention_to_behavior_gap: 
                self.ready_for_adoption = True
                # self.hp_owner = True
                # self.is_new_hp_owner = True
                self.boiler_age = None
                self.attributes["boiler_age"] = None # fix potential stale attributes
                self.renovation = None
                # self.ready_for_adoption = False  # Reset the ready_for_adoption flag

    def adopt_heat_pump(self):
    # Check if the agent is ready for adoption and not already an HP owner
        if self.ready_for_adoption and not self.hp_owner:
        # Mark agent as a new heat pump owner
            self.hp_owner = True
            self.is_new_hp_owner = True  # This flags that the agent just became a HP owner

        # Reset boiler age and any attributes related to the old system
            self.boiler_age = None
            self.attributes["boiler_age"] = None  # Fix potential stale attributes
        
        # Reset renovation and any associated attributes
            self.renovation = None
            # self.ready_for_adoption = False  # Reset the flag after adoption
            self.active = False  # Deactivate the agent after adoption

    def step(self):
        self.age += 1 

        if self.attributes.get("annoyance_noise_from_neighbor", False):
            self.active = False
            # self.ready_for_adoption = False
        
        else:
            if self.hp_owner:
        # Determine if the agent became an HP owner this step
                if self.is_new_hp_owner:  # Only true if they became HP owner in this step
                    self.make_positive_recommendation() # includes an else statement for negative recommendations
            # Reset `is_new_hp_owner` so they can't recommend in future steps
                self.is_new_hp_owner = False

            # self.boiler_age = None
            # self.attributes["boiler_age"] = None # fix potential stale attributes
            # self.renovation = None
        
            else: 
                if self.boiler_age is None:
                    self.boiler_age = 0
                self.boiler_age += 1
                self.update_renovation()
                self.check_triggers()

                if self.ready_for_adoption:
                    self.adopt_heat_pump()
                    self.ready_for_adoption = False  # Reset the flag after adoption

                else:
                    self.prob_adoption()  # This can turn the agent into a new HP owner

                # Calculate the replacement age using Weibull distribution
                weibull_scale = 28.5
                weibull_shape = 2.39

                # If boiler age exceeds replacement age and agent hasn’t adopted an HP, reset boiler
                if self.boiler_age is not None and self.boiler_age > self.replacement_age and not self.hp_owner:
                    self.boiler_age = 0
                    self.replacement_age = np.random.weibull(weibull_shape) * weibull_scale
                    self.active = False
                    self.boiler_age = max(self.boiler_age, 0)  # Ensure boiler_age is not negative
                    
                
    # def step(self):  
    #     self.age += 1 
    #     self.is_new_hp_owner = False  # Reset the flag at the beginning of each step
    #     self.made_positive_recommendation = False  # Reset the flag at the beginning of each step
    #     self.received_positive_recommendation = False  # Reset the flag at the beginning of each step
    #     if self.hp_owner:
    #         if self.is_new_hp_owner:
    #             self.make_positive_recommendation()
    #             self.is_new_hp_owner = False  # Disable further recommendations after this step
    #         # self.has_recommended = False  # Reset the flag at the beginning of each step for hp_owner agents
    #         # self.make_positive_recommendation()
    #         self.boiler_age = None
    #         self.renovation = None
    #     else: 
    #         self.boiler_age += 1
    #         self.update_renovation()
    #         self.check_triggers()
    #         self.prob_adoption()
    #         if self.recommendation_expiry_steps > 0:
    #             self.recommendation_expiry_steps -= 1  # Decrease the expiry steps
    #             if self.recommendation_expiry_steps == 0:
    #                 self.positive_recommendations = 0  # Reset positive recommendations if expired
    #         if self.boiler_age > 15 and not self.hp_owner: # If the boiler age exceeds 15 but no heat pump was adopted, a new boiler is adopted and thus the boiler age becomes 0 and the agent is inactive again
    #             self.boiler_age = 0  # Reset boiler age
    #             self.active = False
