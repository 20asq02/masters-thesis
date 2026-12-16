import pandas as pd
from analiza import (
    wyznacz_szereg_czasowy,
    wyznacz_statystyki_opisowe,
    dynamika_zmian_ceny,
    wyznacz_korelacje,
    model_ekonometryczny,
    prognoza_ceny_ARIMA,
    wyznacz_korelacjepvalue,
)
from wykresy import (
    wykres_dynamiki_cen,
    boxplot,
    scatterplot,
    połączone_scatter,
    wykres_średnia_cena_1m2_mieszkań_w_czasie,
    histogram,
    połączone_histogramy,
    połączone_Q_Q,
    test_normalności_rozkładu,
    wykres_prognoza_ceny,
)
from sciezki import calculate_project_paths, create_directory
from sys import argv

DANE_DO_ANALIZY_FILENAME = "dane_magisterka.xlsx"

def main():
    paths = calculate_project_paths(argv[0])
    data_path = paths.data
    results_path = paths.results

    create_directory(data_path)
    create_directory(results_path)

    # pobranie danych
    magisterka_data_path = data_path / DANE_DO_ANALIZY_FILENAME
    dane_glowne = pd.read_excel(magisterka_data_path, sheet_name="data")

    # przygotowanie danych do analizy
    dane_glowne = wyznacz_szereg_czasowy(dane_glowne)
    # dane_glowne.to_excel(data_path / "szereg czasowy.xlsx")
    dane_glowne = dynamika_zmian_ceny(dane_glowne)

    # przygotowanie wykresu ceny 1m² mieszkań w czasie
    wykres_średnia_cena_1m2_mieszkań_w_czasie(
        results_path,
        dane_glowne,
        "Średnia cena za 1m² mieszkania na rynku pierwotnym",
    )

    # przygotowanie statystyk opisowych
    statystyki_opisowe = wyznacz_statystyki_opisowe(dane_glowne)
    statystyki_opisowe.to_excel(results_path / "statystyki_opisowe.xlsx")
    print(statystyki_opisowe)

    # przygotowanie wykresu dynamiki ceny
    wykres_dynamiki_cen(results_path, dane_glowne)

    # przygotowanie boxplota średniej ceny
    boxplot(
        results_path,
        dane_glowne,
        "Boxplot średnia cena za 1m² mieszkań na rynku pierwotnym",
    )

    # przygotowanie wykresów rozrzutu
    scatterplot(
        results_path,
        dane_glowne,
        "Wykres rozrzutu cena vs wynagrodzenie",
        "przeciętne wynagrodzenie miesięczne brutto",
    )
    scatterplot(
        results_path,
        dane_glowne,
        "Wykres rozrzutu cena vs mieszkania oddane",
        "liczba mieszkań oddanych do użytkowania przeznaczonych na sprzedaż lub wynajem",
    )
    scatterplot(
        results_path,
        dane_glowne,
        "Wykres rozrzutu cena vs inflacja (%)",
        "inflacja (%)",
    )
    połączone_scatter(results_path)

    # korelacja zmiennych z ceną za 1m² mieszkań
    korelacja = wyznacz_korelacje(dane_glowne)
    print(korelacja)

    korelacja2 = wyznacz_korelacjepvalue(dane_glowne)
    print(korelacja2)
    
    # testy rozkładu normalności przez histogram
    histogram(results_path, dane_glowne)
    połączone_histogramy(results_path)
    # p-value dla testu normalności rozkładu
    test_normalności_rozkładu(results_path, dane_glowne)
    połączone_Q_Q(results_path)

    print("\n", "model ekonometryczny i statystyki")
    model_ekonometryczny(dane_glowne, results_path)

    # autoarima
    prognoza_dane = prognoza_ceny_ARIMA(results_path, dane_glowne)
    wykres_prognoza_ceny(results_path, dane_glowne, prognoza_dane)


if __name__ == "__main__":
    main()
