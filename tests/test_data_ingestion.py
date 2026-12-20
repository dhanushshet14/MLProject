from pathlib import Path

import pandas as pd

from src.components import data_ingestion


def test_ingestion_reads_dataset_from_project_when_run_elsewhere(monkeypatch, tmp_path):
    source = pd.DataFrame({"score": [1]})
    read_path = {}
    monkeypatch.chdir(tmp_path)

    def fake_read_csv(path):
        read_path["path"] = Path(path)
        return source

    monkeypatch.setattr(data_ingestion.pd, "read_csv", fake_read_csv)
    monkeypatch.setattr(
        data_ingestion,
        "train_test_split",
        lambda frame, **kwargs: (frame, frame),
    )

    data_ingestion.DataIngestion().initiate_data_ingestion()

    assert read_path["path"] == (
        Path(data_ingestion.__file__).resolve().parents[2]
        / "notebook"
        / "data"
        / "stud.csv"
    )
