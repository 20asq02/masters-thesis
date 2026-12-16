from pathlib import Path
import pandas as pd
from analiza import (
    wyznacz_szereg_czasowy,
    wyznacz_statystyki_opisowe,
    dynamika_zmian_ceny,
    wyznacz_korelacje,
    model_ekonometryczny,
    prognoza_ceny_ARIMA,
)
from wykresy import (
    wykres_dynamiki_cen,
    boxplot,
    scatterplot,
    połączone_scatter,
    wykres_liczba_mieszkań_oddanych_do_użytku,
    wykres_liczba_sprzedanych_mieszkań,
    wykres_liczba_rozpoczętych_budów,
    wykres_średnia_cena_1m2_mieszkań_w_czasie,
    rozkład_ceny,
    histogram,
    połączone_histogramy,
    połączone_Q_Q,
    test_normalności_rozkładu,
    wykres_prognoza_ceny,
)
from sciezki import calculate_project_paths
from sys import argv


DANE_DO_ANALIZY_FILENAME = "dane_magisterka.xlsx"
MIESZKANIA_ODDANE_FILENAME = "mieszkania_oddane_do_użytku_roczne.xlsx"
MIESZKANIA_SPRZEDANE_FILENAME = (
    "liczba_sprzedanych_mieszkań_w_transakcjach_rynkowych_roczne.xlsx"
)
MIESZKANIA_W_BUDOWIE_FILENAME = (
    "mieszkania_których_budowę_rozpoczęto_roczne_styczeń-grudzień.xlsx"
)


# TODO: Skrypt do analizy (Rozdział 3) - Liczenie - analiza
# TODO: Skrypt od wykresów - Tylko rysowanie, żadnego liczenia


class ProjectData:
    def __init__(
        self,
        dane_glowne: Path,
        mieszkania_oddane: Path,
        mieszkania_sprzedane: Path,
        rozpoczęto_budowę: Path,
    ):
        self.dane_glowne = dane_glowne
        self.mieszkania_oddane = mieszkania_oddane
        self.mieszkania_sprzedane = mieszkania_sprzedane
        self.rozpoczęto_budowę = rozpoczęto_budowę


def read_project_data(data_path: Path) -> ProjectData:
    magisterka_data_path = data_path / DANE_DO_ANALIZY_FILENAME
    mieszkania_oddane_path = data_path / MIESZKANIA_ODDANE_FILENAME
    mieszkania_sprzedane_path = data_path / MIESZKANIA_SPRZEDANE_FILENAME
    rozpoczęto_budowę_path = data_path / MIESZKANIA_W_BUDOWIE_FILENAME

    dane_glowne = pd.read_excel(magisterka_data_path, sheet_name="data")
    mieszkania_oddane = pd.read_excel(mieszkania_oddane_path, sheet_name="oddane")
    mieszkania_sprzedane = pd.read_excel(
        mieszkania_sprzedane_path, sheet_name="sprzedane"
    )
    rozpoczęto_budowę = pd.read_excel(
        rozpoczęto_budowę_path, sheet_name="rozpoczeta budowa"
    )

    return ProjectData(
        dane_glowne, mieszkania_oddane, mieszkania_sprzedane, rozpoczęto_budowę
    )


def main():
    paths = calculate_project_paths(argv[0])
    data_path = paths.data
    results_path = paths.results

    # TODO: Co chcemy zrobić z niechcianymi danymi?
    data = read_project_data(data_path)

    # przygotowanie wizualizacji danych
    wykres_liczba_mieszkań_oddanych_do_użytku(
        results_path,
        data.mieszkania_oddane,
        "Liczba mieszkań oddanych do użytku w Polsce w latach 2010-2024 z podziałem na formę",
    )
    wykres_liczba_sprzedanych_mieszkań(
        results_path,
        data.mieszkania_sprzedane,
        "Liczba sprzedanych mieszkań w transakcjach rynkowych na rynku pierwotnym w Polsce w latach 2010-2024 ze względu na metraż",
    )
    wykres_liczba_rozpoczętych_budów(
        results_path,
        data.rozpoczęto_budowę,
        "Liczba mieszkań, których budowę rozpoczęto w Polsce w latach 2010-2024 z podziałem na formę",
    )

    # przygotowanie danych do analizy
    magisterka_data_path = data_path
    wyznacz_szereg_czasowy(data.dane_glowne, magisterka_data_path)

    # przygotowanie wykresu ceny 1m2 mieszkań w czasie
    wykres_średnia_cena_1m2_mieszkań_w_czasie(
        results_path,
        data.dane_glowne,
        "Średnia cena za 1m2 mieszkania na rynku pierwotnym",
    )

    # przygotowanie statystyk opisowych
    print(wyznacz_statystyki_opisowe(results_path, data.dane_glowne))

    # wyliczenie dynamiki cen
    dynamika = dynamika_zmian_ceny(data.dane_glowne)

    # przygotowanie wykresu dynamiki ceny
    wykres_dynamiki_cen(results_path, dynamika)

    # przygotowanie boxplota średniej ceny
    boxplot(
        results_path,
        data.dane_glowne,
        "Boxplot średnia cena za 1m2 mieszkań na rynku pierwotnym",
    )

    # przygotowanie wykresów rozrzutu
    scatterplot(
        results_path,
        data.dane_glowne,
        "Wykres rozrzutu cena vs wynagrodzenie",
        "przeciętne wynagrodzenie miesięczne brutto",
    )
    scatterplot(
        results_path,
        data.dane_glowne,
        "Wykres rozrzutu cena vs mieszkania oddane",
        "liczba mieszkań oddanych do użytkowania przeznaczonych na sprzedaż lub wynajem",
    )
    scatterplot(
        results_path,
        data.dane_glowne,
        "Wykres rozrzutu cena vs inflacja (%)",
        "inflacja (%)",
    )
    połączone_scatter()

    # korelacja zmiennych z ceną za 1m2 mieszkań
    wyznacz_korelacje(data.dane_glowne)

    # przygotowanie histogramu
    rozkład_ceny(results_path, data.dane_glowne, "Rozkład ceny 1m2 mieszkań")

    # testy rozkładu normalności przez histogram
    histogram(results_path, data.dane_glowne)
    połączone_histogramy()
    # p-value dla testu normalności rozkładu
    test_normalności_rozkładu(results_path, data.dane_glowne)
    połączone_Q_Q()

    print("\n", "model ekonometryczny i statystyki")
    reszty = model_ekonometryczny(data.dane_glowne, results_path)

    # z tego nie korzystam
    # print("Przygotowanie wykresu reszt w czasie dla modelu BAZOWEGO")
    # reszty_w_czasie(results_path, reszty)

    # autoarima
    prognoza_dane = prognoza_ceny_ARIMA(results_path, data.dane_glowne)
    wykres_prognoza_ceny(results_path, data.dane_glowne, prognoza_dane)


if __name__ == "__main__":
    main()
