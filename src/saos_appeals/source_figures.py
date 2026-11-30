"""Figures for ``docs/saos-jakosc-zrodla.md``: how much the Ministry of Justice portal
publishes and what SAOS loses on top of that.

Inputs (all under ``DATA_DIR``, none of them in git):

* ``raw/ms-ncourt/judgment-ids-2026-11-29.csv`` -- every judgment listed by the portal API,
* ``raw/ms-statystyka/rates_merits.csv`` and ``stab.json`` -- official caseload statistics,
* ``raw/saos/dictionaries/commonCourts.json``, ``interim/judgments-common.jsonl.gz`` and
  ``interim/records.parquet`` -- the SAOS side.

Usage::

    uv run python -m saos_appeals.source_figures
"""

from __future__ import annotations

import gzip
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from matplotlib.ticker import FuncFormatter

from saos_appeals import config

OUT_DIR = config.REPO_ROOT / "docs" / "img"
IDS_CSV = config.RAW_DIR / "ms-ncourt" / "judgment-ids-2026-11-29.csv"
MS_DIR = config.RAW_DIR / "ms-statystyka"
DUMP_DATE = "2026-11-02"

SURFACE = "#fcfcfb"
TEXT = "#0b0b0b"
MUTED = "#52514e"
GRID = "#e4e3df"
NEUTRAL = "#b9b8b2"
# Categorical slots in fixed order; the colour follows the area of law in every figure.
BLUE, ORANGE, AQUA, YELLOW, MAGENTA = "#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4"
LIGHT_BLUE = "#9ec5f4"

# Appeal cases resolved in 2022 by appeal region (MS, "Wskaźnik stabilności spraw apelacyjnych
# w 2022 roku"); that file has no per-repertory rows, so it is not in stab.json.
RESOLVED_2022 = {
    "w Warszawie": 26408,
    "w Białymstoku": 12443,
    "w Gdańsku": 21858,
    "w Katowicach": 25744,
    "w Krakowie": 20194,
    "w Lublinie": 14984,
    "w Łodzi": 18780,
    "w Poznaniu": 20515,
    "w Rzeszowie": 8213,
    "w Szczecinie": 11317,
    "we Wrocławiu": 21406,
}
REGION_LABEL = {
    "w Warszawie": "warszawska",
    "w Białymstoku": "białostocka",
    "w Gdańsku": "gdańska",
    "w Katowicach": "katowicka",
    "w Krakowie": "krakowska",
    "w Lublinie": "lubelska",
    "w Łodzi": "łódzka",
    "w Poznaniu": "poznańska",
    "w Rzeszowie": "rzeszowska",
    "w Szczecinie": "szczecińska",
    "we Wrocławiu": "wrocławska",
}
SHORT_NAMES = {
    "Sąd Okręgowy w Lublinie": "SO Lublin",
    "Sąd Okręgowy w Rzeszowie": "SO Rzeszów",
    "Sąd Okręgowy w Legnicy": "SO Legnica",
    "Sąd Okręgowy w Ostrołęce": "SO Ostrołęka",
    "Sąd Apelacyjny w Rzeszowie": "SA Rzeszów",
    "Sąd Apelacyjny w Białymstoku": "SA Białystok",
    "Sąd Apelacyjny w Warszawie": "SA Warszawa",
    "Sąd Okręgowy w Łodzi": "SO Łódź (dla porównania)",
    "Sąd Rejonowy Szczecin-Prawobrzeże i Zachód w Szczecinie": "SR Szczecin-Prawobrzeże i Zachód",
    "Sąd Rejonowy w Wałbrzychu": "SR Wałbrzych",
    "Sąd Rejonowy w Bielsku Podlaskim": "SR Bielsk Podlaski",
    "Sąd Rejonowy w Jeleniej Górze": "SR Jelenia Góra",
}
APPEAL_CODES = ["ACa", "AGa", "AKa", "AUa", "APa", "Ca", "Ka", "Ua", "Pa", "Ga"]

