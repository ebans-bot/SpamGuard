#!/usr/bin/env python3
"""
Prépare le dataset français 'smsfr' (sans extension) pour SpamGuard/ml.

Usage depuis la racine de SpamGuard/ :
    python ml/prepare_fr.py
"""

import argparse
import csv
import json
import re
from pathlib import Path
from typing import Dict, List, Tuple

import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

EXPECTED_COLS = [
    "id",
    "text",
    "label",
    "domain",
    "spam_category",
    "split",
    "template_group",
]

VALID_CATEGORIES = {
    "phishing",
    "scam",
    "commercial_unsolicited",
    "subscription_or_premium",
    "sextortion_or_blackmail",
    "malware_or_dangerous_link",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Nettoie, valide et découpe le dataset FR 'smsfr' (sans extension)."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("ml/data/smsfr"),
        help="Chemin vers le fichier 'smsfr' sans extension (défaut : ml/data/smsfr).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("ml/data/processed_fr"),
        help="Dossier de sortie FR isolé (défaut : ml/data/processed_fr).",
    )
    parser.add_argument("--val-size", type=float, default=0.15)
    parser.add_argument("--test-size", type=float, default=0.15)
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()


def resolve_smsfr_path(input_path: Path) -> Path:
    """Résout 'smsfr' sans extension quel que soit le répertoire d'exécution."""
    candidates = [
        input_path,
        Path.cwd() / input_path,
        Path(__file__).resolve().parent.parent / input_path,
        Path(__file__).resolve().parent / "data" / input_path.name,
    ]
    for candidate in candidates:
        if candidate.is_file():
            return candidate.resolve()
    raise FileNotFoundError(
        f"Fichier 'smsfr' introuvable : {input_path}. Vérifiez qu'il est dans ml/data/smsfr."
    )


def load_and_validate(path: Path) -> Tuple[pd.DataFrame, Dict[str, object]]:
    """Valide les enregistrements CSV, y compris les textes multilignes."""
    valid_rows: List[Dict[str, str]] = []
    rejected: List[Dict[str, object]] = []
    with path.open("r", encoding="utf-8", errors="replace", newline="") as source:
        reader = csv.reader(source, delimiter=",", quotechar='"', strict=True)
        try:
            header_cols = [column.strip() for column in next(reader)]
        except StopIteration as exc:
            raise ValueError("Le fichier 'smsfr' est vide.") from exc

        if header_cols != EXPECTED_COLS:
            raise ValueError(
                f"En-tête invalide dans 'smsfr'. Attendu : {EXPECTED_COLS}, "
                f"reçu : {header_cols}"
            )

        while True:
            try:
                parsed = next(reader)
            except StopIteration:
                break
            except csv.Error as exc:
                rejected.append(
                    {"line": reader.line_num, "reason": f"csv_error: {exc}"}
                )
                continue

            line_no = reader.line_num
            if not parsed or all(not value.strip() for value in parsed):
                continue
            if len(parsed) != len(EXPECTED_COLS):
                rejected.append(
                    {
                        "line": line_no,
                        "reason": f"bad_column_count ({len(parsed)}/{len(EXPECTED_COLS)})",
                    }
                )
                continue

            row = dict(zip(EXPECTED_COLS, [value.strip() for value in parsed]))
            if not row["id"] or not row["text"]:
                rejected.append({"line": line_no, "reason": "empty_id_or_text"})
                continue

            if row["spam_category"] not in VALID_CATEGORIES:
                rejected.append(
                    {
                        "line": line_no,
                        "reason": f"unknown_category: {row['spam_category']}",
                    }
                )
                continue

            if row["label"].lower() != "spam":
                rejected.append(
                    {"line": line_no, "reason": f"unsupported_label: {row['label']}"}
                )
                continue

            valid_rows.append(row)

    if not valid_rows:
        raise ValueError("Aucune ligne valide trouvée dans 'smsfr'.")

    try:
        source_file = path.resolve().relative_to(
            Path(__file__).resolve().parent.parent
        ).as_posix()
    except ValueError:
        source_file = path.name

    report: Dict[str, object] = {
        "dataset_name": "smsfr",
        "lang": "fr",
        "source_file": source_file,
        "valid_rows_before_dedup": len(valid_rows),
        "rejected_count": len(rejected),
        "rejected_details": rejected,
    }
    return pd.DataFrame(valid_rows), report


