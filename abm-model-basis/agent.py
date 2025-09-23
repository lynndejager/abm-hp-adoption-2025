from mesa import Agent
import math
import random

class HouseholdAgent(Agent):
    def __init__(self, model, area_type, weibull_scale=28.5, weibull_shape=2.39):
        super().__init__(model)

        """Home and location attributes."""
        self.area_type = area_type
        self.construction_year = self.assign_construction_year()
        self.age = 2025 - self.construction_year
        self.renovation = None
        self.weibull_scale = weibull_scale
        self.weibull_shape = weibull_shape
        
        """Activation & adoption flags."""
        # self.active = False
        self.intends_to_adopt = False  
        self.hp_owner = self.determine_hp_owner()
        self.is_new_hp_owner = self.hp_owner
        self.boiler_age, self.replacement_age = self.initialize_boiler_age() if not self.hp_owner else (None, None)

        """Social attributes."""
        self.num_connections = 0
        self.descriptive_norm = 0
        self.descriptive_norm_weight = self.random.uniform(0.2, 0.6)
        self.subjective_norm_sensitivity = self.random.uniform(0, 1)
        self.trusted_neighbors = []

        """Motivation attributes."""
        self.sustainability = self.random.random() < 0.56
        self.energy_independence = self.random.random() < 0.19
        self.positive_attitude = self.random.random() < 0.30
        self.fin_benefits = self.random.random() < 0.36
        self.expectation_hp_mandatory = self.random.random() < 0.18
        self.resistance_to_change = self.random.random() < 0.34
        self.hassle = self.random.random() < 0.33
        self.annoyance_noise_from_neighbor = False

        """Capability attributes."""
        self.home_unsuitable = self.random.random() < 0.41
        self.no_knowledge = self.match_no_knowledge()
        self.lack_of_info = self.random.random() < 0.42
        self.no_choice = self.random.random() < 0.3
        self.fin_ability = self.match_fin_ability()

        """Opportunity-related attributes."""
        self.planning_major_renovation = self.random.random() < 0.01
        self.district_heating_soon = self.random.random() < 0.1        # placeholder, data to be added
    
    @property
    def motivation_dict(self):
        return {
            "sustainability": self.sustainability,
            "energy_independence": self.energy_independence,
            "positive_attitude": self.positive_attitude,
            "fin_benefits": self.fin_benefits,
            "expectation_hp_mandatory": self.expectation_hp_mandatory,
            "resistance_to_change": self.resistance_to_change,
            "hassle": self.hassle,
            "annoyance_noise_from_neighbor": self.annoyance_noise_from_neighbor
        }

    @property
    def capability_dict(self):
        return {
            "home_unsuitable": self.home_unsuitable,
            "no_knowledge": self.no_knowledge,
            "lack_of_info": self.lack_of_info,
            "no_choice": self.no_choice,
            "fin_ability": self.fin_ability
        }
    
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
        return self.random.random() < hp_probabilities[self.area_type] # hp owner status will be determined by survey data

    def match_no_knowledge(self):
        incorrect_statements = [self.random.random() < p for p in [0.61, 0.69, 0.50, 0.83, 0.70, 0.71]]
        return sum(incorrect_statements) > 4

    def match_fin_ability(self):
        # placeholder logic to be updated with investment_costs, paybacktime, subsidies+policy awareness data
        return self.random.random() < 0.5
        
    def has_capability(self, capability):
        # Define hard and soft barriers
        hard_barriers = [
            capability["home_unsuitable"],
            capability["no_knowledge"],
            capability["no_choice"],
            capability["fin_ability"]
        ]

        soft_barriers = [
            capability["lack_of_info"]
        ]

        # Check if any hard barrier is present
        if any(hard_barriers):
            return False

        # Check if more than one soft barrier is present
        if sum(soft_barriers) > 1:
            return False

        # Otherwise, the agent has capability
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
        """
        Determines whether the agent has motivation to adopt based on motivators,
        demotivators, and amplification by descriptive/subjective norms.
        """

        # --- Motivators ---
        sustainability = float(motivation.get("sustainability", 0))
        independence = float(motivation.get("energy independence", 0))
        expectation_hp_mandatory = float(motivation.get("expectation_hp_mandatory", 0))
        fin_benefits = float(motivation.get("fin_benefits", 0))

        average_motivators = (sustainability + independence + expectation_hp_mandatory + fin_benefits) / 4.0

        # --- Demotivators ---
        noise = float(motivation.get("annoyance_noise_from_neighbor", 0))
        resistance_to_change = float(motivation.get("resistance_to_change", 0))
        hassle = float(motivation.get("hassle", 0))

        average_demotivators = (noise + resistance_to_change + hassle) / 3.0

        # --- Norm factor ---
        descriptive_norm = self.descriptive_norm
        subjective_norm = self.calculate_subjective_norm()

        raw_norm_factor = (
            self.descriptive_norm_weight * descriptive_norm
            + self.subjective_norm_sensitivity * subjective_norm
        )
        norm_factor = 0.5 + raw_norm_factor * 1.0  # 0.5 + raw_norm_factor * (1.5 - 0.5)

        # --- Amplify motivators by norms ---
        amplified_motivators = average_motivators * norm_factor
        if amplified_motivators > 1:
            amplified_motivators = 1

        # --- Attitude thresholding ---
        # Using "positive_attitude" as a proxy for agent attitude (can be refined later)
        attitude = float(motivation.get("positive_attitude", 0))
        attitude_threshold = 0.5  # configurable

        if attitude >= attitude_threshold and amplified_motivators > average_demotivators:
            return True
        else:
            return False
        
    def opportunity_event(self):
        need_new_heating_system = (
            self.boiler_age is not None and self.boiler_age > self.replacement_age
        )

        if (need_new_heating_system or self.planning_major_renovation) and not self.district_heating_soon:
            return True
        return False
    
    def adoption_intention(self):
        if self.opportunity_event():
            # self.active = True
            self.intends_to_adopt = self.has_capability(self.capability_dict) and self.has_motivation(self.motivation_dict)
        else:
            # self.active = False
            self.intends_to_adopt = False
        return self.intends_to_adopt

    def adopt_heat_pump(self):
        if self.intends_to_adopt and not self.hp_owner:
            self.hp_owner = True
            self.is_new_hp_owner = True  
            self.boiler_age = None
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
        if not self.hp_owner and self.lack_of_info:
            neighbors = list(self.model.network.neighbors(self))
            has_hp_owner_neighbor = any(agent.hp_owner for agent in neighbors)
            # Social info spread
            if has_hp_owner_neighbor and self.random.random() < p_social_info:
                self.lack_of_info = False
            # External info
            elif self.random.random() < p_external_info:
                self.lack_of_info = False
    
    def update_lack_of_info(self, p_got_info=0.1, info_gain=0.1):
        if not self.hp_owner and self.lack_of_info > 0:
            if self.random.random() < p_got_info:
                self.lack_of_info = max(0.0, self.lack_of_info - info_gain)

        def step(self):
            self.age += 1

        # Update social influence
        self.update_descriptive_norm()
        self.update_lack_of_info()  

        # Agent cannot be active if annoyed by neighbor noise
        # if self.annoyance_noise_from_neighbor:
        #     self.active = False
        #     self.intends_to_adopt = False
        #     return

        if not self.hp_owner:
            # Boiler ages each step
            if self.boiler_age is None:
                self.boiler_age = 0
            self.boiler_age += 1

            # Check opportunity for heat pump adoption
            self.intends_to_adopt = self.adoption_intention()

            # Adopt heat pump if intention exists
            if self.intends_to_adopt:
                self.adopt_heat_pump()
                self.intends_to_adopt = False  

            # Boiler replacement logic if not HP owner
            if self.boiler_age is not None and self.boiler_age > self.replacement_age and not self.hp_owner:
                self.boiler_age = 0
                self.replacement_age = self.random.weibullvariate(self.weibull_scale, self.weibull_shape)
                self.active = False
                self.boiler_age = max(self.boiler_age, 0)  # Ensure non-negative