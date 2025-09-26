from csv import DictReader
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from azure.ai.evaluation._model_configurations import EvaluationResult

from amulet.report import save_aggregated_metrics


def test_save_aggregated_metrics_creates_csv_file(
    mock_evaluation_result: EvaluationResult, tmp_path: Path
):
    # given
    file = tmp_path / "output.csv"

    # when
    save_aggregated_metrics(mock_evaluation_result, file)

    # then
    assert file.is_file()


def test_save_aggregated_metrics_calculates_correct_number_of_rows(
    mock_evaluation_result: EvaluationResult, tmp_path: Path
):
    # given
    file = tmp_path / "output.csv"

    # when
    save_aggregated_metrics(mock_evaluation_result, file)

    # then
    with open(file) as f:
        reader = DictReader(f)
        rows = list(reader)

    assert len(rows) == 5  # One row for each permutation of labels in the results


def test_save_aggregated_metrics_results_includes_headers(
    mock_evaluation_result: EvaluationResult, tmp_path: Path
):
    # given
    file = tmp_path / "output.csv"

    # when
    save_aggregated_metrics(mock_evaluation_result, file)

    # then
    with open(file) as f:
        reader = DictReader(f)
        rows = list(reader)

    assert len(rows) > 0

    headers = list(rows[0].keys())

    assert sorted(headers) == [
        "",
        "f1.score",
        "percentage",
        "precision.score",
        "recall.score",
    ]


@pytest.mark.parametrize(
    "label,values",
    [
        ("label1.no", ["67", "0.3", "0.6", "0.28"]),
        ("label1.yes", ["33", "0.4", "0.6", "0.48"]),
        ("label2.down", ["33", "0.1", "0.9", "0.18"]),
        ("label2.up", ["67", "0.45", "0.45", "0.42"]),
        ("label3.True", ["100", "0.33", "0.6", "0.34"]),
        # percentage, precsion, recall, f1
    ],
)
def test_save_aggregated_metrics_calculates_metrics(
    mock_evaluation_result: EvaluationResult,
    tmp_path: Path,
    label: str,
    values: list[str],
):
    # given
    file = tmp_path / "output.csv"

    # when
    save_aggregated_metrics(mock_evaluation_result, file)

    # then
    with open(file) as f:
        reader = DictReader(f)
        rows = list(reader)

    filtered_rows = [row for row in rows if row[""] == label]

    assert len(filtered_rows) == 1

    row = filtered_rows[0]

    assert row["percentage"] == values[0]
    assert row["precision.score"] == values[1]
    assert row["recall.score"] == values[2]
    assert row["f1.score"] == values[3]


@patch("amulet.report.aggregate.logger")
def test_no_report_if_no_results(mock_logger: MagicMock, tmp_path: Path):
    # given
    file = tmp_path / "output.csv"
    results: EvaluationResult = {
        "rows": [],
        "metrics": {},
        "studio_url": None,
    }

    # when
    save_aggregated_metrics(results, file)

    # then
    assert not file.exists()
    mock_logger.warning.assert_called_once_with(
        "Error saving aggregated metrics: %s", "No rows found in results"
    )


@patch("amulet.report.aggregate.logger")
def test_no_report_if_no_query_id(mock_logger: MagicMock, tmp_path: Path):
    # given
    file = tmp_path / "output.csv"
    results: EvaluationResult = {
        "rows": [
            {
                "outputs.search_result": [{"ResultId": "1"}, {"ResultId": "3"}],
                "outputs.llm_output": "mock output 1",
                "outputs.error": "",
                "inputs.query": "mock query 1",
                "inputs.labels": {
                    "label1": "yes",
                    "label2": "up",
                    "label3": True,
                },
                "inputs.ground_truth": ["1", "2"],
                "outputs.precision.score": 0.4,
                "outputs.recall.score": 0.6,
                "outputs.f1.score": 0.48,
            }
        ],
        "metrics": {
            "outputs.precision.score": 0.4,
            "outputs.recall.score": 0.6,
            "outputs.f1.score": 0.48,
        },
        "studio_url": None,
    }

    # when
    save_aggregated_metrics(results, file)

    # then
    assert not file.exists()
    mock_logger.warning.assert_called_once_with(
        "Error saving aggregated metrics: %s", "inputs.query_id not found in results"
    )


@patch("amulet.report.aggregate.logger")
def test_no_report_if_no_labels(mock_logger: MagicMock, tmp_path: Path):
    # given
    file = tmp_path / "output.csv"
    results: EvaluationResult = {
        "rows": [
            {
                "outputs.search_result": [{"ResultId": "1"}, {"ResultId": "3"}],
                "outputs.llm_output": "mock output 1",
                "outputs.error": "",
                "inputs.query_id": 1,
                "inputs.query": "mock query 1",
                "inputs.ground_truth": ["1", "2"],
                "outputs.precision.score": 0.4,
                "outputs.recall.score": 0.6,
                "outputs.f1.score": 0.48,
            }
        ],
        "metrics": {
            "outputs.precision.score": 0.4,
            "outputs.recall.score": 0.6,
            "outputs.f1.score": 0.48,
        },
        "studio_url": None,
    }

    # when
    save_aggregated_metrics(results, file)

    # then
    assert not file.exists()
    mock_logger.warning.assert_called_once_with(
        "Error saving aggregated metrics: %s", "inputs.labels not found in results"
    )
