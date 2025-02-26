# ABM Model for Heat Pump Adoption

This project implements an Agent-Based Model (ABM) to simulate the adoption of heat pumps in various urban environments. The model is designed to analyze the impact of different factors on household decisions regarding heat pump adoption over a specified time period.

## Project Structure

- **model/**: Contains the core components of the ABM.
  - `__init__.py`: Initializes the model package.
  - `model.py`: Defines the `ABMModel` class, which sets up the environment grid, initializes households, and manages simulation steps.
  - `agent.py`: Defines the `Household` class and its subclasses for heat pump owners and non-heat pump owners, including methods for recommendations and adoption probabilities.

- **batch_run/**: Contains scripts for running multiple simulations.
  - `__init__.py`: Initializes the batch_run package.
  - `batch_run.py`: Logic for executing the model over specified time steps and collecting results.

- **requirements.txt**: Lists the dependencies required for the project, including the Mesa library and other necessary packages.

## Setup Instructions

1. Clone the repository:
   ```
   git clone <repository-url>
   cd abm-model
   ```

2. Install the required packages:
   ```
   pip install -r requirements.txt
   ```

## Usage

To run the model, execute the `batch_run.py` script in the `batch_run` directory. This will initiate multiple simulations of the ABM model and collect the results for analysis.

## Model Overview

The model simulates a grid-based environment divided into areas with varying levels of urbanism. Households are placed in these areas based on density, and their characteristics are influenced by the urban environment. The model incorporates various factors affecting heat pump adoption, including household attributes, recommendations from neighbors, and external influences.

## License

This project is licensed under the MIT License. See the LICENSE file for more details.