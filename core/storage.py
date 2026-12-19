"""SQLite persistence for experiments and saved configurations."""
from __future__ import annotations
import json
import os
import sqlite3
from pathlib import Path
from datetime import datetime, timezone
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = Path(os.environ.get("PIPEIQ_DB_PATH", PROJECT_ROOT / "data" / "pipeiq.db"))


def _connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("""CREATE TABLE IF NOT EXISTS experiments (
        id INTEGER PRIMARY KEY AUTOINCREMENT, experiment_id TEXT NOT NULL,
        material TEXT NOT NULL, diameter_mm REAL NOT NULL, length_m REAL NOT NULL,
        temperature_c REAL NOT NULL, flow_lpm REAL NOT NULL,
        inlet_pressure_kpa REAL NOT NULL, outlet_pressure_kpa REAL NOT NULL,
        observation_notes TEXT DEFAULT '', created_utc TEXT NOT NULL,
        UNIQUE(experiment_id)
    )""")
    conn.execute("""CREATE TABLE IF NOT EXISTS saved_configs (
        id INTEGER PRIMARY KEY AUTOINCREMENT, config_name TEXT NOT NULL,
        config_json TEXT NOT NULL, created_utc TEXT NOT NULL
    )""")
    conn.commit()
    return conn


def add_experiment(record: dict) -> None:
    experiment_id = str(record.get("experiment_id", "")).strip()
    material = str(record.get("material", "")).strip()
    if not experiment_id:
        raise ValueError("Experiment ID cannot be blank.")
    if not material:
        raise ValueError("Pipe material cannot be blank.")
    diameter = float(record["diameter_mm"])
    length = float(record["length_m"])
    temperature = float(record["temperature_c"])
    flow = float(record["flow_lpm"])
    inlet = float(record["inlet_pressure_kpa"])
    outlet = float(record["outlet_pressure_kpa"])
    numeric = [diameter, length, temperature, flow, inlet, outlet]
    if not all(pd.notna(v) and abs(v) != float("inf") for v in numeric):
        raise ValueError("Experiment fields must be finite numeric values.")
    if diameter <= 0 or length <= 0 or flow < 0 or inlet < 0 or outlet < 0:
        raise ValueError("Diameter and length must be positive; flow and pressures must be non-negative.")
    if not 0 <= temperature <= 100:
        raise ValueError("Water-property validation supports experiment temperatures from 0 to 100 °C.")
    if inlet < outlet:
        raise ValueError("Outlet pressure cannot exceed inlet pressure for this straight-pipe pressure-drop record.")
    with _connect() as conn:
        conn.execute("""INSERT INTO experiments
            (experiment_id, material, diameter_mm, length_m, temperature_c, flow_lpm,
             inlet_pressure_kpa, outlet_pressure_kpa, observation_notes, created_utc)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (experiment_id, material, diameter, length, temperature, flow,
             inlet, outlet,
             record.get("observation_notes", ""), datetime.now(timezone.utc).isoformat()))


def list_experiments() -> pd.DataFrame:
    with _connect() as conn:
        return pd.read_sql_query("SELECT * FROM experiments ORDER BY id DESC", conn)


def import_experiments(frame: pd.DataFrame) -> tuple[int, list[str]]:
    required = {"experiment_id", "material", "diameter_mm", "length_m", "temperature_c",
                "flow_lpm", "inlet_pressure_kpa", "outlet_pressure_kpa"}
    missing = required - set(frame.columns)
    if missing:
        raise ValueError("CSV is missing required columns: " + ", ".join(sorted(missing)))
    imported, errors = 0, []
    for index, row in frame.iterrows():
        try:
            add_experiment({k: row[k] for k in required} | {"observation_notes": row.get("observation_notes", "")})
            imported += 1
        except Exception as exc:
            errors.append(f"Row {index + 2}: {exc}")
    return imported, errors


def save_configuration(name: str, config: dict) -> None:
    with _connect() as conn:
        conn.execute("INSERT INTO saved_configs (config_name, config_json, created_utc) VALUES (?, ?, ?)",
                     (name, json.dumps(config, sort_keys=True), datetime.now(timezone.utc).isoformat()))


def list_configurations() -> pd.DataFrame:
    with _connect() as conn:
        return pd.read_sql_query("SELECT id, config_name, created_utc FROM saved_configs ORDER BY id DESC", conn)
