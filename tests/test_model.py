import numpy as np

from src.models import LastValueBaseline, LinearTrendModel, RidgeTrendModel, time_ordered_split


def test_last_value_baseline():
    model = LastValueBaseline()
    model.fit(np.array([2020, 2021, 2022]), np.array([55.0, 56.0, 57.0]))

    assert model.predict(np.array([2023])) == 57.0


def test_trend_models_fit_and_predict():
    years = np.array([2018, 2019, 2020, 2021, 2022])
    values = np.array([55.0, 56.0, 57.0, 58.0, 59.0])

    for model in (LinearTrendModel(), RidgeTrendModel(alpha=1.0)):
        model.fit(years, values)
        prediction = float(model.predict(np.array([2023]))[0])
        assert 58.0 <= prediction <= 61.0


def test_time_ordered_split_does_not_leak_future_rows():
    years = np.array([2018, 2019, 2020, 2021, 2022])
    values = np.array([55.0, 56.0, 57.0, 58.0, 59.0])

    train_x, test_x, train_y, test_y = time_ordered_split(years, values, test_size=0.2)

    assert train_x.tolist() == [2018, 2019, 2020, 2021]
    assert test_x.tolist() == [2022]
    assert train_y.tolist() == [55.0, 56.0, 57.0, 58.0]
    assert test_y.tolist() == [59.0]
