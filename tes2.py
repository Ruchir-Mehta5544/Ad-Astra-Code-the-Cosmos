import numpy as np
import matplotlib.pyplot as plt

# Set up the path to find custom modules
import sys
import os
import pprint # Using PrettyPrint to make the output readable

# Get the absolute path to the directory containing the modules
module_path = os.path.abspath('c:\\Users\\tulik\\OneDrive\\Documents\\ClubWork\\AdAstra\\StellarEvolutionSim')
if module_path not in sys.path:
    sys.path.insert(0, module_path)

# --- THIS IS THE NEW, CLEANER WAY ---

# 1. Import the new API-style functions from your "engine"
from finalFinal import load_star_data, get_star_data

# 2. Define your data location
EXAMPLE_DIR = "C:/Users/tulik/OneDrive/Documents/ClubWork/AdAstra/StellarEvolutionSim/single_11Msun/LOGS/"

# 3. Load the data object ONCE
#    (In a web API, you would do this when the server starts)
try:
    m11 = load_star_data(EXAMPLE_DIR)

    # 4. Define the time range you want
    time_range_to_get = (0, 10, 2) # Get indices 0, 2, 4, 6, 8, 10

    # 5. Call the main function to get all processed data
    #    (In a web API, this is what you'd call when the JS frontend asks for data)
    print(f"\nRequesting data for time range: {time_range_to_get}...")
    all_star_data = get_star_data(m11, time_ind=time_range_to_get)

    # 6. Print the JSON-friendly result
    print("\n--- Processed Data Received ---")
    pprint.pprint(all_star_data)

    # You can also test with a single index
    print("\nRequesting data for single index: 0...")
    single_star_data = get_star_data(m11, time_ind=0)
    print("\n--- Processed Data Received ---")
    pprint.pprint(single_star_data)


except FileNotFoundError as e:
    print(f"Error: {e}")
    print("Please make sure EXAMPLE_DIR is set correctly.")