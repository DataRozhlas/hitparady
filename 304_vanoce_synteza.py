import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import os
    from pathlib import Path
    import marimo as mo
    import polars as pl
    import altair as alt

    odkud = "data/vanoce26"
    return Path, alt, odkud, os, pl


@app.cell
def _(Path, odkud, os, pl):
    def nacti_hitparadu(cesta: str | Path, format="json") -> pl.DataFrame:

        if format == "json":
            dfp = pl.read_json(os.path.join(cesta))
        else:
            if format == "parquet":
                dfp = pl.read_parquet(os.path.join(cesta))
            elif format == "csv":
                dfp = pl.read_csv(os.path.join(cesta))
            dfp = dfp.with_columns(
                (pl.col("interpret") + pl.lit(": ") + pl.col("track"))
                .str.to_lowercase()
                .alias("pisen")
            )

        return (
            dfp.with_columns(
                pl.col("pisen")
                .str.split("(")
                .list.slice(0, 1)
                .list.join("")
                .str.strip_chars()
            )
            .with_columns(
                pl.col("pisen")
                .str.to_lowercase()
                .str.replace_all(r"´", "'")
                .str.replace_all(r"\s+", " ")
                # Sjednocení oddělovačů interpretů (&, /, čárka) na ", "
                .str.replace_all(r"\s*(?:&|/|,)\s*", ", ")
                # Odstranění rozdílné interpunkce (apostrofy, vykřičníky, otazníky)
                .str.replace_all(r"['!?]", "")
                # Ad hoc sjednocení konkrétních odlišností u interpretů
                .str.replace_many(
                    [
                        "band aid ii.:",
                        "john lennon, yoko ono:",
                        "johny machette, teri blitzen:",
                    ],
                    [
                        "band aid:",
                        "john lennon:",
                        "johny machette:",
                    ],
                )
                .alias("klic")
            )
            .unique(subset="klic", keep="first", maintain_order=True)
        )

    df = (
        nacti_hitparadu(os.path.join(odkud, "cro.json"))
        .join(
            nacti_hitparadu(os.path.join(odkud, "rozhlasove_hitparady.json")),
            on="klic",
            how="full",
            coalesce=True,
            suffix="_radio",
        )
        .join(
            nacti_hitparadu(os.path.join(odkud, "stream_hitparady.json")),
            on="klic",
            how="full",
            coalesce=True,
            suffix="_stream",
        )
        .drop("klic")
        .rename({"pisen": "pisen_cro"})
    )
    return df, nacti_hitparadu


@app.cell
def _(df):
    df
    return


@app.cell
def _(df, pl):
    porovnani = df.sort(by="pisen_cro").select(
        pl.col(["pisen_cro", "pisen_radio", "pisen_stream"])
    )
    porovnani
    return (porovnani,)


@app.cell
def _(pl, porovnani):
    vsechny_vanocni = (
        porovnani.select(pl.col("pisen_cro")).unique().to_series().to_list()
        + porovnani.select(pl.col("pisen_radio"))
        .unique()
        .to_series()
        .to_list()
        + porovnani.select(pl.col("pisen_stream"))
        .unique()
        .to_series()
        .to_list()
    )

    vsechny_vanocni = list(set(vsechny_vanocni))

    len(vsechny_vanocni)
    return (vsechny_vanocni,)


@app.cell
def _(porovnani):
    porovnani
    return


@app.cell
def _(pl, porovnani):
    porovnani.filter(pl.any_horizontal(pl.all().str.contains("půlnoční")))
    return


@app.cell
def _(pl, porovnani):
    porovnani_dvakrat = porovnani.filter(
        pl.sum_horizontal(pl.all().is_null()) < 2
    )

    porovnani_dvakrat
    return (porovnani_dvakrat,)


