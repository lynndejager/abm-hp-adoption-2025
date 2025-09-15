from mesa import Agent
import math
import random

class HouseholdAgent(Agent):
    def __init__(self, model, area_type, weibull_scale=28.5, weibull_shape=2.39):
        super().__init__(model)

        """Home and location attributes."""
        self.area_type = area_type
        self.construction_year = self.assign_construction_year()
        self.age = 2025 - self.construction_year  # Set to current year
        self.renovation = None
        
        """Resident attributes."""
        self.active = False
        self.intends_to_adopt = False  
        self.annoyance_noise_from_neighbor = False
        self.num_connections = 0
        self.descriptive_norm = 0
        self.descriptive_norm_weight = self.random.uniform(0.2, 0.6) # randomly chosen values, to be updated with data
        self.perceived_expectation = self.random.uniform(0, 1)  # randomly chosen values, to be updated with data
        self.injunctive_norm_sensitivity = self.random.uniform(0, 1)  # randomly chosen values, to be updated with data
        self.subjective_norm_sensitivity = self.random.uniform(0, 1)  # Sensitivity to subjective norm
        self.trusted_neighbors = []  # Will be set after all agents are created
        
        """Resident attributes - agent type specific."""
        self.hp_owner = self.determine_hp_owner()
        self.weibull_scale = weibull_scale
        self.weibull_shape = weibull_shape

        if self.hp_owner:
            self.is_new_hp_owner = True
            self.boiler_age = None
            self.replacement_age = None
        else:
            self.boiler_age, self.replacement_age = self.initialize_boiler_age()
        
        self.attributes = self.initialize_attributes()
        self.check_initial_activation()
    
    def assign_construction_year(self):
        """Assign construction year based on percentages of the Dutch Central Bureau of Statistics (CBS)."""
        age_ranges = {
            (1000, 1965): 0.3205,
            (1965, 1975): 0.1573,
            (1975, 1985): 0.1411,
            (1985, 1995): 0.1255,
            (1995, 2005): 0.1020,
            (2005, 2015): 0.0819,
            (2015, 2024): 0.0717
        }
        cumulative_prob = 0
        rand = self.random.random()
        for (start_year, end_year), prob in age_ranges.items():
            cumulative_prob += prob
            if rand < cumulative_prob:
                construction_year = self.random.randint(start_year, end_year)
                return min(construction_year, 2025)  # Cap the construction year at the current year

    def initialize_boiler_age(self):
        """ This method assigns the boiler_age based on the construction year, 
        assuming a new boiler is installed using a Weibull distribution.
        """
        if self.hp_owner:
            return None, None
        else:
            if self.construction_year < 1965:
                installation_year = self.random.randint(1965, 1975)
            else:
                installation_year = self.construction_year
            current_year = 2025 # Set to current year
            boiler_age = current_year - installation_year

            # Calculate the initial boiler age using Weibull distribution
            replacement_age = self.random.weibullvariate(self.weibull_scale, self.weibull_shape)

            # Handle extreme boiler ages by simulating past replacements to adjust the age until it makes sense 
            max_replacements = 10 # Prevent infinite loop
            replacements = 0
            while boiler_age > replacement_age and replacements < max_replacements:
                boiler_age -= replacement_age
                replacement_age = self.random.weibullvariate(self.weibull_scale, self.weibull_shape)
                replacements += 1

            return max(round(boiler_age), 0), replacement_age  # Ensure boiler_age is not negative
        
    def determine_hp_owner(self):
        hp_probabilities = {
            1: 0.078,
            2: 0.062,
            3: 0.061,
            4: 0.08,
            5: 0.107
        }
        return self.random.random() < hp_probabilities[self.area_type]
    
    def initialize_attributes(self):
        if not self.hp_owner:
            return {
                # "renovation":  self.renovate(),
                "annoyance_noise_from_neighbor": False,  
                "boiler_age": self.boiler_age,
                "replacement_age": self.replacement_age,
                "capability": {
                    "home_unsuitable": self.random.random() < 0.41,
                    "no_knowledge": self.match_no_knowledge(),
                    "lack_of_info": self.random.random() < 0.42,
                    "hassle": self.random.random() < 0.33,
                    "plan_to_move_or_renovate": self.random.random() < 0.08, # not a barrier but an enabler, to be changed?
                },
                "opportunity": {
                    "policy_awareness": self.random.random() < 0.43,
                    "financial_benefits": {
                        "energy_bill_savings": self.random.random() < 0.62,
                        "long_term_savings": self.random.random() < 0.51,
                        "increased_home_value": self.random.random() < 0.05
                    },
                    "financial_costs": {
                        "investment_costs": self.random.random() < 0.49, 
                        "long_term_costs": self.random.random() < 0.31
                    }
                },
                "motivation": {
                    "climate_change_mitigation": self.random.random() < 0.56,
                    "reduced_gas_consumption": self.random.random() < 0.71,
                    "energy independence": self.random.random() < 0.19,
                    "positive_attitude": self.random.random() < 0.30,
                    "expectation_hp_mandatory": self.random.random() < 0.18,
                }
            }
        else:
            # Return a default dictionary for HP owners
            return {
                "annoyance_noise_from_neighbor": False,
                "boiler_age": None,
                "replacement_age": None,
                "capability": {},
                "opportunity": {},
                "motivation": {}
            }
    
    def match_no_knowledge(self):
        statement_1_incorrect = self.random.random() < 0.61  
        statement_2_incorrect = self.random.random() < 0.69
        statement_3_incorrect = self.random.random() < 0.50
        statement_4_incorrect = self.random.random() < 0.83 
        statement_5_incorrect = self.random.random() < 0.70
        statement_6_incorrect = self.random.random() < 0.71

        # Count how many statements are incorrect
        incorrect_count = sum([
            statement_1_incorrect,
            statement_2_incorrect,
            statement_3_incorrect,
            statement_4_incorrect,
            statement_5_incorrect,
            statement_6_incorrect
        ])

        # If more than 4 incorrect statements, agent has no knowledge
        return incorrect_count > 4
        
    def has_capability(self, capability):
        # Define hard and soft barriers
        hard_barriers = [
            capability["home_unsuitable"],
            capability["no_knowledge"]
        ]

        soft_barriers = [
            capability["lack_of_info"],
            capability["hassle"],
            capability["plan_to_move_or_renovate"] # This is an enabler, not a barrier, to be changed?
        ]

        # Check if any hard barrier is present
        if any(hard_barriers):
            return False

        # Check if more than one soft barrier is present
        if sum(soft_barriers) > 1:
            return False

        # Otherwise, the agent has capability
        return True
    
    def calculate_net_cost_benefit(self, opportunity):
        benefits = opportunity["financial_benefits"]
        costs = opportunity["financial_costs"]
        policy_awareness = opportunity["policy_awareness"]

        benefit_score = 0
        cost_score = 0

        if benefits["energy_bill_savings"]:
            benefit_score += 1.5
        if benefits["long_term_savings"]:  
            benefit_score += 1.0
        if benefits["increased_home_value"]:
            benefit_score += 0.5

        if costs["investment_costs"]:
            cost_score += 2.0
        if costs["long_term_costs"]:
            cost_score += 1.0

        if policy_awareness:
            cost_score -= 1.0

        net_score = benefit_score - cost_score

        return net_score
    
    def has_opportunity(self, opportunity):
        net_score = self.calculate_net_cost_benefit(opportunity)
        if opportunity["policy_awareness"] and net_score > 0:
            return True
    
    def set_trusted_neighbors(self):
        """Randomly select a subset of neighbors as trusted neighbors."""
        neighbors = list(self.model.network.neighbors(self))
        if neighbors:
            n_trusted = max(1, int(0.3 * len(neighbors)))  # 30% of neighbors, at least 1
            self.trusted_neighbors = random.sample(neighbors, n_trusted)
        else:
            self.trusted_neighbors = []

    def calculate_subjective_norm(self):
        """Proportion of trusted neighbors who are HP owners."""
        if not self.trusted_neighbors:
            return 0
        hp_owners = sum(1 for agent in self.trusted_neighbors if agent.hp_owner)
        return hp_owners / len(self.trusted_neighbors)

    def has_motivation(self, motivation):
        """ This logic assumes that norms amplify the internal motivation score."""
        internal_score = sum(1 for value in motivation.values() if value)
        internal_score_normalized = internal_score / len(motivation)

        injunctive_norm = self.perceived_expectation * self.injunctive_norm_sensitivity

        subjective_norm = self.calculate_subjective_norm() * self.subjective_norm_sensitivity

        # Weights for each component (to be adjusted)
        alpha = 0.5  # internal motivation
        beta = 0.15  # descriptive norm
        gamma = 0.15 # injunctive norm
        delta = 0.2  # subjective norm

        combined_motivation = (
            alpha * internal_score_normalized +
            beta * self.descriptive_norm +
            gamma * injunctive_norm +
            delta * subjective_norm
        )
        return combined_motivation > 0.2  # threshold to be adjusted
    
    def adoption_intention(self):
        if self.active:
            self.intends_to_adopt = (
                self.has_capability(self.attributes["capability"]) and self.has_opportunity(self.attributes["opportunity"]) and self.has_motivation(self.attributes["motivation"])
            )
        return self.intends_to_adopt
    
    def check_initial_activation(self):
        if self.annoyance_noise_from_neighbor:
            self.active = False
        # Decide if renovation to be included here?
        elif (self.boiler_age is not None and self.boiler_age > 20) or self.renovation == True: 
            self.active = True

    def check_triggers(self):
        if self.annoyance_noise_from_neighbor:
            self.active = False
        # Decide if renovation to be included here?
        elif (self.boiler_age is not None and self.boiler_age > 20) or self.renovation == True:
            self.active = True

    def adopt_heat_pump(self):
        """
        The agent adopts a heat pump if it has the intention to do so 
        and is not already a heat pump owner. It is then flagged as a new owner.
        The agent's boiler age and renovation status are reset, and the agent is deactivated.
        """

        if self.intends_to_adopt and not self.hp_owner:
            self.hp_owner = True
            self.is_new_hp_owner = True  
            self.boiler_age = None
            self.attributes["boiler_age"] = None  # Fix potential stale attributes
            self.renovation = None
            self.active = False  

    def update_descriptive_norm(self):
        """
        Updates the descriptive norm based on the proportion of neighbors
        in the agent's social network who have adopted a heat pump.
        """
        # Access the network from the model
        neighbors = list(self.model.network.neighbors(self))
        if not neighbors:
            self.descriptive_norm = 0
            return
        hp_owners = sum(1 for agent in neighbors if agent.hp_owner)
        self.descriptive_norm = hp_owners / len(neighbors)

    def update_lack_of_info(self, p_social_info=0.2, p_external_info=0.05):
        if not self.hp_owner and self.attributes["capability"].get("lack_of_info", False):
            neighbors = list(self.model.network.neighbors(self))
            has_hp_owner_neighbor = any(agent.hp_owner for agent in neighbors)
            # Social info spread
            if has_hp_owner_neighbor and self.random.random() < p_social_info:
                self.attributes["capability"]["lack_of_info"] = False
            # External info
            elif self.random.random() < p_external_info:
                self.attributes["capability"]["lack_of_info"] = False

    def step(self):
        self.age += 1

        # Update descriptive norm dynamically
        self.update_descriptive_norm()
        self.update_lack_of_info()  

        """Agent is not activated if it is annoyed by noise from a neighbor's heat pump."""
        if self.attributes.get("annoyance_noise_from_neighbor", False):
            self.active = False
        
        else:
            if not self.hp_owner: 
                """Boiler ages by 1 year each step."""
                if self.boiler_age is None:
                    self.boiler_age = 0
                self.boiler_age += 1
                # self.update_renovation()
                
                """
                Check if the agent is active and has the intention to adopt a heat pump.
                If so, the agent decides whether to adopt a heat pump or not.
                When the agent has adopted a heat pump, its intention to adopt is reset.
                An active agent with no intention to adopt might develop an intention to adopt a heat pump
                in the next step, depending on its attributes and the model's state.
                """
                self.check_triggers()
                if self.intends_to_adopt:
                    self.adopt_heat_pump()
                    self.intends_to_adopt = False  
                else:
                    self.adoption_intention()  

                """
                If boiler age exceeds replacement age and agent has not adopted a heat pump, 
                it will adopt a boiler and the boiler age is reset.
                """
                if self.boiler_age is not None and self.boiler_age > self.replacement_age and not self.hp_owner:
                    self.boiler_age = 0
                    self.replacement_age = self.random.weibullvariate(self.weibull_scale, self.weibull_shape)
                    self.active = False
                    self.boiler_age = max(self.boiler_age, 0)  # Ensure boiler_age is not negative