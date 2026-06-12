from __future__ import annotations

import pandas as pd


class FarmManagementModule:
    def summarize(self, farm_df: pd.DataFrame) -> pd.DataFrame:
        """Agrupa e resume dados de gestão agrícola por cultura."""
        if farm_df.empty or "Cultura" not in farm_df.columns:
            return pd.DataFrame()

        if "area_m2" not in farm_df.columns or "Qtd Total" not in farm_df.columns:
            return pd.DataFrame()

        return (
            farm_df.groupby("Cultura", as_index=False)
            .agg(
                total_area=("area_m2", "sum"),
                total_insumo=("Qtd Total", "sum"),
            )
            .sort_values("total_area", ascending=False)
        )