@app.cell
def _(pl, porovnani_dvakrat):
    aspon_dvakrat = []
    for column in porovnani_dvakrat.columns:
        aspon_dvakrat += (
            porovnani_dvakrat.select(pl.col(column))
            .drop_nulls()
            .to_series()
            .to_list()
        )

    aspon_dvakrat = [
        x.replace(" & ", ", ")
        .replace("maj'", "maj")
        .replace("/", ", ")
        .replace(" ii.", "")
        .replace("christmas?", "christmas")
        .replace("!", "")
        .replace("'", "´")
        .replace("rockin ", "rockin´ ")
        for x in aspon_dvakrat
    ]

    aspon_dvakrat = sorted(list(set(aspon_dvakrat)))

    aspon_dvakrat.remove("john lennon: happy xmas")

    aspon_dvakrat
    return


@app.cell
def _():
    roky = {
        "band aid: do they know it's christmas": 1984,
        "billy mack: christmas is all around": 2003,
        "brenda lee: rockin around the christmas tree": 1958,
        "coldplay: christmas lights": 2011,
        "dean martin: let it snow! let it snow! let it snow!": 1959,
        "ed sheeran, elton john: merry christmas": 2021,
        "ewa farna: vánoce na míru": 2017,
        "janek ledecký: ryba rybě": 1996,
        "janek ledecký: sliby se maj' plnit o vánocích": 1993,
        "jelen: vánoční": 2016,
        "john lennon,  yoko ono: happy xmas": 1971,
        "kelly clarkson: underneath the tree": 2013,
        "kryštof, karel gott: vánoční": 2020,
        "lucie bílá: o vánocích": 2022,
        "lucie: medvídek": 1998,
        "marek ztracený, hana zagorová: vánoce jako dřív": 2021,
        "marek ztracený: stačí věřit": 2019,
        "mariah carey: all i want for christmas is you": 1994,
        "michal hrůza: sněhulák": 2014,
        "queen: thank god it's christmas": 1984,
        "shakin' stevens: merry christmas everyone": 1985,
        "václav neckář, umakart: půlnoční": 2011,
        "wham: last christmas": 1984,
    }
    return (roky,)


@app.cell
def _(pl, roky):
    pisne_spravne_dict = {
        "band aid: do they know it's christmas": "Band Aid: Do They Know It's Christmas",
        "billy mack: christmas is all around": "Billy Mack: Christmas Is All Around",
        "brenda lee: rockin around the christmas tree": "Brenda Lee: Rockin' Around the Christmas Tree",
        "coldplay: christmas lights": "Coldplay: Christmas Lights",
        "dean martin: let it snow! let it snow! let it snow!": "Dean Martin: Let It Snow Let It Snow Let It Snow",
        "ed sheeran, elton john: merry christmas": "Ed Sheeran, Elton John: Merry Christmas",
        "ewa farna: vánoce na míru": "Ewa Farna: Vánoce na míru",
        "janek ledecký: ryba rybě": "Janek Ledecký: Ryba rybě",
        "janek ledecký: sliby se maj' plnit o vánocích": "Janek Ledecký: Sliby se maj plnit o Vánocích",
        "jelen: vánoční": "Jelen: Vánoční",
        "john lennon,  yoko ono: happy xmas": "John Lennon, Yoko Ono: Happy Xmas",
        "kelly clarkson: underneath the tree": "Kelly Clarkson: Underneath the Tree",
        "kryštof, karel gott: vánoční": "Kryštof, Karel Gott: Vánoční",
        "lucie bílá: o vánocích": "Lucie Bílá: O Vánocích",
        "lucie: medvídek": "Lucie: Medvídek",
        "marek ztracený, hana zagorová: vánoce jako dřív": "Marek Ztracený, Hana Zagorová: Vánoce jako dřív",
        "marek ztracený: stačí věřit": "Marek Ztracený: Stačí věřit",
        "mariah carey: all i want for christmas is you": "Mariah Carey: All I Want for Christmas Is You",
        "michal hrůza: sněhulák": "Michal Hrůza: Sněhulák",
        "queen: thank god it's christmas": "Queen: Thank God It's Christmas",
        "shakin' stevens: merry christmas everyone": "Shakin' Stevens: Merry Christmas Everyone",
        "václav neckář, umakart: půlnoční": "Václav Neckář, Umakart: Půlnoční",
        "wham: last christmas": "Wham: Last Christmas",
    }

    pisne_spravne = (
        pl.DataFrame(pisne_spravne_dict)
        .transpose(include_header=True)
        .rename({"column": "upraveno", "column_0": "orig"})
        .join(
            pl.DataFrame(roky)
            .transpose(include_header=True)
            .rename({"column": "upraveno", "column_0": "rok"}),
            how="left",
            on="upraveno",
        )
    )

    pisne_spravne.write_json("data/vanoce26/vanocni_pisne_spravne_cases.json")

    pisne_spravne
    return pisne_spravne, pisne_spravne_dict


