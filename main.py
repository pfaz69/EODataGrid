"""
Main Function for generating grid files
@author: Paolo Fazzini
"""


from generate_grid_data import *
from show_data import *

# init_d: initial day
# init_m: etc...
generate_grid_files(init_d = 1, init_m = 1, init_y = 2016, init_h = 0, end_d = 31, end_m = 12, end_y = 2029, end_h = 0, debug_level = 1, use_optimization = True)

# The maximum number of time slices equals the number of available file in the time window of interest
visualize_grid(time_slice = 0)
visualize_grid(time_slice = 1)
visualize_grid(time_slice = 2)