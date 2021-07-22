"""
Function for generating grid files
@author: Paolo Fazzini
default output: trop.dat, out.nc
"""

# Anaconda env fix - begin
# Note: probably this fix is due to having installed these packages in a conda environment
import os
#os.environ['PROJ_LIB'] = '~/anaconda3/pkgs/proj4-5.2.0-he6710b0_1/share/proj/'
# Anaconda env fix - end

import netCDF4 as nc
import numpy as np
from mpl_toolkits.basemap import Basemap
import matplotlib.pyplot as plt
import pandas as pd
import pickle
from matplotlib import cm
from dateutil.parser import parse
from collections import OrderedDict
import datetime as dt

import time


# Define the wanted record
class TropRec(object):
    def __init__(self, t_vec=0, lat_mat=0, lon_mat=0, no2_mat=0, qav_mat=0):
        self.t_vec = t_vec
        self.lon_mat = lon_mat
        self.lat_mat = lat_mat
        self.no2_mat = no2_mat
        self.qav_mat = qav_mat


# Define the wanted grid: (lat0, lon0) gives the middle vertex of a 2-piecewise (lat1, lon1)<-(lat0, lon0)->(lat2, lon2)
class Grid(object):
    def __init__(self, lon0=0, lat0=0, lon1=0, lat1=0, lon2=0, num_rows=0, num_cols=0):
        self.num_cols = num_cols
        self.num_rows = num_rows
        self.P0 = (lon0, lat0)
        self.P1 = (lon1, lat1)
        if (lat1 - lat0) != 0:
            self.P2 = (lon2, ((lat1 - lat0) * lat0 - (lon1 - lon0) * (lon2 - lon0)) / (lat1 - lat0))
        else:
            self.P2 = (0, 0)
        delta_P1 = (self.P1[0] - self.P0[0], self.P1[1] - self.P0[1])
        delta_P2 = (self.P2[0] - self.P0[0], self.P2[1] - self.P0[1])

        self.base_lon_mat = [
            [
                delta_P1[0] * (col / num_cols) + delta_P2[0] * (row / num_rows) + self.P0[0]
                for col in range(0, num_cols)
            ]
            for row in range(0, num_rows)
        ]
        self.base_lat_mat = [
            [
                delta_P1[1] * (col / num_cols) + delta_P2[1] * (row / num_rows) + self.P0[1]
                for col in range(0, num_cols)
            ]
            for row in range(0, num_rows)
        ]


class RefPoint(object):
    def __init__(self, lon=0, lat=0, index_col=0, index_row=0, lon_step=0, lat_step=0):
        self.lon = lon
        self.lat = lat
        self.index_col = index_col
        self.index_row = index_row
        self.lon_step = lon_step
        self.lat_step = lat_step


