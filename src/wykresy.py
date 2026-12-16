import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path
import seaborn as sns
from sciezki import create_directory
import scipy.stats as stats
from scipy.stats import shapiro
from PIL import Image
import math
import os


def wykres_liczba_mieszkań_oddanych_do_użytku(
    output_dir: Path, data: pd.DataFrame, title: str
):
    # stworzenie folderu output_dir, jeśli nie istnieje
    create_directory(output_dir)

    # utworzenie ścieżki, pod którą zostanie zapisany wykres
    path = output_dir / f"{title}.png"

    x = data["Rok"]

    plt.figure(figsize=(12, 6))

    # słupki
    plt.bar(
        x - 0.2, data["indywidualne"], width=0.4, label="Indywidualne", color="pink"
    )
    plt.bar(
        x + 0.2,
        data["przeznaczone na sprzedaż lub wynajem"],
        width=0.4,
        label="Sprzedaż lub wynajem",
        color="purple",
    )

    # linia
    plt.plot(x, data["ogółem"], color="red", marker="o", label="Ogółem")
    plt.xlabel("Rok")
    plt.ylabel("Liczba mieszkań")
    plt.title(title)
    plt.legend()

    plt.grid()
    plt.xticks(x, rotation=45)
    plt.tight_layout()
    plt.savefig(path)
    plt.close()


def wykres_liczba_sprzedanych_mieszkań(
    output_dir: Path, data: pd.DataFrame, title: str
):
    # stworzenie folderu output_dir, jeśli nie istnieje
    create_directory(output_dir)
    path = output_dir / f"{title}.png"

    x = data["rok"]

    plt.figure(figsize=(12, 6))

    # wykres skumulowany

    warstwa1 = data["do 40 m2"]
    warstwa2 = warstwa1 + data["od 40,1 do 60 m2"]
    warstwa3 = warstwa2 + data["od 60,1 do 80 m2"]

    plt.bar(x, data["do 40 m2"], label="do 40 m2", color="purple")
    plt.bar(
        x,
        data["od 40,1 do 60 m2"],
        bottom=warstwa1,
        label="od 40,1 do 60 m2",
        color="orchid",
    )
    plt.bar(
        x,
        data["od 60,1 do 80 m2"],
        bottom=warstwa2,
        label="od 60,1 do 80 m2",
        color="hotpink",
    )
    plt.bar(x, data["od 80,1 m2"], bottom=warstwa3, label="od 80,1 m2", color="pink")

    plt.xlabel("Rok")
    plt.ylabel("Liczba mieszkań")
    plt.title(title)
    plt.legend()
    plt.grid(axis="y")
    plt.xticks(x, rotation=45)
    plt.tight_layout()
    plt.savefig(path)
    plt.close()


def wykres_liczba_rozpoczętych_budów(output_dir: Path, data: pd.DataFrame, title: str):
    # stworzenie folderu output_dir, jeśli nie istnieje
    create_directory(output_dir)
    path = output_dir / f"{title}.png"

    x = data["Rok"]

    plt.figure(figsize=(12, 6))

    # słupki
    plt.bar(
        x - 0.2, data["indywidualne"], width=0.4, label="Indywidualne", color="pink"
    )
    plt.bar(
        x + 0.2,
        data["przeznaczone na sprzedaż lub wynajem"],
        width=0.4,
        label="Sprzedaż lub wynajem",
        color="purple",
    )

    # linia
    plt.plot(x, data["ogółem"], color="red", marker="o", label="Ogółem")
    plt.xlabel("Rok")
    plt.ylabel("Liczba mieszkań, których budowę rozpoczęto")
    plt.title(title)
    plt.legend()

    plt.grid()
    plt.xticks(x, rotation=45)
    plt.tight_layout()
    plt.savefig(path)
    plt.close()


def wykres_średnia_cena_1m2_mieszkań_w_czasie(
    output_dir: Path, data: pd.DataFrame, title: str
):
    # stworzenie folderu output_dir, jeśli nie istnieje
    create_directory(output_dir)
    path = output_dir / f"{title}.png"

    x = data["data"]
    y = data["średnia cena za 1m2 mieszkania na rynku pierwotnym"]

    plt.figure()
    plt.plot(x, y, color="mediumvioletred")

    # wyświetlanie na osi X tylko Q1
    xticks = [i for i, v in enumerate(x) if "Q1" in v]
    xlabels = [x[i] for i in xticks]

    plt.title(title)
    plt.xlabel("Data")
    plt.ylabel("Średnia cena 1m² mieszkań (zł)")

    plt.xticks(xticks, xlabels, rotation=45)
    plt.grid()
    plt.tight_layout()
    plt.savefig(path)
    plt.close()