def normalize_fr_text(text: str) -> str:
    """Normalise les espaces, la majuscule après ':' et la ponctuation finale."""
    cleaned = re.sub(r"\s+", " ", text).strip()
    cleaned = re.sub(
        r":\s+([a-zàâäéèêëîïôöùûüçœæ])",
        lambda m: f": {m.group(1).upper()}",
        cleaned,
    )
    if re.search(r"[0-9A-Za-zÀ-ÖØ-öø-ÿœæŒÆ]$", cleaned):
        cleaned += "."
    return cleaned


def clean_and_encode(
    df: pd.DataFrame, report: Dict[str, object]
) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """Ajoute les marqueurs FR (lang, sample_uid), nettoie et encode les labels."""
    df = df.copy()
    df["lang"] = "fr"
    df["sample_uid"] = df["id"].apply(lambda x: f"fr_{x}")
    df["text_clean"] = df["text"].apply(normalize_fr_text)

    before = len(df)
    df = df.drop_duplicates(subset=["text_clean", "spam_category"]).reset_index(drop=True)
    report["duplicates_removed"] = before - len(df)
    report["final_rows"] = len(df)

    categories = sorted(df["spam_category"].unique())
    cat_to_id = {cat: idx for idx, cat in enumerate(categories)}
    df["category_id"] = df["spam_category"].map(cat_to_id)
    df["label_id"] = (df["label"].str.lower() == "spam").astype(int)
    return df, cat_to_id


def split_fr(
    df: pd.DataFrame, val_size: float, test_size: float, seed: int
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, str]:
    """Découpe en train/val/test par template_group pour éviter la fuite de modèles."""
    if df["template_group"].nunique() >= 3:
        gss_test = GroupShuffleSplit(n_splits=1, test_size=test_size, random_state=seed)
        train_val_idx, test_idx = next(
            gss_test.split(df, df["category_id"], groups=df["template_group"])
        )
        train_val_df = df.iloc[train_val_idx].reset_index(drop=True)
        test_df = df.iloc[test_idx].reset_index(drop=True)

        rel_val = val_size / (1.0 - test_size)
        gss_val = GroupShuffleSplit(n_splits=1, test_size=rel_val, random_state=seed)
        train_idx, val_idx = next(
            gss_val.split(
                train_val_df,
                train_val_df["category_id"],
                groups=train_val_df["template_group"],
            )
        )
        return (
            train_val_df.iloc[train_idx].reset_index(drop=True),
            train_val_df.iloc[val_idx].reset_index(drop=True),
            test_df,
            "group_shuffle_by_template_group",
        )

    train_val_df = df.sample(frac=1.0 - test_size, random_state=seed)
    test_df = df.drop(train_val_df.index)
    rel_val = val_size / (1.0 - test_size)
    val_df = train_val_df.sample(frac=rel_val, random_state=seed)
    train_df = train_val_df.drop(val_df.index)
    return (
        train_df.reset_index(drop=True),
        val_df.reset_index(drop=True),
        test_df.reset_index(drop=True),
        "random_split_fallback",
    )


def main() -> None:
    args = parse_args()
    resolved_path = resolve_smsfr_path(args.input)
    df_raw, report = load_and_validate(resolved_path)
    df_clean, cat_to_id = clean_and_encode(df_raw, report)
    train_df, val_df, test_df, strategy = split_fr(
        df_clean, args.val_size, args.test_size, args.seed
    )

    args.output.mkdir(parents=True, exist_ok=True)
    train_out = train_df.assign(split="train")
    val_out = val_df.assign(split="val")
    test_out = test_df.assign(split="test")

    train_out.to_csv(args.output / "train_fr.csv", index=False, encoding="utf-8")
    val_out.to_csv(args.output / "val_fr.csv", index=False, encoding="utf-8")
    test_out.to_csv(args.output / "test_fr.csv", index=False, encoding="utf-8")
    pd.concat([train_out, val_out, test_out], ignore_index=True).to_csv(
        args.output / "dataset_fr.csv", index=False, encoding="utf-8"
    )

    report["split_strategy"] = strategy
    report["splits_count"] = {
        "train_fr": len(train_out),
        "val_fr": len(val_out),
        "test_fr": len(test_out),
    }
    report["label_mapping"] = cat_to_id
    (args.output / "validation_report_fr.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print(f"Dataset FR chargé : {resolved_path}")
    print(
        f"Stratégie : {strategy} | train_fr={len(train_out)}, val_fr={len(val_out)}, test_fr={len(test_out)}"
    )


if __name__ == "__main__":
    main()
