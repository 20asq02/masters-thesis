import pandas as pd
from pathlib import Path
import numpy as np
from sciezki import create_directory
import statsmodels.api as sm
from statsmodels.stats.outliers_influence import variance_inflation_factor
from statsmodels.stats.stattools import durbin_watson
from statsmodels.stats.diagnostic import het_breuschpagan
from statsmodels.tsa.stattools import adfuller
from pmdarima.arima import auto_arima
from scipy.stats import spearmanr



def wyznacz_szereg_czasowy(data: pd.DataFrame):
    data = data.copy()

    data["data"] = data["rok"].astype(str) + " Q" + data["kwartał"].astype(str)
    data.set_index("data")
    data.sort_index()

    return data


def wyznacz_statystyki_opisowe(data: pd.DataFrame):
    statystyki = data.drop(columns=["kwartał", "rok"]).describe().T
    statystyki = statystyki.round(2)
    statystyki["CV%"] = (statystyki["std"] / statystyki["mean"]) * 100
    pd.set_option("display.max_rows", None)
    pd.set_option("display.max_columns", None)
    pd.set_option("display.width", None)
    pd.options.display.float_format = lambda x: f"{x:,.2f}".replace(",", "")
    return statystyki


def dynamika_zmian_ceny(data: pd.DataFrame):
    data = data.copy()

    # wzór = ((obecna - poprzednia) / poprzednia) ---> procentowa zmiana w stosunku do poprzedniego okresu
    data["dynamika_ceny (%)"] = (
        data["średnia cena za 1m2 mieszkania na rynku pierwotnym"].pct_change() * 100
    )

    return data


def wyznacz_korelacje(data: pd.DataFrame) -> pd.Series:
    korelacja = data.corr(numeric_only=True, method="spearman")[
        "średnia cena za 1m2 mieszkania na rynku pierwotnym"
    ].drop(["rok", "kwartał", "dynamika_ceny (%)"])

    return korelacja.sort_values(ascending=False)

def wyznacz_korelacjepvalue(data: pd.DataFrame) -> pd.DataFrame:
    zmienna = "średnia cena za 1m2 mieszkania na rynku pierwotnym"

    wyniki = {}

    for kolumna in data.select_dtypes(include="number").columns:
        rho, p = spearmanr(data[zmienna], data[kolumna])
        wyniki[kolumna] = {
            "korelacja": rho,
            "p-value": p,
        }

    wyniki = (
        pd.DataFrame.from_dict(wyniki, orient="index")
        .drop(["rok", "kwartał", "dynamika_ceny (%)", zmienna])
        .sort_values("korelacja", ascending=False)
    )

    return wyniki