plt.rcParams.update(
    {
        "figure.facecolor": SURFACE,
        "axes.facecolor": SURFACE,
        "savefig.facecolor": SURFACE,
        "axes.edgecolor": GRID,
        "axes.labelcolor": MUTED,
        "axes.titlecolor": TEXT,
        "axes.titlesize": 11,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.grid": True,
        "axes.grid.axis": "y",
        "axes.axisbelow": True,
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "ytick.left": False,
        "font.size": 9.5,
        "text.color": TEXT,
        "lines.linewidth": 2,
        "lines.markersize": 5,
        "legend.frameon": False,
        "figure.dpi": 110,
        "savefig.dpi": 160,
        "savefig.bbox": "tight",
    }
)


def _space(x: float, _pos: int | None = None) -> str:
    return f"{x:,.0f}".replace(",", " ")


def _pct(digits: int = 0):
    return FuncFormatter(lambda x, _p: f"{x:.{digits}f}%".replace(".", ","))


def _num(x: float, digits: int = 1) -> str:
    return f"{x:.{digits}f}".replace(".", ",")


def _save(fig: plt.Figure, name: str) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / name
    fig.savefig(path)
    plt.close(fig)
    return path


def _gap(ax: plt.Axes, start: float, end: float, label: str = "brak danych MS") -> None:
    ax.axvspan(start, end, color="#f0efec", zorder=0, lw=0)
    ax.text(
        (start + end) / 2,
        ax.get_ylim()[1] * 0.96,
        label,
        ha="center",
        va="top",
        color=MUTED,
        fontsize=8,
    )


# --------------------------------------------------------------------------- loading


def load_courts() -> pd.DataFrame:
    courts = json.loads(
        (config.SAOS_DICTIONARIES_DIR / "commonCourts.json").read_text(encoding="utf-8")
    )
    by_id = {c["id"]: c for c in courts}

    def region(c: dict) -> str:
        while c.get("parentCourt"):
            c = by_id[c["parentCourt"]["id"]]
        return c["name"].replace("Sąd Apelacyjny ", "")

    rows = [(c["code"], c["name"], c["type"], region(c)) for c in courts]
    return pd.DataFrame(rows, columns=["court", "court_name", "level", "region"])


def load_divisions() -> set[tuple[str, str]]:
    courts = json.loads(
        (config.SAOS_DICTIONARIES_DIR / "commonCourts.json").read_text(encoding="utf-8")
    )
    return {(c["code"], d["code"]) for c in courts for d in c["divisions"]}


def load_source() -> pd.DataFrame:
    src = pd.read_csv(IDS_CSV, dtype=str).fillna("")
    src = src.merge(load_courts(), on="court", how="left")
    src["year"] = pd.to_numeric(src["date"].str[:4], errors="coerce")
    src["pub_day"] = src["pub"].str[:10]
    src["code"] = (
        src["signature"].str.strip().str.extract(r"^[IVXLC]+\s*\d*\s*([A-Za-z]+)", expand=False)
    )
    return src


def published_cases(src: pd.DataFrame) -> pd.DataFrame:
    """One row per court, signature and judgment year."""
    return src.dropna(subset=["year"]).drop_duplicates(["court", "signature", "year"])


