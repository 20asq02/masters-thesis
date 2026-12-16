from pathlib import Path
import pandas as pd
from wykresy import (
    wykres_liczba_mieszkań_oddanych_do_użytku,
    wykres_liczba_sprzedanych_mieszkań,
    wykres_liczba_rozpoczętych_budów,
)
from sciezki import calculate_project_paths
from sys import argv

MIESZKANIA_ODDANE_FILENAME = (
    "mieszkania_oddane_do_użytku_roczne.xlsx"
)
MIESZKANIA_SPRZEDANE_FILENAME = (
    "liczba_sprzedanych_mieszkań_w_transakcjach_rynkowych_roczne.xlsx"
)
MIESZKANIA_W_BUDOWIE_FILENAME = (
    "mieszkania_których_budowę_rozpoczęto_roczne_styczeń-grudzień.xlsx"
)


class ProjectData:
    def __init__(
        self,
        mieszkania_oddane: Path,
        mieszkania_sprzedane: Path,
        rozpoczęto_budowę: Path,
    ):
        self.mieszkania_oddane = mieszkania_oddane
        self.mieszkania_sprzedane = mieszkania_sprzedane
        self.rozpoczęto_budowę = rozpoczęto_budowę


def read_project_data(data_path: Path) -> ProjectData:
    mieszkania_oddane_path = data_path / MIESZKANIA_ODDANE_FILENAME
    mieszkania_sprzedane_path = data_path / MIESZKANIA_SPRZEDANE_FILENAME
    rozpoczęto_budowę_path = data_path / MIESZKANIA_W_BUDOWIE_FILENAME

    mieszkania_oddane = pd.read_excel(mieszkania_oddane_path, sheet_name="oddane")
    mieszkania_sprzedane = pd.read_excel(
        mieszkania_sprzedane_path, sheet_name="sprzedane"
    )
    rozpoczęto_budowę = pd.read_excel(
        rozpoczęto_budowę_path, sheet_name="rozpoczeta budowa"
    )

    return ProjectData(
        mieszkania_oddane, mieszkania_sprzedane, rozpoczęto_budowę
    )


def main():
    paths = calculate_project_paths(argv[0])
    data_path = paths.data
    results_path = paths.results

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


if __name__ == "__main__":
    main()
