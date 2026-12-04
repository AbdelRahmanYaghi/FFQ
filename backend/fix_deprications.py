import pandas as pd

OPTIONS = "Portion Size Options"
SELECTED = "Selected Portion Size"

# Correct portion options for the affected foods
FIXED_OPTIONS = {
    "p1": ["A1 (Sauces)", "A2 (Sauces)", "A3 (Sauces)", ""],
    "p2": ["1 salt shake", ""],
    "p3": ["1 Medium cucumber", ""],
}


def _is_blank(value) -> bool:
    return value is None or value == "" or (isinstance(value, float) and pd.isna(value))


def _fix_p1_selected(value):
    """Normalise e.g. 'A2' or 'A2 (old text)' to 'A2 (Sauces)'."""
    if isinstance(value, str):
        for code in ("A1", "A2", "A3"):
            if code in value:
                return f"{code} (Sauces)"
    return value


def fix_portion_sizes(df: pd.DataFrame) -> pd.DataFrame:
    """Repair old-format portion data for the P-section foods (in place)."""
    df[OPTIONS] = df[OPTIONS].astype(object)

    for food_id, options in FIXED_OPTIONS.items():
        mask = df["food_id"] == food_id
        if not mask.any():
            continue

        df.loc[mask, OPTIONS] = pd.Series(
            [list(options) for _ in range(mask.sum())], index=df.index[mask]
        )

        # Fix the selected value
        if food_id == "p1":
            df.loc[mask, SELECTED] = df.loc[mask, SELECTED].map(_fix_p1_selected)
        else:
            # Only one real choice, so any non-blank selection becomes that choice
            df.loc[mask, SELECTED] = df.loc[mask, SELECTED].map(
                lambda v: v if _is_blank(v) else options[0]
            )

    return df