def generate_grid_files\
                        (
                            init_d,
                            init_m,
                            init_y,
                            init_h,
                            end_d,
                            end_m,
                            end_y,
                            end_h,
                            input_path = "input",
                            output_file_1 = "trop.dat",
                            output_file_2 = "out.nc",
                            use_auto_grid = False,
                            debug_level = 0,
                            use_optimization = False
                        ):

    if debug_level > 0:
        start_time = time.time()
        print("Procedure started.")

    # ASSUMPTION #1: for each two files either all the pixels in one refer a previous time with respect to the other's, or vice-versa

    # Open file: if absent create one
    try:
        # Two things can go south: 1) opening the file for reading if it's not there 2) loading the dictionary if broken
        file_store = None
        file_store = open(input_path + '/' + output_file_1, 'r+b')
        trop_dict = pickle.load(file_store)
    except:
        # The following machinery (closing and reopening) is necessary as pickle.load(fine_in) appears to cause problems
        # when files are opened with 'w+b'
        if file_store is not None:
            file_store.close()
        # Re-open for writing
        file_store = open(input_path + '/' + output_file_1, 'w+b')
        trop_dict = {}


    # Set the grid of interest
    if use_auto_grid == True:
        main_grid = Grid()
    else:
        # The wanted vertex coordinates are specified in here
        main_grid = Grid(lon0=11, lat0=41, lon1=11, lat1=43, lon2=14, num_rows=8, num_cols=12)

        file_lons = open(input_path + '/lazio_grid_longitude.txt', 'r').readlines()
        grid_lons = [[float(item) for item in row.split()] for row in file_lons]

        file_lats = open(input_path + '/lazio_grid_latitude.txt', 'r').readlines()
        grid_lats = [[float(item) for item in row.split()] for row in file_lats]
        main_grid.base_lon_mat = grid_lons
        main_grid.base_lat_mat = grid_lats
        main_grid.num_rows = len(grid_lons)
        main_grid.num_cols = len(grid_lons[0])

    # Set the wanted timespan
    start_t = dt.datetime(init_y, init_m, init_d, init_h, 0, 0, tzinfo=dt.timezone.utc)
    end_t = dt.datetime(end_y, end_m, end_d, end_h, 0, 0, tzinfo=dt.timezone.utc)

    # Get list of .nc files and insert it into a dictionary
    change_flag = False
    for file in os.listdir(input_path):
        if file.endswith(".nc"):
            ds = nc.Dataset(input_path + '/' + file)
            key = parse(ds.variables['time_utc'][0])
            if key not in trop_dict:
                change_flag = True
                time_vec = ds.variables['time_utc']
                lat_mat, lon_mat = ds.variables['lat'], ds.variables['lon']
                no2_mat = ds.variables['no2_tc']#[0]
                qav_mat = ds.variables['qav']
                trop_dict[key] = TropRec(time_vec[:], lat_mat[:][:], lon_mat[:][:], no2_mat[:][:], qav_mat[:][:])
    if (change_flag):
        # Update the storage file if needed
        pickle.dump(trop_dict, file_store)
    file_store.close()



    trop_target_dict = {key: value for key, value in trop_dict.items() if key >= start_t and key <= end_t}
    trop_target_ordered_list = list(OrderedDict(sorted(trop_target_dict.items())).values())

    # Set Data on the main grid
    # ASSUMPTION #2 (used in optimization): the input grids are not "too different" from the main grid.

    num_timesteps = len(trop_target_ordered_list)


    ref_coord = RefPoint()

    # Look for not nan lat and lon values to find the respective steps
    found_lon_step = False
    found_lat_step = False

    # indices for lat and lot matrices are the same, so just enumerating lon_mat
    for (index_row, lon_row), lat_row in zip(enumerate(trop_target_ordered_list[0].lon_mat), trop_target_ordered_list[0].lat_mat):
        for (index_col, lon), lat in zip(enumerate(lon_row), lat_row):
            # 'lon' and 'lat' are the values at (index_row, index_col)
            if (
                    not np.isnan(lon) and
                    not index_col == len(lon_row) - 1 and
                    not np.isnan(lon_row[index_col + 1]) and
                    found_lon_step == False
                ):
                    found_lon_step = True
                    ref_coord.lon_step = abs(lon_row[index_col + 1] - lon)
            if (
                    not np.isnan(lat) and
                    not index_row == len(trop_target_ordered_list[0].lat_mat) - 1 and
                    not np.isnan(trop_target_ordered_list[0].lat_mat[index_row + 1][index_col]) and
                    found_lat_step == False
                ):
                    found_lat_step = True
                    ref_coord.lat_step = abs(trop_target_ordered_list[0].lat_mat[index_row + 1][index_col] - lat)




    # Save the built array in a file
    root_group_ds_nc = nc.Dataset(output_file_2, "w", format="NETCDF4")



    root_group_ds_nc.createDimension('ftime', num_timesteps)
    root_group_ds_nc.createDimension('flon', main_grid.num_cols)
    root_group_ds_nc.createDimension('flat', main_grid.num_rows)

    ftimes = root_group_ds_nc.createVariable('ftimes', 'S27', ('ftime', 'flat', 'flon',))
    flons = root_group_ds_nc.createVariable('flons', 'f4', ('ftime', 'flat', 'flon',))
    flats = root_group_ds_nc.createVariable('flats', 'f4', ('ftime', 'flat', 'flon',))
    fgrid_lons = root_group_ds_nc.createVariable('fgrid_lons', 'f4', ('ftime', 'flat', 'flon',))
    fgrid_lats = root_group_ds_nc.createVariable('fgrid_lats', 'f4', ('ftime', 'flat', 'flon',))
    fdlons = root_group_ds_nc.createVariable('fdlons', 'f4', ('ftime', 'flat', 'flon',))
    fdlats = root_group_ds_nc.createVariable('fdlats', 'f4', ('ftime', 'flat', 'flon',))
    fno2_values = root_group_ds_nc.createVariable('fno2_values', 'f4', ('ftime', 'flat', 'flon',))
    fqav_values = root_group_ds_nc.createVariable('fqav_values', 'f4', ('ftime', 'flat', 'flon',))

    times_arr = np.empty((num_timesteps,  main_grid.num_rows, main_grid.num_cols), dtype=np.str_)
    lons_arr = np.empty((num_timesteps,  main_grid.num_rows, main_grid.num_cols))
    lats_arr = np.empty((num_timesteps,  main_grid.num_rows, main_grid.num_cols))
    grid_lons_arr = np.empty((num_timesteps,  main_grid.num_rows, main_grid.num_cols))
    grid_lats_arr = np.empty((num_timesteps,  main_grid.num_rows, main_grid.num_cols))
    dlons_arr = np.empty((num_timesteps,  main_grid.num_rows, main_grid.num_cols))
    dlats_arr = np.empty((num_timesteps,  main_grid.num_rows, main_grid.num_cols))
    no2_value_arr = np.empty((num_timesteps,  main_grid.num_rows, main_grid.num_cols))
    qav_value_arr = np.empty((num_timesteps,  main_grid.num_rows, main_grid.num_cols))


    brute_force_value = 10000
    if (use_optimization):
        opt_neigh_dist = 2
    else:
        opt_neigh_dist = brute_force_value


    # a starting reference is good as any other
    ref_point_id = [0, 0]

    for itime_slice_val, time_slice_val in enumerate(trop_target_ordered_list):
        zone_limit_rows = brute_force_value  # Best first pixel found with brute force approach
        for (index_row_, lon_row_), lat_row_ in zip(enumerate(main_grid.base_lon_mat), main_grid.base_lat_mat):

            if zone_limit_rows != brute_force_value:
                zone_limit_rows = (opt_neigh_dist<<2)  # This instruction doesn't really matter if use_optimization=False

            zone_limit_cols = brute_force_value  # Here probably 5 is too much (it determines a neighborhood larger than the photo)
            for (index_col_, lon_), lat_ in zip(enumerate(lon_row_), lat_row_):
                if (not np.isnan(lon_)) and (not np.isnan(lat_)) :
                    min_square_dist = 1000000
                    min_dist_lon = 0
                    min_dist_lat = 0
                    min_dist_index_row = 0
                    min_dist_index_col = 0
                    min_dist_delta_lon = 0
                    min_dist_delta_lat = 0
                    for (index_row, lon_row), lat_row in zip(enumerate(time_slice_val.lon_mat), time_slice_val.lat_mat):
                        for (index_col, lon), lat in zip(enumerate(lon_row), lat_row):
                            if (not np.isnan(lon)) and (not np.isnan(lat)):

                                if (
                                        index_row >  ref_point_id[0] - zone_limit_rows and index_row <  ref_point_id[0] + zone_limit_rows and
                                        index_col >  ref_point_id[1] - zone_limit_cols and index_col <  ref_point_id[1] + zone_limit_cols
                                    ):

                                    square_dist = (lon - lon_)**2 + (lat - lat_)**2
                                    if square_dist < min_square_dist:
                                        min_square_dist = square_dist
                                        min_dist_lon = lon
                                        min_dist_lat = lat
                                        min_dist_index_row = index_row
                                        min_dist_index_col = index_col
                                        min_dist_delta_lon = lon - lon_
                                        min_dist_delta_lat = lat - lat_



                    times_arr[itime_slice_val][index_row_][index_col_] = time_slice_val.t_vec[min_dist_index_col]
                    lons_arr [itime_slice_val][index_row_][index_col_] = min_dist_lon
                    lats_arr [itime_slice_val][index_row_][index_col_] = min_dist_lat
                    grid_lons_arr [itime_slice_val][index_row_][index_col_] = lon_
                    grid_lats_arr [itime_slice_val][index_row_][index_col_] = lat_
                    dlons_arr[itime_slice_val][index_row_][index_col_] = min_dist_delta_lon
                    dlats_arr[itime_slice_val][index_row_][index_col_] = min_dist_delta_lat

                    # If the found pixel is too far just stick 'nan' into the fno2_values and fqav_values
                    if abs(min_dist_delta_lon) <= ref_coord.lon_step and abs(min_dist_delta_lat) <= ref_coord.lat_step:
                        no2_value_arr[itime_slice_val][index_row_][index_col_] = time_slice_val.no2_mat[min_dist_index_row][min_dist_index_col]
                        qav_value_arr[itime_slice_val][index_row_][index_col_] = time_slice_val.qav_mat[min_dist_index_row][min_dist_index_col]
                    else:
                        no2_value_arr[itime_slice_val][index_row_][index_col_] = np.nan
                        qav_value_arr[itime_slice_val][index_row_][index_col_] = np.nan

                    # Re-set the reference point (for the way it gets used, it doesn't matter if it's a float)
                    ref_point_id[0] = min_dist_index_row
                    ref_point_id[1] = min_dist_index_col

                    # After storing the first result lower zone_limit_... (ASSUMPTION #2)
                    zone_limit_rows = opt_neigh_dist
                    zone_limit_cols = opt_neigh_dist
                else:
                    times_arr[itime_slice_val][index_row_][index_col_] = ""
                    lons_arr [itime_slice_val][index_row_][index_col_] = np.nan
                    lats_arr [itime_slice_val][index_row_][index_col_] = np.nan
                    grid_lons_arr [itime_slice_val][index_row_][index_col_] = np.nan
                    grid_lats_arr [itime_slice_val][index_row_][index_col_] = np.nan
                    dlons_arr[itime_slice_val][index_row_][index_col_] = np.nan
                    dlats_arr[itime_slice_val][index_row_][index_col_] = np.nan
                    no2_value_arr[itime_slice_val][index_row_][index_col_] = np.nan
                    qav_value_arr[itime_slice_val][index_row_][index_col_] = np.nan


    ftimes[:] = times_arr
    flons[:] = lons_arr
    flats[:] = lats_arr
    fgrid_lons[:] = grid_lons_arr
    fgrid_lats[:] = grid_lats_arr
    fdlons[:] = dlons_arr
    fdlats[:] = dlats_arr
    fno2_values[:] = no2_value_arr
    fqav_values[:] = qav_value_arr

    # Close and save the file
    root_group_ds_nc.close()
    if debug_level > 0:
        print("Procedure ended.")
        print ("The procedure took ", time.time() - start_time, " seconds.")