def load_saos_ids() -> pd.DataFrame:
    rows = []
    with gzip.open(config.INTERIM_DIR / "judgments-common.jsonl.gz", "rt", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            s = r["source"]
            rows.append(
                (s["judgmentId"], s.get("publicationDate") or "", len(r.get("textContent") or ""))
            )
    return pd.DataFrame(rows, columns=["id", "pub_day", "text_len"])


# --------------------------------------------------------------------------- figures


def fig_appeals_by_repertory(src: pd.DataFrame) -> list[Path]:
    mer = pd.read_csv(MS_DIR / "rates_merits.csv")
    cases = published_cases(src)
    pub = cases.groupby(["code", "year"]).size()
    mer = mer[
        ((mer.level == "APPEAL") & mer.code.str.startswith("A"))
        | ((mer.level == "REGIONAL") & ~mer.code.str.startswith("A"))
    ]
    merits = mer[mer.code.isin(APPEAL_CODES)].pivot(index="y", columns="code", values="merits")
    # Until 2017 commercial appeals at appeal courts carried the ACa signature.
    early = merits.index <= 2017
    merits.loc[early, "ACa"] = merits.loc[early, "ACa"] + merits.loc[early, "AGa"].fillna(0)
    rate = pd.DataFrame(
        {
            c: [pub.get((c, float(y)), 0) / merits.loc[y, c] * 100 for y in merits.index]
            for c in merits.columns
        },
        index=merits.index,
    )
    rate.loc[early, "AGa"] = np.nan
    rate = rate.reindex(range(2015, 2026))

    panels = [
        (
            "apelacje-sady-apelacyjne.png",
            "Sądy apelacyjne: odsetek opublikowanych spraw apelacyjnych\n"
            "wobec załatwionych merytorycznie",
            [
                ("ACa", "cywilne (ACa)", BLUE),
                ("AKa", "karne (AKa)", ORANGE),
                ("AUa", "ubezp. społ. (AUa)", AQUA),
                ("APa", "pracy (APa)", YELLOW),
            ],
        ),
        (
            "apelacje-sady-okregowe.png",
            "Sądy okręgowe jako II instancja: odsetek opublikowanych spraw apelacyjnych\n"
            "wobec załatwionych merytorycznie",
            [
                ("Ca", "cywilne (Ca)", BLUE),
                ("Ka", "karne (Ka)", ORANGE),
                ("Ua", "ubezp. społ. (Ua)", AQUA),
                ("Pa", "pracy (Pa)", YELLOW),
                ("Ga", "gospodarcze (Ga)", MAGENTA),
            ],
        ),
    ]
    paths = []
    for name, title, series in panels:
        fig, ax = plt.subplots(figsize=(8, 4.4))
        for code, label, color in series:
            ax.plot(rate.index, rate[code], marker="o", color=color, label=label)
        ax.set_ylim(0, 35)
        ax.set_xlim(2014.6, 2025.4)
        ax.set_xticks(range(2015, 2026))
        ax.yaxis.set_major_formatter(_pct())
        _gap(ax, 2018.5, 2021.5)
        ax.set_title(title)
        ax.set_xlabel("rok wydania orzeczenia")
        ax.legend(loc="upper right", fontsize=8.5, handlelength=1.6)
        fig.tight_layout()
        paths.append(_save(fig, name))
    return paths


def appeal_totals(src: pd.DataFrame) -> pd.DataFrame:
    """Appeal cases resolved (MS "Stabilność") and published, all repertories together."""
    st = pd.DataFrame(json.loads((MS_DIR / "stab.json").read_text(encoding="utf-8")))
    rows: list[tuple[int, str, int]] = []
    a = st[st.name.str.startswith("apelacje") & st.code.notna()]
    rows += [(r.year, r.code.replace("ACa-gosp", "AGa"), r.resolved) for r in a.itertuples()]
    k = st[st.sect.fillna("").str.startswith("SPRAWY KARNE") & st.lvl.notna()]
    rows += [
        (r.year, "AKa" if "apelacyjnych" in r.lvl else "Ka", r.resolved) for r in k.itertuples()
    ]
    by_domain = {
        "SPRAWY CYWILNE": "Ca",
        "SPRAWY Z ZAKRESU PRAWA PRACY": "Pa",
        "SPRAWY Z ZAKRESU UBEZPIECZE": "Ua",
        "SPRAWY GOSPODARCZE": "Ga",
    }
    for r in st[(st.year == 2019) & st.lvl.notna()].itertuples():
        for prefix, code in by_domain.items():
            if r.sect.startswith(prefix):
                rows.append((2019, ("A" + code) if "apelacyjnych" in r.lvl else code, r.resolved))
    t = pd.DataFrame(rows, columns=["year", "code", "resolved"]).drop_duplicates(["year", "code"])
    pub = published_cases(src).groupby(["code", "year"]).size()
    t["published"] = [pub.get((c, float(y)), 0) for y, c in zip(t.year, t.code, strict=True)]
    return t.groupby("year")[["resolved", "published"]].sum()


def fig_appeals_total(src: pd.DataFrame) -> Path:
    tot = appeal_totals(src)
    mer = pd.read_csv(MS_DIR / "rates_merits.csv")
    mer = mer[
        mer.code.isin(APPEAL_CODES)
        & (
            ((mer.level == "APPEAL") & mer.code.str.startswith("A"))
            | ((mer.level == "REGIONAL") & ~mer.code.str.startswith("A"))
        )
    ]
    pub = published_cases(src).groupby(["code", "year"]).size()
    mer = mer.assign(
        published=[pub.get((c, float(y)), 0) for c, y in zip(mer.code, mer.y, strict=True)]
    )
    m = mer.groupby("y")[["merits", "published"]].sum()
    m["rate"] = m.published / m.merits * 100
    tot["rate"] = tot.published / tot.resolved * 100

    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.2))
    w = 0.38
    a.bar(
        tot.index - w / 2,
        tot.resolved,
        w,
        color=NEUTRAL,
        label="załatwione",
        edgecolor=SURFACE,
        linewidth=1,
    )
    a.bar(
        tot.index + w / 2,
        tot.published,
        w,
        color=BLUE,
        label="opublikowane",
        edgecolor=SURFACE,
        linewidth=1,
    )
    for y, v in tot.published.items():
        a.text(
            y + w / 2,
            v + 3000,
            _space(v),
            ha="center",
            va="bottom",
            fontsize=7.5,
            color=MUTED,
            rotation=90,
        )
    a.yaxis.set_major_formatter(FuncFormatter(_space))
    a.set_title("Sprawy apelacyjne: załatwione i opublikowane")
    a.legend(loc="upper left", ncols=2, fontsize=8.5)
    a.set_ylim(0, tot.resolved.max() * 1.18)

    tr = tot.rate.reindex(range(2013, 2026))
    b.plot(tr.index, tr, marker="o", color=BLUE, label="wobec wszystkich załatwionych")
    mm = m.reindex(range(2015, 2026))
    b.plot(mm.index, mm.rate, marker="o", color=ORANGE, label="wobec załatwionych merytorycznie")
    for y in (tot.index.min(), 2023, tot.index.max()):
        b.annotate(
            _num(tot.rate[y]) + "%",
            (y, tot.rate[y]),
            textcoords="offset points",
            xytext=(0, -13),
            ha="center",
            fontsize=8,
            color=MUTED,
        )
    for y in (2015, 2023):
        b.annotate(
            _num(m.rate[y]) + "%",
            (y, m.rate[y]),
            textcoords="offset points",
            xytext=(0, 7),
            ha="center",
            fontsize=8,
            color=MUTED,
        )
    b.set_ylim(0, 16)
    b.yaxis.set_major_formatter(_pct())
    b.set_title("Odsetek opublikowanych")
    b.legend(loc="upper right", fontsize=8.5)
    for ax in (a, b):
        ax.set_xticks(range(2013, 2026))
        ax.set_xticklabels([str(y)[2:] for y in range(2013, 2026)])
        ax.set_xlim(2012.4, 2025.6)
        ax.set_xlabel("rok wydania (20..)")
    fig.tight_layout()
    return _save(fig, "apelacje-razem.png")


