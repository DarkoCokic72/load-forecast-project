import pandas as pd
import numpy as np

from database.repository import read_all_from_db


def remove_duplicates(df: pd.DataFrame):
    return df.drop_duplicates(subset=["datetime"])

def remove_columns(df: pd.DataFrame):
    columns_to_remove = [
        'solarradiation',
        'solarenergy',
        'windgust',
        'visibility',
        'preciptype',
        'precipprob',
        'severerisk',
        'uvindex',
        'Time Stamp',
        'conditions',
        # 'snow',
        # 'snowdepth',
        # 'precip',
    ]

    return df.drop(columns=columns_to_remove, axis=1)


def clear_noise(df:pd.DataFrame):
    df = clear_noise_from_temp(df)
    df = clear_noise_from_wind(df)
    df = clear_noise_from_humidity(df)

    return df

def clear_noise_from_temp(df: pd.DataFrame):
    min_temp = -30.2
    max_temp = 56.7

    df.loc[((df["temp"] > max_temp) | (df["temp"] < min_temp)), "temp"] = np.nan
    return df

def clear_noise_from_humidity(df: pd.DataFrame):
    min_humidity = 0
    max_humidity = 100

    df.loc[((df["humidity"] > max_humidity) | (df["humidity"] < min_humidity)), "humidity"] = np.nan
    return df

def clear_noise_from_wind(df: pd.DataFrame):
    min_windspeed = 0

    selector = df["windspeed"] < min_windspeed

    df.loc[selector, "windspeed"] = 0

    return df

def interpolate_data(df: pd.DataFrame):
    df = interpolate_with_nearest_neighbors(df)
    df = interpolate_with_linear_method(df)
    return df

def interpolate_with_nearest_neighbors(df: pd.DataFrame):
    columns_to_interpolate = [
        'temp',
        'windspeed',
        'winddir',
        'feelslike',
        'snow',
        'snowdepth'
    ]

    for col in columns_to_interpolate:
        col_data = df[col]
        col_data = col_data.interpolate(
            method='nearest',
            limit_direction='both'
        )
        df.loc[:, col] = col_data
    return df

def interpolate_with_linear_method(df: pd.DataFrame):
    columns_to_interpolate = [
        'sealevelpressure',
        'cloudcover',
        'humidity',
        'dew',
        'Load',
        'precip'
    ]

    for col in columns_to_interpolate:
        col_data = df[col]
        col_data = col_data.interpolate(
            method='linear',
            limit_direction='both'
        )
        df.loc[:, col] = col_data
    return df

def add_time_periodicity(df: pd.DataFrame):
    dates = df['datetime']
    hours = np.array([x.hour for x in dates])

    hours_in_day = 24
    df['hoursin'] = np.sin(hours * 2 * np.pi / hours_in_day)
    df['hourcos'] = np.cos(hours * 2 * np.pi / hours_in_day)

    days = np.array([x.day_of_year for x in dates])
    hours_in_year = 365.25 * hours_in_day

    df['yearhoursin'] = np.sin(days * 2 * np.pi / hours_in_year)
    df['yearhourcos'] = np.cos(days * 2 * np.pi / hours_in_year)

    return df

def reorder_columns(df: pd.DataFrame):
    columns = df.columns
    columns =columns.to_list()
    load_str = ''
    for i, col in enumerate(columns):
        if col == 'Load':
            load_str = columns.pop(i)
            break
    columns.append(load_str)
    return df[columns]

def add_missing_periods(df: pd.DataFrame):
    full_range = pd.date_range(
        start=df["datetime"].min(),
        end=df["datetime"].max(),
        freq="h",
    )

    df_complete = (
        df.set_index("datetime")
        .reindex(full_range)
        .rename_axis("datetime")
        .reset_index()
    )
    return df_complete
    pass

def clean_data():
    df = read_all_from_db()
    df = remove_duplicates(df)
    df = add_missing_periods(df)
    df = remove_columns(df)
    df = clear_noise(df)
    df = interpolate_data(df)
    df = add_time_periodicity(df)
    df = reorder_columns(df)
    df.drop(columns=['datetime'], axis=1, inplace=True)
    return df

if __name__ == '__main__':
    df_to_train = clean_data()
    pass