@app.cell
def _(pisne_spravne_dict, pl):
    pisne_ids = {}
    c = 0
    for key, val in pisne_spravne_dict.items():
        pisne_ids[val] = c
        c += 1

    pisne_ids = pl.DataFrame(pisne_ids).transpose(include_header=True).rename({"column": "orig", "column_0": "id"}).with_columns(pl.col("id").cast(str))

    pisne_ids
    return (pisne_ids,)


@app.cell
def _(pisne_spravne):
    pisne_spravne.sort(by="rok")
    return


@app.cell
def _(pisne_spravne):
    pisne_spravne.group_by("rok").len().sort(by="len", descending=True)
    return


@app.cell
def _(pisne_spravne, pl):
    pisne_spravne.with_columns(
        pl.col("rok").cast(str).str.slice(0, 3)
    ).group_by("rok").len().sort(by="len", descending=True)
    return


@app.cell
def _():
    return


@app.cell
def _(pisne_ids):
    pisne_ids
    return


@app.cell
def _(pl):
    ytb = pl.DataFrame({
        "0":"https://www.youtube.com/watch?v=RH-xd5bPKTA",
        "1": "https://www.youtube.com/watch?v=t_KI-mRyE_0",
        "2": "https://www.youtube.com/watch?v=TFsZy9t-qDc",
        "3": "https://www.youtube.com/watch?v=z1rYmzQ8C9Q",
        "4": "https://www.youtube.com/watch?v=Rnil5LyK_B0",
        "5": "https://www.youtube.com/watch?v=Q_yuO8UNGmY",
        "6": "https://www.youtube.com/watch?v=UiEa8GRvFGw",
        "7": "https://www.youtube.com/watch?v=az9TApXbD5U",
        "8": "https://www.youtube.com/watch?v=YLbgajaQ_U8",
        "9": "https://www.youtube.com/watch?v=g_kj60DIq2M",
        "10": "https://www.youtube.com/watch?v=g_kj60DIq2M",
        "11": "https://www.youtube.com/watch?v=EM2Fnp_qnE8",
        "12": "https://www.youtube.com/watch?v=lxVWXItaC00",
        "13": "https://www.youtube.com/watch?v=vboadXPx3M8",
        "14": "https://www.youtube.com/watch?v=J9q_oq6f19E",
        "15": "https://www.youtube.com/watch?v=JtDqhdpHn3g",
        "16": "https://www.youtube.com/watch?v=Jdj4GUqChk8",
        "17": "https://www.youtube.com/watch?v=aAkMkVFwAoo",
        "18": "https://www.youtube.com/watch?v=FS_yo7CmNuI",
        "19": "https://www.youtube.com/watch?v=CdrhhM3_RVU",
        "20": "https://www.youtube.com/watch?v=N-PyWfVkjZc",
        "21": "https://www.youtube.com/watch?v=45mbYID0ec4",
        "22": "https://www.youtube.com/watch?v=E8gmARGvPlI"
    }).transpose(include_header=True).rename({"column": "id", "column_0": "url"})

    ytb
    return (ytb,)


@app.cell
def _(pisne_ids, pisne_spravne, ytb):
    seznam_pisni = ""
    for radek in pisne_ids.join(pisne_spravne, how="left", on='orig').join(ytb, on="id", how="left").drop("id").sort(by='rok').iter_rows(named=True):
        seznam_pisni += f"[{radek['orig']}]({radek['url']}) ({radek['rok']}), "

    print(seznam_pisni)
    return