def fig_first_instance() -> list[Path]:
    mer = pd.read_csv(MS_DIR / "rates_merits.csv")
    panels = [
        (
            "pierwsza-instancja-so.png",
            "REGIONAL",
            ["C", "K", "U", "P", "GC"],
            "Sądy okręgowe, I instancja (repertoria C, K, U, P, GC):\n"
            "odsetek opublikowanych spraw wobec załatwionych merytorycznie",
            6,
        ),
        (
            "pierwsza-instancja-sr.png",
            "DISTRICT",
            ["C", "K", "W", "P", "U", "Ns", "RC", "GC"],
            "Sądy rejonowe (repertoria C, K, W, P, U, Ns, RC, GC):\n"
            "odsetek opublikowanych spraw wobec załatwionych merytorycznie",
            1.25,
        ),
    ]
    paths = []
    for name, level, codes, title, top in panels:
        x = (
            mer[(mer.level == level) & mer.code.isin(codes)]
            .groupby("y")[["merits", "published"]]
            .sum()
        )
        rate = (x.published / x.merits * 100).reindex(range(2015, 2026))
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.plot(rate.index, rate, marker="o", color=BLUE)
        digits = 1 if top > 2 else 2
        for y, v in rate.dropna().items():
            ax.annotate(
                _num(v, digits) + "%",
                (y, v),
                textcoords="offset points",
                xytext=(0, 9),
                ha="center",
                fontsize=8.5,
                color=MUTED,
            )
        ax.set_ylim(0, top)
        ax.set_xlim(2014.6, 2025.4)
        ax.set_xticks(range(2015, 2026))
        ax.yaxis.set_major_formatter(_pct(0 if top > 2 else 1))
        _gap(ax, 2018.5, 2021.5)
        ax.set_title(title)
        ax.set_xlabel("rok wydania orzeczenia")
        fig.tight_layout()
        paths.append(_save(fig, name))
    return paths