def wykres_dynamiki_cen(output_dir: Path, data: pd.DataFrame):
    # stworzenie folderu output_dir, jeśli nie istnieje
    create_directory(output_dir)
    path = output_dir / "Dynamika zmian ceny.png"

    x = data["data"]
    y = data["dynamika_ceny (%)"]

    plt.figure(figsize=(10, 5))

    plt.plot(x, y, linewidth=2, marker="o", markersize=4, color="purple")
    plt.axhline(0, linestyle="--", color="slateblue")
    plt.title("Dynamika zmian ceny 1m² mieszkań")
    plt.xlabel("Data")
    plt.ylabel("Zmiana (%) w stosunku do poprzedniego okresu")

    # wyświetlanie na osi X tylko Q1
    xticks = [i for i, v in enumerate(x) if "Q1" in v]
    xlabels = [x[i] for i in xticks]

    plt.xticks(xticks, xlabels, rotation=45)
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(path)
    plt.close()


def boxplot(output_dir: Path, data: pd.DataFrame, title: str):
    # stworzenie folderu output_dir, jeśli nie istnieje
    create_directory(output_dir)
    path = output_dir / f"{title}.png"

    y = data["średnia cena za 1m2 mieszkania na rynku pierwotnym"]

    Q1 = y.quantile(0.25)
    Q3 = y.quantile(0.75)
    IQR = Q3 - Q1

    lower = Q1 - 1.5 * IQR
    upper = Q3 + 1.5 * IQR

    outliers = data[(y < lower) | (y > upper)]

    plt.figure()
    sns.boxplot(
        y=data["średnia cena za 1m2 mieszkania na rynku pierwotnym"],
        width=0.3,
        color="mediumvioletred",
    )

    # zaznaczenie outlierów
    plt.scatter(
        [0] * len(outliers),
        outliers["średnia cena za 1m2 mieszkania na rynku pierwotnym"],
        color="red",
        zorder=3,
    )

    for idx, val in outliers[
        "średnia cena za 1m2 mieszkania na rynku pierwotnym"
    ].items():
        plt.text(0.05, val, str(idx), fontsize=8, color="black")

    plt.autoscale(False)
    plt.title("Boxplot ceny mieszkań")
    plt.ylabel("Cena za 1m² mieszkań (zł)")

    plt.grid()
    plt.tight_layout()
    plt.savefig(path)
    plt.close()


def scatterplot(output_dir: Path, data: pd.DataFrame, title: str, x: str):
    # stworzenie folderu output_dir, jeśli nie istnieje
    create_directory(output_dir)
    path = output_dir / f"{title}.png"

    plt.figure(figsize=(8, 5))

    sns.regplot(
        x=data[x],
        y=data["średnia cena za 1m2 mieszkania na rynku pierwotnym"],
        scatter_kws={"color": "purple"},
    )

    plt.xlabel(x)
    plt.ylabel("Cena za 1m² (zł)")

    plt.title(title)

    plt.grid()
    plt.tight_layout()
    plt.savefig(path)
    plt.close()