@app.cell(disabled=True)
def _(pisne_ids, ytb):
    pisne_ids.join(ytb, how="left", on="id").write_json('../rozstrel-vanocnich-pisni/ids_pisni.json')
    return


@app.cell
def _(pisne_ids, pisne_spravne, porovnani_dvakrat):
    porovnani_dvakrat_orig = porovnani_dvakrat.join(
        pisne_spravne, how="left", left_on="pisen_cro", right_on="upraveno"
    ).join(
        pisne_ids, how='left', right_on='orig', left_on='orig'
    )

    porovnani_dvakrat_orig
    return


@app.cell
def _(porovnani):
    porovnani.drop_nulls()
    return


@app.cell
def _(pl, porovnani):
    porovnani.filter(pl.col("pisen_cro").is_null()).drop(
        "pisen_cro"
    ).drop_nulls()
    return


@app.cell
def _(pl, porovnani):
    porovnani.filter(pl.col("pisen_radio").is_null()).drop(
        "pisen_radio"
    ).drop_nulls()
    return


@app.cell
def _(pl, porovnani):
    porovnani.filter(pl.col("pisen_stream").is_null()).drop(
        "pisen_stream"
    ).drop_nulls()
    return


@app.cell
def _(pl, porovnani):
    porovnani.filter(
        pl.col("pisen_cro").is_null() & pl.col("pisen_radio").is_null()
    )
    return


@app.cell
def _(nacti_hitparadu, os):
    df_rozhlas = nacti_hitparadu(
        os.path.join("data", "cro_x.parquet"), format="parquet"
    )
    return (df_rozhlas,)


@app.cell
def _(df_rozhlas, pl, vsechny_vanocni):
    df_rozhlas_v = (
        df_rozhlas.filter(pl.col("pisen").is_in(vsechny_vanocni))
        .group_by(pl.col("since").dt.week())
        .len()
        .rename({"since": "tyden", "len": "rozhlas"})
    )
    return (df_rozhlas_v,)


@app.cell
def _(nacti_hitparadu, os, pl):
    df_stream = nacti_hitparadu(
        os.path.join("data", "CZ_SINGLES_DIGITAL_TOP_100_tydenni.csv"),
        format="csv",
    ).filter(pl.col("rok") >= 2016)
    return (df_stream,)


@app.cell
def _(df_stream, pl, vsechny_vanocni):
    df_stream_v = (
        df_stream.filter(pl.col("pisen").is_in(vsechny_vanocni))
        .group_by(pl.col("tyden"))
        .len()
        .rename({"len": "stream"})
    )
    return (df_stream_v,)


@app.cell
def _(nacti_hitparadu, os, pl):
    df_radio = nacti_hitparadu(
        os.path.join("data", "CZ_RADIO_TOP_100_tydenni.csv"), format="csv"
    ).filter(pl.col("rok") >= 2016)
    return (df_radio,)


@app.cell
def _(df_radio, pl, vsechny_vanocni):
    df_radio_v = (
        df_radio.filter(pl.col("pisen").is_in(vsechny_vanocni))
        .group_by(pl.col("tyden"))
        .len()
        .rename({"len": "radio"})
    )
    return (df_radio_v,)


@app.cell
def _():
    tydny = [{"tyden": x} for x in range(0, 53)]
    return (tydny,)


@app.cell
def _(df_radio_v, df_rozhlas_v, df_stream_v, pl, tydny):
    porovnani_radio_stream = (
        pl.DataFrame(tydny)
        .join(df_radio_v, on="tyden", how="left")
        .join(df_stream_v, how="full", on="tyden")
        .drop("tyden_right")
        .join(df_rozhlas_v, on="tyden", how="left")
        .unpivot(index="tyden", on=["radio", "stream", "rozhlas"])
    )

    porovnani_radio_stream.tail(10)
    return (porovnani_radio_stream,)


@app.cell
def _(df):
    df
    return


@app.cell
def _(alt, porovnani_radio_stream):
    alt.Chart(porovnani_radio_stream, width=600, height=200).mark_bar().encode(
        alt.X("tyden:Q"), alt.Y("value:Q"), alt.Color("variable:N")
    )
    return


if __name__ == "__main__":
    app.run()
