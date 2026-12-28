from operator import invert

import pandas as pd
from data_cleaning.clean_data import clean_data

from sklearn.preprocessing import MinMaxScaler
import numpy as np
class Preparer:
    def __init__(self, df: pd.DataFrame, test_split_ratio: float):
        self.dataset = df.values
        self.dataset = self.dataset.astype(np.float32)
        self.columns = list(df.columns)
        self.number_of_columns = df.columns.__len__()
        self.predictor_column = self.number_of_columns - 1
        self.test_split_ratio = test_split_ratio
        self.scaler = MinMaxScaler(feature_range=(0, 1))

    def prepare_for_training(self):

        train_idx = int(self.test_split_ratio * len(self.dataset))

        train = self.dataset[:train_idx, :]
        test = self.dataset[train_idx:, :]

        train = self.scaler.fit_transform(train)
        test = self.scaler.transform(test)

        train_X, train_y = self.create_input_and_output_data(train)
        test_X, test_y = self.create_input_and_output_data(test)


        self.train_X = train_X
        self.test_X = test_X
        self.train_y = train_y
        self.test_y = test_y

        return train_X.copy(),test_X.copy(), train_y.copy(), test_y.copy()

    def create_input_and_output_data(self, data):
        X = data[:, :self.predictor_column]
        y = data[:, self.predictor_column]

        return X, y

    def inverse_transform(self, train_predicted, test_predicted):
        train_predicted = np.reshape(train_predicted, (-1, 1))
        test_predicted = np.reshape(test_predicted, (-1, 1))
        train_y = np.reshape(self.train_y, (-1, 1))
        test_y = np.reshape(self.test_y, (-1, 1))

        train_x_and_predicted = np.concatenate((self.train_X, train_predicted), axis=1)
        test_x_and_predicted = np.concatenate((self.test_X, test_predicted), axis=1)
        train_x_and_y = np.concatenate((self.train_X, train_y), axis=1)
        test_x_and_y = np.concatenate((self.test_X, test_y), axis=1)

        train_x_and_predicted = self.scaler.inverse_transform(train_x_and_predicted)
        test_x_and_predicted = self.scaler.inverse_transform(test_x_and_predicted)
        train_x_and_y = self.scaler.inverse_transform(train_x_and_y)
        test_x_and_y = self.scaler.inverse_transform(test_x_and_y)

        train_predicted = train_x_and_predicted[:, self.predictor_column]
        test_predicted =test_x_and_predicted[:, self.predictor_column]
        train_y = train_x_and_y[:, self.predictor_column]
        test_y = test_x_and_y[:, self.predictor_column]

        return  train_predicted, test_predicted, train_y, test_y
        pass

if __name__ == '__main__':
    df = clean_data()
    preparer = Preparer(df, 0.8)
    train_X, test_X, train_y, test_y = preparer.prepare_for_training()
    pass