def połączone_scatter(results_path: Path):
    images_paths = [
        results_path / f
        for f in os.listdir(results_path)
        if "wykres rozrzutu" in f.lower() and f.endswith(".png")
    ]

    images = [Image.open(img) for img in images_paths]

    width, height = images[0].size

    cols = 3
    rows = math.ceil(len(images) / cols)

    combined = Image.new("RGB", (cols * width, rows * height), color=(255, 255, 255))

    for index, img in enumerate(images):
        x = (index % cols) * width
        y = (index // cols) * height
        combined.paste(img, (x, y))

    output_path = results_path / "polaczone_scatter.png"
    combined.save(output_path)


def histogram(output_dir: Path, data: pd.DataFrame):
    # stworzenie folderu output_dir, jeśli nie istnieje
    create_directory(output_dir)

    cols = data.select_dtypes(include="number").columns
    cols = [c for c in cols if c not in ["kwartał", "rok", "dynamika_ceny (%)"]]

    for col in cols:
        plt.figure()
        plt.hist(data[col].dropna(), bins=15, color="violet", edgecolor="black")

        plt.title(f"Rozkład: {col}")
        plt.xlabel(col)
        plt.ylabel("Liczba obserwacji")

        plt.tight_layout()
        plt.savefig(output_dir / f"histogram {col}.png", bbox_inches="tight")
        plt.close()


def test_normalności_rozkładu(output_dir: Path, data: pd.DataFrame):
    # stworzenie folderu output_dir, jeśli nie istnieje
    create_directory(output_dir)

    cols = (
        data.select_dtypes(include="number")
        .drop(columns=["rok", "kwartał", "dynamika_ceny (%)"], errors="ignore")
        .columns
    )

    for col in cols:
        x = data[col].dropna()

        stat, p = shapiro(x)

        print(f"\nZmienna: {col}")
        print("statystyka shapiro:", stat.round(4))
        print("p-value:", p.round(4))

        plt.figure()
        stats.probplot(x, dist="norm", plot=plt)
        plt.title(f"Q_Q {col}")
        plt.tight_layout()
        plt.savefig(output_dir / f"Q-Q plot {col}.png", bbox_inches="tight")
        plt.close()


def połączone_histogramy(results_path: Path):
    images_paths = [
        results_path / f
        for f in os.listdir(results_path)
        if "histogram" in f.lower() and f.endswith(".png")
    ]

    images = [Image.open(img) for img in images_paths]

    width, height = images[0].size

    cols = 4
    rows = math.ceil(len(images) / cols)

    combined = Image.new("RGB", (cols * width, rows * height), color=(255, 255, 255))

    for index, img in enumerate(images):
        x = (index % cols) * width
        y = (index // cols) * height
        combined.paste(img, (x, y))

    output_path = results_path / "polaczone.png"
    combined.save(output_path)


def połączone_Q_Q(results_path: Path):
    images_paths = [
        results_path / f
        for f in os.listdir(results_path)
        if "q-q plot" in f.lower() and f.endswith(".png")
    ]

    images = [Image.open(img) for img in images_paths]

    width, height = images[0].size

    cols = 4
    rows = math.ceil(len(images) / cols)

    combined = Image.new("RGB", (cols * width, rows * height), color=(255, 255, 255))

    for index, img in enumerate(images):
        x = (index % cols) * width
        y = (index // cols) * height
        combined.paste(img, (x, y))

    output_path = results_path / "polaczoneQ_Q.png"
    combined.save(output_path)


def reszty_w_czasie(output_dir: Path, reszty):
    # stworzenie folderu output_dir, jeśli nie istnieje
    create_directory(output_dir)
    path = output_dir / "rozkład reszt.png"

    plt.figure(figsize=(10, 5))
    plt.plot(reszty.values)
    plt.axhline(0, linestyle="--")
    plt.title("Reszty modelu w czasie")
    plt.xlabel("Obserwacja")
    plt.ylabel("Reszty")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(path)
    plt.close()


def wykres_prognoza_ceny(output_dir: Path, data: pd.DataFrame, prognoza: pd.DataFrame):
    # stworzenie folderu output_dir, jeśli nie istnieje
    create_directory(output_dir)
    path = output_dir / "prognoza ceny.png"

    prognoza = prognoza.tail(4)

    data = data.copy()
    prognoza = prognoza.copy()

    data["x"] = range(len(data))
    prognoza["x"] = range(len(data), len(data) + len(prognoza))

    plt.figure()
    # dane rzeczywiste
    plt.plot(
        data["x"],
        data["średnia cena za 1m2 mieszkania na rynku pierwotnym"],
        label="Rzeczywiste",
        color="purple",
        linewidth=2,
    )

    # dane prognozy
    plt.plot(
        pd.concat([data["x"].iloc[-1:], prognoza["x"]]),
        pd.concat(
            [
                data["średnia cena za 1m2 mieszkania na rynku pierwotnym"].iloc[-1:],
                prognoza["średnia cena za 1m2 mieszkania na rynku pierwotnym"],
            ]
        ),
        label="Prognozowane",
        color="pink",
        linewidth=2,
    )
    plt.title("Prognoza ceny modelem ARIMA")
    plt.xlabel("Czas")
    plt.ylabel("średnia cena za 1m² mieszkania na rynku pierwotnym (zł)")
    plt.legend()

    oś_x = pd.concat([data["data"].astype(str), prognoza["data"].astype(str)])
    oś_x = oś_x.str.replace(" ", "", regex=False)
    oś_x = oś_x.str.replace("Q", " Q", regex=False)
    xticks = [i for i, v in enumerate(oś_x) if "Q1" in v]
    xlabels = [oś_x.iloc[i] for i in xticks]

    plt.xticks(xticks, xlabels, rotation=45)

    plt.xlim(0, len(data) + len(prognoza) - 1)
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(path)
    plt.close()