def model_ekonometryczny(data: pd.DataFrame, output_dir: Path):
    data = data.copy()
    data["lag_mieszkania_oddane"] = data[
        "liczba mieszkań oddanych do użytkowania przeznaczonych na sprzedaż lub wynajem"
    ].shift(1)
    data = data.dropna()

    y = data["średnia cena za 1m2 mieszkania na rynku pierwotnym"]
    log_y = np.log(y)

    X = data.drop(
        columns=[
            "średnia cena za 1m2 mieszkania na rynku pierwotnym",
            "data",
            "rok",
            "kwartał",
            "dynamika_ceny (%)",
            "bezrobocie rejestrowane",
            "liczba mieszkań oddanych do użytkowania przeznaczonych na sprzedaż lub wynajem",
            "liczba mieszkań, których budowę rozpoczęto",
            "liczba sprzedanych mieszkań na rynku pierwotnym",
            "PKB",
        ]
    )

    log_kolumny_x = [
        "lag_mieszkania_oddane",
        "średni koszt budowy 1m2 mieszkania oddanego do użytkowania",
        "przeciętne wynagrodzenie miesięczne brutto",
    ]
    X[log_kolumny_x] = np.log(X[log_kolumny_x])
    X = X.astype(float)

    X_sm = sm.add_constant(X)

    model = sm.OLS(log_y, X_sm).fit()

    print("\nPODSUMOWANIE MODELU\n")
    print(model.summary())

    print("\nVIF\n")

    vif_data = pd.DataFrame()
    vif_data["zmienna"] = X_sm.columns
    vif_data["VIF"] = [
        variance_inflation_factor(X_sm.values, i) for i in range(X_sm.shape[1])
    ]
    print(vif_data)

    macierz_korelacji = X.corr(method="pearson")

    print("\nMacierz współliniowości\n")
    print(macierz_korelacji)

    print("\nDURBIN-WATSONn")
    dw = durbin_watson(model.resid)
    print("Durbin-Watson:", dw)

    # interpretacja
    if dw < 1.5:
        print("Możliwa dodatnia autokorelacja reszt")
    elif dw > 2.5:
        print("Możliwa ujemna autokorelacja reszt")
    else:
        print("Brak silnej autokorelacji reszt")

    reszty = model.resid

    print("\n", "ADF dla reszt modelu OLS")
    wynik = adfuller(reszty)

    print("ADF statistic:", wynik[0])
    print("p-value:", wynik[1])
    print("lags used:", wynik[2])
    print("n observations:", wynik[3])
    print("critical values:", wynik[4])

    print("\nBREUSCH-PAGAN\n")
    bp_test = het_breuschpagan(model.resid, X_sm)
    bp_labels = ["LM Statistic", "LM-Test p-value", "F-Statistic", "F-Test p-value"]
    bp_results = pd.DataFrame({"statystyka": bp_labels, "wartość": bp_test})
    print(bp_results)

    # interpretacja
    if bp_test[1] < 0.05:
        print("\nWykryto heteroskedastyczność")
    else:
        print("\nBrak podstaw do odrzucenia homoskedastyczności")

    # stworzenie folderu output_dir, jeśli nie istnieje
    create_directory(output_dir)
    # utworzenie ścieżki, pod którą zostanie zapisany wykres
    path = output_dir / "dane_po_transformacji_bazowy.xlsx"
    # zapis do excela
    df_export = X.copy()
    df_export["data"] = data["data"].values
    df_export["y_log"] = log_y.values

    # uporządkowanie kolumn
    df_export = df_export[
        ["data"] + [col for col in df_export.columns if col != "data"]
    ]
    df_export.to_excel(path, index=False)
    print(f"\nZapisano dane do: {path}")
    print(df_export)


def prognoza_ceny_ARIMA(output_dir: Path, data: pd.DataFrame):
    dane = data.copy()
    wartości = "średnia cena za 1m2 mieszkania na rynku pierwotnym"
    dane["data"] = dane["data"].str.replace(" ", "", regex=False)

    # konwersja na indeks kwartalny
    dane["data"] = pd.PeriodIndex(dane["data"], freq="Q").to_timestamp()

    # ustawienie indeksu czasowego
    dane.set_index("data", inplace=True)

    y = dane[wartości]

    # model autoARIMA
    model = auto_arima(
        y, seasonal=True, m=4, stepwise=True, information_criterion="aic", trace=True
    )
    prognoza = model.predict(n_periods=4)
    następny_kwartał = y.index[-1] + pd.DateOffset(months=3)
    przyszłe_kwartały = pd.period_range(start=następny_kwartał, periods=4, freq="Q")
    prognoza_df = pd.DataFrame({wartości: prognoza.values}, index=przyszłe_kwartały)

    pełne_dane = pd.concat([dane, prognoza_df])

    pełne_dane = pełne_dane.reset_index()

    pełne_dane.rename(columns={"index": "data"}, inplace=True)

    pełne_dane["data"] = pełne_dane["data"].astype(str)

    # zapis do excel
    path = output_dir / "dane_prognoza.xlsx"
    pełne_dane.to_excel(path, index=False)

    print(f"\nZapisano dane do: {path}")
    print("\nPrognoza:\n")
    print(prognoza_df)

    print(model.summary())

    return pełne_dane
