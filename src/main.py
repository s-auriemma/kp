import pickle
import matplotlib.pyplot as plt
import os

import pandas as pd

import kp_data_plotting as kpplt
import kp_data_processing as kp

if __name__ == '__main__':
    # Define start and end dates to cut down on data:
    start_time = pd.to_datetime('2019-04-01')
    end_time = pd.to_datetime('2019-09-30')


    # Load kp data:
    csv_file_location = 'C:/Users/sarah.auriemma/Desktop/Data_new/kp_2019.txt'
    dfkp = kp.readKpData(csv_file_location)
    dfkp['Time'] = pd.to_datetime(dfkp['Time'])

    # Apply date filter to kp:
    filtered_kp_data = dfkp[(dfkp['Time'] >= start_time) & (dfkp['Time'] <= end_time)]
    # Plot Kp over time:
    kpplt.plotKpData(filtered_kp_data)

    # Print avg kp value for this time plot:
    average_kp = filtered_kp_data['Kp'].mean()
    print(f"The average Kp value for the specified time period is: {average_kp}")

    # Load subtr data:
    pickle_dir = 'Z:/Data/sos-04-goes-04/g17/subtr_pickles/'
    datetime_list = []
    subtr_list = []

    # Filter the subtraction data
    for filename in os.listdir(pickle_dir):
        if filename.endswith('.pickle'):
            file_path = os.path.join(pickle_dir, filename)
            datetime, subtr = kpplt.load_subtr_data(file_path)
            datetime_filtered = [dt for dt in datetime if start_time <= dt <= end_time]
            subtr_filtered = subtr[:len(datetime_filtered)]
            datetime_list.extend(datetime_filtered)
            subtr_list.extend(subtr_filtered)
        # Create and apply the Kp mask
    kp_mask = kp.createkpMask(filtered_kp_data, datetime_list)
    filtered_subtr_list = kp.set_subtr_to_nan_where_kp_over(subtr_list,
                                                            kp_mask)
    filtered_datetime_list = kp.set_subtr_to_nan_where_kp_over(datetime_list,
                                                               kp_mask)

    # Calculate standard deviation hourly and daily:
    hour_stddev_filtered = kp.calc_hourly_stddev(filtered_datetime_list,
                                                 filtered_subtr_list)
    daily_stddev_filtered = kp.calc_daily_stddev(filtered_datetime_list,
                                                 filtered_subtr_list)

    # Prepare data for plotting
    filtered_dict = {
        'datetime': pd.to_datetime(filtered_datetime_list),
        'subtraction': filtered_subtr_list,
        'std_dev_1hour': hour_stddev_filtered,
        'std_dev_daily': daily_stddev_filtered,
        'kp': filtered_kp_data['Kp']
    }

    # Plot filtered subtraction data and Kp values
    kpplt.plot_subtr_and_kp(filtered_dict)

    # Calculate standard deviation hourly and daily without the Kp filter
    hour_stddev_before = kp.calc_hourly_stddev(datetime_list, subtr_list)
    daily_stddev_before = kp.calc_daily_stddev(datetime_list, subtr_list)

    # Calculate mean standard deviation before and after applying the mask
    mean_hourly_stddev_before = kp.mean_std_dev(hour_stddev_before)
    mean_daily_stddev_before = kp.mean_std_dev(daily_stddev_before)

    mean_hourly_stddev_after = kp.mean_std_dev(hour_stddev_filtered)
    mean_daily_stddev_after = kp.mean_std_dev(daily_stddev_filtered)

    # Output the mean standard deviations
    print(f'Mean hourly stddev before 2kp filter {mean_hourly_stddev_before}')
    print(f'Mean daily stddev before 2kp filter {mean_daily_stddev_before}')

    print(f'Mean hourly stddev after 2kp filter {mean_hourly_stddev_after}')
    print(f'Mean daily stddev after 2kp filter {mean_daily_stddev_after}')

