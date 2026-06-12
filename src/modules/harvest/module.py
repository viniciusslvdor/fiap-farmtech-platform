from __future__ import annotations

import pandas as pd


class HarvestModule:
    def by_crop(self, yield_df: pd.DataFrame) -> pd.DataFrame:
        """Agrupa produtividade por cultura."""
        if yield_df.empty or "Crop" not in yield_df.columns:
            return pd.DataFrame()

        return (
            yield_df.groupby("Crop", as_index=False)
            .agg(
                avg_yield=("yield", "mean"),
                avg_precipitation=("precipitation", "mean"),
                avg_temperature=("temperature", "mean"),
            )
            .sort_values("avg_yield", ascending=False)
        )
