"""Configuration for RecipeRoute table references and Databricks SQL access."""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class AppConfig:
    """Runtime configuration kept in one place for app and SQL rendering."""

    catalog: str = "workspace"
    schema: str = "reciperoute"
    databricks_warehouse_id: str | None = None
    use_local_demo: bool = False

    @classmethod
    def from_env(cls) -> "AppConfig":
        use_local_demo = _is_truthy(os.getenv("RECIPEROUTE_LOCAL_DEMO"))

        return cls(
            catalog=os.getenv("RECIPEROUTE_CATALOG", "workspace"),
            schema=os.getenv("RECIPEROUTE_SCHEMA", "reciperoute"),
            databricks_warehouse_id=os.getenv("DATABRICKS_WAREHOUSE_ID"),
            use_local_demo=use_local_demo,
        )

    @property
    def schema_name(self) -> str:
        return f"{self.catalog}.{self.schema}"

    def table(self, name: str) -> str:
        return f"{self.schema_name}.{name}"

    @property
    def warehouse_http_path(self) -> str | None:
        if not self.databricks_warehouse_id:
            return None
        return f"/sql/1.0/warehouses/{self.databricks_warehouse_id}"

    def configuration_error(self) -> str | None:
        if self.use_local_demo:
            return None
        if self.databricks_warehouse_id:
            return None
        return (
            "Databricks SQL mode requires DATABRICKS_WAREHOUSE_ID. Attach a SQL "
            "Warehouse resource to the Databricks App with resource key "
            "'sql-warehouse'. Set RECIPEROUTE_LOCAL_DEMO=true only for the local "
            "SQLite demo."
        )


def _is_truthy(value: str | None) -> bool:
    return (value or "").strip().lower() in {"1", "true", "yes"}