def fig_records_by_year() -> Path:
    r = pq.read_table(
        config.INTERIM_DIR / "records.parquet", columns=["judgment_year", "court_level", "court_id"]
    ).to_pandas()
    r = r[(r.judgment_year >= 2012) & (r.judgment_year <= 2026)]
    r["year"] = r.judgment_year.astype(int)
    lv = pd.crosstab(r.year, r.court_level)[["APPEAL", "REGIONAL", "DISTRICT"]]
    per_court = r.groupby(["court_id", "year"]).size().unstack(fill_value=0)
    active = (per_court >= 10).sum()

    fig, (a, b) = plt.subplots(2, 1, figsize=(9.5, 6.4), sharex=True, height_ratios=[2.1, 1])
    bottom = np.zeros(len(lv))
    for col, label, color in (
        ("APPEAL", "apelacyjne", BLUE),
        ("REGIONAL", "okręgowe", ORANGE),
        ("DISTRICT", "rejonowe", AQUA),
    ):
        a.bar(
            lv.index,
            lv[col],
            bottom=bottom,
            color=color,
            label=label,
            edgecolor=SURFACE,
            linewidth=1.2,
            width=0.78,
        )
        bottom += lv[col].to_numpy()
    for y, v in zip(lv.index, bottom, strict=True):
        a.text(y, v + 700, _space(v), ha="center", va="bottom", fontsize=8, color=MUTED)
    a.yaxis.set_major_formatter(FuncFormatter(_space))
    a.set_title("Rekordy SAOS według roku wydania orzeczenia i szczebla sądu")
    a.legend(loc="upper right", ncols=3, fontsize=8.5)
    a.set_ylim(0, bottom.max() * 1.12)

    b.bar(active.index, active, color=NEUTRAL, width=0.78, edgecolor=SURFACE, linewidth=1.2)
    for y, v in active.items():
        b.text(y, v + 5, str(v), ha="center", va="bottom", fontsize=8, color=MUTED)
    b.set_title("Sądy z co najmniej 10 rekordami w danym roku")
    b.set_ylim(0, active.max() * 1.2)
    b.set_xticks(lv.index)
    for ax in (a, b):
        ax.axvspan(2024.5, 2026.5, color="#f0efec", zorder=0, lw=0)
    a.text(
        2025.5,
        bottom.max() * 0.62,
        "lata niepełne\n(opóźnienie publikacji)",
        ha="center",
        va="top",
        fontsize=8,
        color=MUTED,
    )
    fig.tight_layout()
    return _save(fig, "orzeczenia-rok.png")


