"""
Step 0: download the small tables-only archive and print the real schema.

Why this file exists: the full data release is 5.65 GB and the structure tier is
74.5 GB, but every column needed to answer "what separates binders from
non-binders" lives in a 33 MB zip of Parquet tables. Pull that one.

Run:  python 00_get_data_and_schema.py
Needs: pip install pandas pyarrow requests
Writes: ./data/  (the unpacked tables)
        ./schema_report.txt  (what this script printed)
"""

import io
import json
import zipfile
from pathlib import Path

import pandas as pd
import requests

REPO = "Anthropic/claude-protein-binder-design"
ZIP_NAME = "protein_binder_design_data_release_docs_tables.zip"
URL = f"https://huggingface.co/datasets/{REPO}/resolve/main/{ZIP_NAME}"

DATA_DIR = Path("data")
OUT = []


def say(line=""):
    print(line)
    OUT.append(str(line))


def download():
    if DATA_DIR.exists() and any(DATA_DIR.rglob("*.parquet")):
        say(f"{DATA_DIR} already has Parquet tables; skipping download.")
        return
    say(f"Downloading {ZIP_NAME} (~33 MB) ...")
    r = requests.get(URL, timeout=600)
    r.raise_for_status()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        z.extractall(DATA_DIR)
    say("Done.")


def find_tables():
    return sorted(DATA_DIR.rglob("*.parquet"))


def describe(path):
    say()
    say("=" * 78)
    say(f"TABLE: {path.relative_to(DATA_DIR)}")
    say("=" * 78)
    df = pd.read_parquet(path)
    say(f"rows: {len(df):,}   columns: {len(df.columns)}")
    say()
    say(f"{'column':42} {'dtype':12} {'non-null':>9} {'nunique':>9}")
    say("-" * 78)
    for c in df.columns:
        nn = int(df[c].notna().sum())
        try:
            nu = int(df[c].nunique(dropna=True))
        except TypeError:          # unhashable, e.g. list columns
            nu = -1
        say(f"{c[:42]:42} {str(df[c].dtype)[:12]:12} {nn:>9,} "
            f"{(nu if nu >= 0 else 'n/a'):>9}")
    return df


def profile_design_summary(df):
    """The table the portfolio question actually runs on."""
    say()
    say("#" * 78)
    say("# design_summary: the columns that answer the question")
    say("#" * 78)

    if "binder_final" in df:
        say()
        say("binder_final (the integrated binder call):")
        say(df["binder_final"].value_counts(dropna=False).to_string())
        say(f"  null (= not reliably measured): "
            f"{int(df['binder_final'].isna().sum())}")

    for col in ["target", "campaign", "design_model", "generator",
                "sequence_design_method", "vendor_agreement",
                "adaptyv_binding", "twist_binding", "design_model_status"]:
        if col in df:
            say()
            say(f"{col}:")
            say(df[col].value_counts(dropna=False).to_string())

    for col in ["binder_length", "rank", "n_optimization_rounds",
                "epitope_n_residues", "kd_nM_final"]:
        if col in df:
            say()
            say(f"{col}: {df[col].describe().to_dict()}")

    # Hit rate per target, which is ask #1.
    if {"target", "binder_final"} <= set(df.columns):
        say()
        say("HIT RATE PER TARGET (binder_final, nulls dropped)")
        say("-" * 78)
        g = (df.dropna(subset=["binder_final"])
               .groupby("target")["binder_final"]
               .agg(n="size", hits="sum"))
        g["hit_rate"] = (g["hits"] / g["n"]).round(3)
        say(g.sort_values("hit_rate", ascending=False).to_string())

    # Which confidence columns exist, and do they vary?
    conf = [c for c in df.columns
            if c.startswith(("ipsae_min_", "sc_dockq_"))]
    if conf:
        say()
        say(f"confidence columns found: {len(conf)}")
        for c in conf:
            say(f"  {c:32} non-null={int(df[c].notna().sum()):>5}  "
                f"mean={df[c].mean():.4f}")


def main():
    download()
    tables = find_tables()
    if not tables:
        say("No Parquet tables found under ./data - check the download.")
        return
    say(f"Found {len(tables)} Parquet tables.")
    for p in tables:
        say(f"  {p.relative_to(DATA_DIR)}")

    summary = None
    for p in tables:
        df = describe(p)
        if p.stem == "design_summary":
            summary = df

    if summary is not None:
        profile_design_summary(summary)

    # The release ships a column dictionary: dump it, it beats guessing.
    for p in tables:
        if "column_dictionary" in p.stem:
            say()
            say("#" * 78)
            say("# column_dictionary (official definitions)")
            say("#" * 78)
            cd = pd.read_parquet(p)
            with pd.option_context("display.max_rows", None,
                                   "display.max_colwidth", 120):
                say(cd.to_string())

    Path("schema_report.txt").write_text("\n".join(OUT), encoding="utf-8")
    say()
    say("Wrote schema_report.txt")


if __name__ == "__main__":
    main()
