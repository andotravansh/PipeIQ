import pandas as pd
import pytest
from core import storage


def test_experiment_storage_and_duplicate_guard(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "DB_PATH", tmp_path / "pipeiq_test.db")
    record = {"experiment_id": "EXP-001", "material": "PVC", "diameter_mm": 20,
              "length_m": 2, "temperature_c": 20, "flow_lpm": 5,
              "inlet_pressure_kpa": 150, "outlet_pressure_kpa": 145,
              "observation_notes": "student measurement"}
    storage.add_experiment(record)
    frame = storage.list_experiments()
    assert len(frame) == 1
    assert frame.iloc[0]["experiment_id"] == "EXP-001"
    with pytest.raises(Exception):
        storage.add_experiment(record)


def test_csv_import_requires_expected_columns(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "DB_PATH", tmp_path / "pipeiq_import.db")
    with pytest.raises(ValueError):
        storage.import_experiments(pd.DataFrame({"experiment_id": ["EXP-1"]}))


def test_csv_import_stores_actual_user_rows(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "DB_PATH", tmp_path / "pipeiq_import.db")
    frame = pd.DataFrame([{"experiment_id": "EXP-CSV", "material": "Copper", "diameter_mm": 15,
                           "length_m": 1.5, "temperature_c": 22, "flow_lpm": 4,
                           "inlet_pressure_kpa": 110, "outlet_pressure_kpa": 106,
                           "observation_notes": "imported from lab CSV"}])
    count, errors = storage.import_experiments(frame)
    assert count == 1
    assert errors == []
    assert storage.list_experiments().iloc[0]["experiment_id"] == "EXP-CSV"