def fig_regions_2022(src: pd.DataFrame) -> Path:
    c = published_cases(src)
    c = c[(c.year == 2022) & c.code.isin(APPEAL_CODES)]
    pub = c.region.value_counts()
    t = pd.DataFrame({"resolved": RESOLVED_2022})
    t["published"] = pub.reindex(t.index).fillna(0)
    t["rate"] = t.published / t.resolved * 100
    t = t.sort_values("rate")
    mean = t.published.sum() / t.resolved.sum() * 100

    fig, ax = plt.subplots(figsize=(8, 4.4))
    ax.barh([REGION_LABEL[i] for i in t.index], t.rate, color=BLUE, height=0.66)
    for i, (v, p, n) in enumerate(zip(t.rate, t.published, t.resolved, strict=True)):
        ax.text(
            v + 0.12,
            i,
            f"{_num(v)}%   ({_space(p)} z {_space(n)})",
            va="center",
            fontsize=8.5,
            color=MUTED,
            bbox={"facecolor": SURFACE, "edgecolor": "none", "pad": 1.5},
        )
    ax.set_xlim(0, 11.5)
    ax.xaxis.set_major_formatter(_pct())
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    ax.set_title(
        "Sprawy apelacyjne z 2022 r.: odsetek opublikowanych według obszaru apelacji "
        f"(cały kraj: {_num(mean)}%)"
    )
    fig.tight_layout()
    return _save(fig, "apelacje-2022.png")


def fig_quiet_courts(src: pd.DataFrame) -> Path:
    names = list(SHORT_NAMES)
    s = src[(src.year >= 2013) & (src.year <= 2025)]
    cy = (
        s.groupby(["court_name", s.year.astype(int)])
        .size()
        .unstack(fill_value=0)
        .reindex(columns=range(2013, 2026), fill_value=0)
    )

    def short(n: str) -> str:
        return SHORT_NAMES[n]

    fig, axes = plt.subplots(3, 4, figsize=(11.5, 6.6), sharex=True)
    for ax, n in zip(axes.flat, names, strict=True):
        v = cy.loc[n]
        ax.bar(v.index, v.to_numpy(), color=BLUE, width=0.78)
        peak = int(v.idxmax())
        ax.text(
            peak, v.max() * 1.03, _space(v.max()), ha="center", va="bottom", fontsize=8, color=MUTED
        )
        ax.text(
            2025,
            max(v[2025], v.max() * 0.03) + v.max() * 0.03,
            _space(v[2025]),
            ha="center",
            va="bottom",
            fontsize=8,
            color=MUTED,
        )
        ax.set_ylim(0, v.max() * 1.22)
        ax.set_title(short(n), fontsize=9.5)
        ax.set_yticks([])
        ax.grid(visible=False)
        ax.set_xticks([2013, 2017, 2021, 2025])
        ax.set_xticklabels(["13", "17", "21", "25"])
    fig.suptitle(
        "Orzeczenia na portalu według roku wydania, wybrane sądy "
        "(każdy panel ma własną skalę; podpisano szczyt i 2025 r.)",
        x=0.01,
        ha="left",
        fontsize=11.5,
        fontweight="bold",
    )
    fig.tight_layout()
    return _save(fig, "sady-zamilkly.png")


def fig_saos_losses(src: pd.DataFrame) -> Path:
    saos = load_saos_ids()
    divisions = load_divisions()
    s = src[src.pub_day <= DUMP_DATE].copy()
    s["in_saos"] = s.id.isin(set(saos.id))
    known = s.level.notna() & np.array(
        [(c, d.zfill(7)) in divisions for c, d in zip(s.court, s.dep, strict=True)]
    )
    s["reason"] = np.where(known, "batch", "dictionary")
    miss = s[~s.in_saos]
    by = pd.crosstab(miss.pub_day.str[:4].astype(int), miss.reason).reindex(
        range(2012, 2027), fill_value=0
    )

    j = saos[saos.id.isin(set(src.id))]
    e = j.groupby(j.pub_day.str[:4].astype(int)).text_len.agg(
        share=lambda x: (x == 0).mean() * 100, n="size"
    )
    e = e.reindex(range(2012, 2027))

    fig, (a, b) = plt.subplots(1, 2, figsize=(11.5, 4.3))
    a.bar(
        by.index,
        by["dictionary"],
        color=BLUE,
        label="sąd lub wydział spoza słownika SAOS",
        edgecolor=SURFACE,
        linewidth=1.2,
        width=0.78,
    )
    a.bar(
        by.index,
        by["batch"],
        bottom=by["dictionary"],
        color=ORANGE,
        label="sąd i wydział znane, rekordu brak",
        edgecolor=SURFACE,
        linewidth=1.2,
        width=0.78,
    )
    tot = by.sum(axis=1)
    for y, v in tot.items():
        if v >= 50:
            a.text(y, v + 40, _space(v), ha="center", va="bottom", fontsize=8, color=MUTED)
    a.set_title(f"Orzeczenia ze źródła, których nie ma w SAOS ({_space(tot.sum())})")
    a.legend(loc="upper left", fontsize=8.5)
    a.yaxis.set_major_formatter(FuncFormatter(_space))
    a.set_ylim(0, tot.max() * 1.3)

    b.bar(e.index, e.share, color=BLUE, width=0.78)
    for y, v in e.share.items():
        if v >= 0.5:
            b.text(y, v + 0.4, _num(v), ha="center", va="bottom", fontsize=8, color=MUTED)
    b.yaxis.set_major_formatter(_pct())
    b.set_ylim(0, e.share.max() * 1.18)
    b.set_title("Odsetek rekordów SAOS bez treści")
    for ax in (a, b):
        ax.set_xticks(range(2012, 2027))
        ax.set_xticklabels([str(y)[2:] for y in range(2012, 2027)])
        ax.set_xlabel("rok publikacji na portalu (20..)")
    fig.tight_layout()
    return _save(fig, "straty-saos.png")


