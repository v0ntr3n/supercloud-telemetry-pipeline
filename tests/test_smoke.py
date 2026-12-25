"""Lightweight import and utility smoke tests for supercloud-telemetry-pipeline."""

import importlib
import pandas as pd
import pytest

from src import (
    BIN_SIZE_SECONDS,
    STATE_COMPLETED,
    PipelineConfig,
    bin_to_timestamp,
    extract_node_ids,
    parse_timestamp,
    timestamp_to_bin,
    validate_job_lifecycle,
)
from src.utils import safe_divide


@pytest.mark.parametrize(
    "module_name",
    [
        "src",
        "src.config",
        "src.logger",
        "src.utils",
        "src.phase0_loader",
        "src.phase0_sampler",
        "src.phase1_cpu_processor",
        "src.phase1_gpu_processor",
        "src.phase1_job_features",
        "src.phase1_node_joiner",
        "src.phase1_system_state",
    ],
)
def test_module_imports(module_name):
    mod = importlib.import_module(module_name)
    assert mod is not None


def test_config_and_time_helpers():
    cfg = PipelineConfig(input_dir="data", output_dir="out")
    assert cfg.slurm_log_path == "data/slurm-log.csv"
    assert cfg.node_data_path == "data/node-data.csv"
    assert STATE_COMPLETED == 3
    assert BIN_SIZE_SECONDS == 300

    ts = parse_timestamp(1_627_892_700)
    b = timestamp_to_bin(ts)
    assert bin_to_timestamp(b) == ts


def test_node_extraction_and_lifecycle_validation():
    assert extract_node_ids("['n1', 'n2']") == ["n1", "n2"]
    assert extract_node_ids("") == []

    df = pd.DataFrame(
        {
            "time_submit": [100, 200],
            "time_start": [110, 150],
            "time_end": [150, 250],
        }
    )
    valid = validate_job_lifecycle(df)
    assert len(valid) == 1

    res = safe_divide(pd.Series([10.0, 5.0]), pd.Series([2.0, 0.0]), fill_value=-1.0)
    assert res.tolist() == [5.0, -1.0]


def test_parquet_roundtrip(tmp_path):
    path = tmp_path / "sample.parquet"
    df = pd.DataFrame({"bin_idx": [1, 2], "active_jobs": [10, 20]})
    df.to_parquet(path, index=False)
    loaded = pd.read_parquet(path)
    pd.testing.assert_frame_equal(df, loaded)
