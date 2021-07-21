"""
Function for visualizing the grid data
@authors: Paolo Fazzini, Cristiana Bassani
"""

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


def visualize_grid(time_slice = 0, output_file = "out.nc"):

    # Load
    root_group_ds_nc = nc.Dataset(output_file, "r", format="NETCDF4")
    lons_, lats_ = root_group_ds_nc.variables['flons'], root_group_ds_nc.variables['flats']
    grid_lons_, grid_lats_ = root_group_ds_nc.variables['fgrid_lons'], root_group_ds_nc.variables['fgrid_lats']
    no2_values_, qav_values_ = root_group_ds_nc.variables['fno2_values'], root_group_ds_nc.variables['fqav_values']
    lons, lats, grid_lons, grid_lats, no2_values, qav_values = lons_[:], lats_[:], grid_lons_[:], grid_lats_[:], no2_values_[:], qav_values_[:]

    lons_slice = lons[time_slice,:]
    lats_slice = lats[time_slice,:]
    grid_lons_slice = grid_lons[time_slice,:]
    grid_lats_slice = grid_lats[time_slice,:]
    no2_values_slice = no2_values[time_slice,:]
    qav_values_slice = qav_values[time_slice,:]

    '''
    # Show
    #map_title = no2_values_.long_name
    #map_label = str(no2_values_.unit)
    map_title = "QAV"
    map_label = "Graph" 
    minlat_tropex,maxlat_tropex = 40.0,44.0 #coord: 10.0835,40.1014,14.9165,43.6986
    minlon_tropex,maxlon_tropex = 10.0,15.0 #coord: 10.0835,40.1014,14.9165,43.6986
    m = Basemap(projection='cyl',llcrnrlon=minlon_tropex,llcrnrlat=minlat_tropex,urcrnrlon=maxlon_tropex,urcrnrlat=maxlat_tropex,resolution='i')
    m.drawcoastlines(linewidth=0.5) 
    m.drawstates()
    m.drawcountries()
    m.drawrivers(color='black') #color='blue')
    m.drawparallels(np.arange(10,60,1),labels=[True,False,False,False])
    m.drawmeridians(np.arange(5,50,1),labels=[0,0,0,1])
    #m.fillcontinents(color="#FFDDCC", lake_color='#DDEEFF',alpha=0.3)
    #m.drawmapboundary(fill_color="#DDEEFF")
    #m.arcgisimage(service='World_Shaded_Relief', xpixels=1000, verbose=True)
    cs=m.pcolor(lons_slice,lats_slice,qav_values_slice, cmap=cm.coolwarm, vmin=np.nanmin(qav_values_slice), vmax=np.nanmax(qav_values_slice), alpha=0.5) #,cmap=my_cmap,vmin=vmin1,vmax=vmax1) #,cmap=cm.coolwarm
    #levels = np.arange(np.nanmin(vcd_val),np.nanmax(vcd_val),(np.nanmax(vcd_val)-np.nanmin(vcd_val))/5.0)  #-1, 2.1, 0.2)
    cbar=m.colorbar(cs,location='right',pad=0.2,format='%.0e')#,ticks=levels)
    cbar.set_label(map_label)
    #plt.title(map_title)
    plt.title('{0}\n {1}'.format("Data ", map_title))
    #pngfile = '{0}.png'.format(fn[:-3])
    #plt.savefig(pngfile, dpi = 300, bbox_inches='tight') #plt.tight_layout()
    plt.show()
    '''


    map_title = "NO2"
    map_label = "Grid Lons and Lats"
    minlat_tropex,maxlat_tropex = 40.0,44.0 #coord: 10.0835,40.1014,14.9165,43.6986
    minlon_tropex,maxlon_tropex = 10.0,15.0 #coord: 10.0835,40.1014,14.9165,43.6986
    m = Basemap(projection='cyl',llcrnrlon=minlon_tropex,llcrnrlat=minlat_tropex,urcrnrlon=maxlon_tropex,urcrnrlat=maxlat_tropex,resolution='i')
    m.drawcoastlines(linewidth=0.5)
    m.drawstates()
    m.drawcountries()
    m.drawrivers(color='black') #color='blue')
    m.drawparallels(np.arange(10,60,1),labels=[True,False,False,False])
    m.drawmeridians(np.arange(5,50,1),labels=[0,0,0,1])
    cs=m.pcolor(grid_lons_slice,grid_lats_slice,no2_values_slice, cmap=cm.coolwarm, vmin=np.nanmin(no2_values_slice), vmax=np.nanmax(no2_values_slice), alpha=0.5) #,cmap=my_cmap,vmin=vmin1,vmax=vmax1) #,cmap=cm.coolwarm
    cbar=m.colorbar(cs,location='right',pad=0.2,format='%.0e')#,ticks=levels)
    cbar.set_label(map_label)
    #plt.title(map_title)
    plt.title('{0}\n {1}'.format(map_label, map_title))
    #pngfile = '{0}.png'.format(fn[:-3])
    #plt.savefig(pngfile, dpi = 300, bbox_inches='tight') #plt.tight_layout()
    plt.show()

    '''
    map_title = "NO2"
    map_label = "Approximated Lons and Lats" 
    minlat_tropex,maxlat_tropex = 40.0,44.0 #coord: 10.0835,40.1014,14.9165,43.6986
    minlon_tropex,maxlon_tropex = 10.0,15.0 #coord: 10.0835,40.1014,14.9165,43.6986
    m = Basemap(projection='cyl',llcrnrlon=minlon_tropex,llcrnrlat=minlat_tropex,urcrnrlon=maxlon_tropex,urcrnrlat=maxlat_tropex,resolution='i')
    m.drawcoastlines(linewidth=0.5) 
    m.drawstates()
    m.drawcountries()
    m.drawrivers(color='black') #color='blue')
    m.drawparallels(np.arange(10,60,1),labels=[True,False,False,False])
    m.drawmeridians(np.arange(5,50,1),labels=[0,0,0,1])
    cs=m.pcolor(lons_slice,lats_slice,no2_values_slice, cmap=cm.coolwarm, vmin=np.nanmin(no2_values_slice), vmax=np.nanmax(no2_values_slice), alpha=0.5) #,cmap=my_cmap,vmin=vmin1,vmax=vmax1) #,cmap=cm.coolwarm
    cbar=m.colorbar(cs,location='right',pad=0.2,format='%.0e')#,ticks=levels)
    cbar.set_label(map_label)
    #plt.title(map_title)
    plt.title('{0}\n {1}'.format(map_label, map_title))
    #pngfile = '{0}.png'.format(fn[:-3])
    #plt.savefig(pngfile, dpi = 300, bbox_inches='tight') #plt.tight_layout()
    plt.show()
    '''