def fig_judge_concentration() -> Path:
    r = pq.read_table(
        config.INTERIM_DIR / "records.parquet",
        columns=["judges", "court_id", "judgment_year", "appeal_kind"],
    ).to_pandas()
    r = r[
        (r.judgment_year >= 2013) & (r.judgment_year <= 2025) & (r.appeal_kind == "first_instance")
    ]
    r = r[r.judges.map(lambda j: j is not None and len(j) >= 1)]
    r = r.assign(judge=r.judges.map(lambda j: j[0]))
    n = r.groupby(["court_id", "judge"]).size().sort_values(ascending=False).to_numpy()
    x = np.arange(1, len(n) + 1) / len(n) * 100
    y = np.cumsum(n) / n.sum() * 100

    fig, ax = plt.subplots(figsize=(6.4, 5))
    ax.plot([0, 100], [0, 100], color=NEUTRAL, linewidth=1, linestyle=(0, (3, 3)))
    ax.text(
        62,
        57,
        "gdyby każdy publikował tyle samo",
        rotation=38,
        fontsize=8,
        color=MUTED,
        ha="center",
    )
    ax.plot(x, y, color=BLUE)
    for p in (1, 10, 25):
        v = y[int(len(n) * p / 100) - 1]
        ax.plot(
            [p],
            [v],
            marker="o",
            color=BLUE,
            markeredgecolor=SURFACE,
            markeredgewidth=1.5,
            markersize=7,
        )
        ax.annotate(
            f"{p}% sędziów → {_num(v, 0)}% orzeczeń",
            (p, v),
            textcoords="offset points",
            xytext=(10, -4),
            fontsize=9,
            color=TEXT,
        )
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 101)
    ax.xaxis.set_major_formatter(_pct())
    ax.yaxis.set_major_formatter(_pct())
    ax.grid(axis="x", visible=True)
    ax.set_xlabel("sędziowie, od najczęściej publikujących")
    ax.set_ylabel("skumulowany udział w opublikowanych orzeczeniach")
    ax.set_title(
        "Koncentracja publikacji I instancji, 2013–2025\n"
        f"({_space(len(n))} par sąd–sędzia, {_space(n.sum())} rekordów)"
    )
    fig.tight_layout()
    return _save(fig, "sedziowie-koncentracja.png")


def main() -> None:
    src = load_source()
    paths = [
        *fig_appeals_by_repertory(src),
        fig_appeals_total(src),
        *fig_first_instance(),
        fig_records_by_year(),
        fig_regions_2022(src),
        fig_quiet_courts(src),
        fig_saos_losses(src),
        fig_judge_concentration(),
    ]
    for path in paths:
        print(path.relative_to(config.REPO_ROOT))


if __name__ == "__main__":
    main()
