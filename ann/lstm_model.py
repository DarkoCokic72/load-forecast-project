import keras.optimizers
from keras import Input
from keras.layers import Dense, LSTM
from keras.models import Sequential
from keras.models import load_model

import numpy as np

model_name = 'lstm_load_predictor.keras'

class LSTMModel:

    def get_model(self, number_of_inputs):

        model = Sequential([
            Input(shape=(number_of_inputs, 1)),
            LSTM(128, return_sequences=True),
            Dense(1)
        ])

        return model

    def get_model_from_path(self, path):
        return load_model(path)

    def compile_and_fit_model(self, train_x, train_y, save_model=False):
        print("NaN u train_x:", np.isnan(train_x).any())
        print("NaN u train_y:", np.isnan(train_y).any())
        print("Inf u train_x:", np.isinf(train_x).any())
        print("Inf u train_y:", np.isinf(train_y).any())

        self.model = self.get_model(train_x.shape[1])
        self.model.compile(
            loss='mse',
            optimizer=keras.optimizers.Adam(learning_rate=0.0001)
        )

        self.train_x = train_x
        self.model.fit(
            train_x, train_y,
            epochs=50,
            batch_size=16,
            verbose=1,
            shuffle=False
        )

        if save_model:
            self.save_new_model(model_name)

    def save_new_model(self, new_model_name):
        self.model.save(new_model_name)

    def get_predict(self, test_x):
        train_predict = self.model.predict(self.train_x)
        test_predict = self.model.predict(test_x)
        return train_predict, test_predict

