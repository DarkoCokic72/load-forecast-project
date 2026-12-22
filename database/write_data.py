import json
from pydoc import resolve

from sqlalchemy import create_engine

import pandas as pd
import os

from pathlib import Path

folder = Path(__file__).resolve().parent
with open(os.path.join(folder, '../../config/db_config.json')) as f:
    conf = json.load(f)

conn_string = f'postgresql+psycopg2://{conf["username"]}:{conf["password"]}@{conf["host"]}:{conf["port"]}/{conf["database"]}'
engine = create_engine(conn_string)

weather_table = 'weather_table'
load_table = 'load_table'


def read_df(path):
    return pd.read_csv(path)


def read_all_weather_df() -> pd.DataFrame:
    paths = [
        '../../Training/Weather Data/weather_2018.csv',
        '../../Training/Weather Data/weather_2019.csv',
        '../../Training/Weather Data/weather_2020.csv',
        '../../Training/Weather Data/weather_2021.csv',
    ]

    dataframes = []
    for p in paths:
        resolved_path = os.path.join(folder, p)
        df = read_df(resolved_path)
        dataframes.append(df)

    df = pd.DataFrame()

    for i, dataframe in enumerate(dataframes):
        df = pd.concat([df, dataframe])

    return df


def write_all_weather_df_to_db():
    weather_df = read_all_weather_df()
    weather_df.to_sql(weather_table, engine, if_exists='replace', index=False)

def read_all_load_df(verbose: bool = False) -> pd.DataFrame:
    path = "../../Training/Load Data"
    resolved_path = os.path.join(folder, path)
    # resolved_path = os.path.realpath(resolved_path)
    load_files = os.listdir(resolved_path)

    load_df = pd.DataFrame()

    for i, p in enumerate(load_files):
        new_df_path = os.path.join(resolved_path, p)
        if verbose:
            print(new_df_path)
        new_df =  read_df(new_df_path)
        load_df = pd.concat([load_df, new_df])

    return load_df

def write_all_load_df_to_db():
    load_df = read_all_load_df(verbose=True)
    load_df.to_sql(load_table, engine, if_exists='replace', index=False)
    pass

if __name__ == '__main__':
    # df = read_all_load_df(verbose=True)
    # write_all_weather_df_to_db()
    # write_all_load_df_to_db()
    read_all_load_df()
    pass
# df_test = read_df('../../Training/Weather Data/weather_2018.csv')
# df_test.to_sql(weather_table, engine, if_exists='replace', index=False)
