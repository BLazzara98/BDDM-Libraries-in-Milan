# 1. Importing libraries
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

# 2. Loading CSV files
# Use the folder containing this script for all input and output files.
cartella = Path(__file__).resolve().parent
biblioteche = pd.read_csv(cartella / "biblioteche_2024.csv")
popolazione = pd.read_csv(cartella / "popolazione_2024.csv")

# 3. Inspecting DataFrames
print(biblioteche.head())
print(popolazione.head())
biblioteche.info()
popolazione.info()
print(biblioteche.isna().sum())
print(popolazione.isna().sum())

# 4. Cleaning and validating data
biblioteche = biblioteche[biblioteche["biblioteca"] != "Bibliobus"]
biblioteche = biblioteche.dropna(subset=["id", "municipio"])
biblioteche = biblioteche.drop_duplicates(subset="id")
biblioteche = biblioteche[biblioteche["municipio"].between(1, 9)].copy()
biblioteche["municipio"] = biblioteche["municipio"].astype(int)
popolazione = popolazione.dropna(subset=["municipio", "residenti"])
popolazione = popolazione.drop_duplicates()
assert popolazione["municipio"].is_unique
assert set(popolazione["municipio"]) == set(range(1, 10))
assert (popolazione["residenti"] > 0).all()
assert len(biblioteche) == 25
assert popolazione["residenti"].sum() == 1407044

# 5. Grouping and counting
conteggio = biblioteche.groupby("municipio")["id"].count()
conteggio = conteggio.reset_index(name="n_biblioteche")
print(conteggio)

# 6. Merging DataFrames
dati = popolazione.merge(conteggio, on="municipio", how="left")
dati["n_biblioteche"] = dati["n_biblioteche"].fillna(0).astype(int)
dati = dati.sort_values("municipio")
print(dati)
assert dati["n_biblioteche"].sum() == len(biblioteche)

# 7. Defining a function and calculating columns
def calcola_tasso(numero, residenti):
    return numero / residenti * 10000

dati["per_10000"] = calcola_tasso(dati["n_biblioteche"], dati["residenti"])
totale = dati["n_biblioteche"].sum()
tasso_citta = calcola_tasso(totale, dati["residenti"].sum())
dati["scostamento"] = dati["per_10000"] - tasso_citta
print("Total libraries:", totale)
print("Citywide rate:", round(tasso_citta, 3))

# 8. Loops, conditionals and dictionaries
def fascia(tasso, riferimento):
    if tasso > riferimento:
        return "Sopra"
    elif tasso < riferimento:
        return "Sotto"
    else:
        return "Uguale"

classificazioni = {}
for _, riga in dati.iterrows():
    municipio = int(riga["municipio"])
    classificazioni[municipio] = fascia(riga["per_10000"], tasso_citta)
    print(municipio, classificazioni[municipio])
dati["fascia"] = dati["municipio"].map(classificazioni)
print(dati["fascia"].value_counts())

# 9. Descriptive statistics and sorting
print(dati[["n_biblioteche", "per_10000"]].describe())
classifica = dati.sort_values("per_10000", ascending=False)
print(classifica[["municipio", "residenti", "n_biblioteche", "per_10000"]].round(3))

# 10. Plotting absolute counts
plt.figure(figsize=(8, 4))
plt.bar(dati["municipio"], dati["n_biblioteche"])
plt.xticks(dati["municipio"])
plt.xlabel("Municipality")
plt.ylabel("Number of libraries")
plt.title("Libraries by municipality - 2024")
plt.tight_layout()
plt.savefig(cartella / "grafico_conteggi.png", dpi=150)
plt.show()

# 11. Plotting population-adjusted rates
plt.figure(figsize=(8, 4))
plt.bar(dati["municipio"], dati["per_10000"])
plt.axhline(tasso_citta, color="red", linestyle="--", label="Citywide rate")
plt.xticks(dati["municipio"])
plt.xlabel("Municipality")
plt.ylabel("Libraries per 10,000 residents")
plt.title("Libraries relative to population - 2024")
plt.legend()
plt.tight_layout()
plt.savefig(cartella / "grafico_tassi.png", dpi=150)
plt.show()

# 12. Plotting deviations by category
colori = {"Sopra": "#146B9C", "Sotto": "#D05B17", "Uguale": "#596571"}
nomi = {"Sopra": "Above", "Sotto": "Below", "Uguale": "Equal"}

plt.figure(figsize=(8, 4))
plt.axhline(0, color="black", linewidth=1)
for categoria, gruppo in dati.groupby("fascia"):
    x = gruppo["municipio"]
    y = gruppo["scostamento"]
    etichetta = f"{nomi[categoria]} ({len(gruppo)})"
    if categoria == "Uguale":
        plt.scatter(x, y, color=colori[categoria], label=etichetta, zorder=3)
    else:
        barre = plt.bar(x, y, color=colori[categoria], label=etichetta)
        plt.bar_label(barre, fmt="%+.3f", padding=3, fontsize=9)

plt.margins(y=0.13)
plt.xticks(dati["municipio"])
plt.xlabel("Municipality")
plt.ylabel("Libraries per 10,000 residents")
plt.title("Difference from the Milan citywide rate (2024)")
plt.legend(title="Municipalities", frameon=False)
plt.tight_layout()
plt.savefig(cartella / "grafico_scostamenti.png", dpi=150)
plt.show()

# 13. Filtering and recalculating an indicator
rionali = biblioteche[biblioteche["biblioteca"] != "Sormani"]
conteggio_rionali = rionali.groupby("municipio")["id"].count()
dati["n_rionali"] = dati["municipio"].map(conteggio_rionali).fillna(0).astype(int)
dati["rionali_per_10000"] = calcola_tasso(dati["n_rionali"], dati["residenti"])
print(dati[["municipio", "rionali_per_10000"]].sort_values(
    "rionali_per_10000", ascending=False).round(3))
print("Neighbourhood-only citywide rate:", round(calcola_tasso(
    dati["n_rionali"].sum(), dati["residenti"].sum()), 3))

# 14. Exporting results
dati.to_csv(cartella / "risultati_2024.csv", index=False)
print("Results saved to", cartella / "risultati_2024.csv")
