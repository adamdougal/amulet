import json
from pathlib import Path
from unittest.mock import ANY, MagicMock, call, patch

import pytest

from amulet.evaluate.run import main
from amulet.experiments import Experiment, ExperimentResult, catch_error

pytestmark = pytest.mark.slow

INPUT_FILE = """\
{"query_id": 1, "query": "mock query 1", "ground_truth": ["1", "2"], "labels": {"label": "yes"}}
{"query_id": 2, "query": "mock query 2", "ground_truth": ["2", "3"], "labels": {"label": "yes"}}
{"query_id": 3, "query": "error", "ground_truth": [], "labels": {"label": "no"}}
"""


class MockExperiment(Experiment):
    @catch_error
    def __call__(self, query: str):
        if query == "error":
            raise Exception("mock error")

        return ExperimentResult(search_result=[{"ResultId": "1"}])


@pytest.fixture(scope="module")
def input_file(evaluation_dir: Path):
    _input_file = evaluation_dir / "input"
    _input_file.write_text(INPUT_FILE)

    return _input_file


@pytest.fixture(scope="module")
def output_dir(evaluation_dir: Path):
    _output_dir = evaluation_dir / "output"

    return _output_dir


@pytest.fixture(scope="module")
def mock_print():
    with patch("amulet.common.azure_ml_logger.print") as mock_print:
        yield mock_print


# This fixture is automatically called, which runs the evaluation
# The scope is set to `module`, so it only runs once for all tests in the file
@pytest.fixture(scope="module", autouse=True)
def run_main(
    input_file: Path, output_dir: Path, example_config_path: Path, mock_print: MagicMock
):
    with patch("amulet.evaluate.run.amulet.experiments") as mock_experiments:
        # given
        mock_experiments.MyExperiment = MockExperiment

        # when
        main(example_config_path, input_file, output_dir)


def test_run_produces_evaluation_outputs(output_dir: Path):
    results = json.loads((output_dir / "evaluation_results.json").read_text())

    assert results == {
        "rows": [
            {
                "outputs.search_result": [{"ResultId": "1"}],
                "outputs.coded_query": "",
                "outputs.query_filter": "",
                "outputs.llm_output": "",
                "outputs.error": "",
                "inputs.query_id": 1,
                "inputs.query": "mock query 1",
                "inputs.labels": {"label": "yes"},
                "inputs.ground_truth": ["1", "2"],
                "outputs.precision.score": 1,
                "outputs.recall.score": 0.5,
                "outputs.f1.score": 0.67,
            },
            {
                "outputs.search_result": [{"ResultId": "1"}],
                "outputs.coded_query": "",
                "outputs.query_filter": "",
                "outputs.llm_output": "",
                "outputs.error": "",
                "inputs.query_id": 2,
                "inputs.query": "mock query 2",
                "inputs.labels": {"label": "yes"},
                "inputs.ground_truth": ["2", "3"],
                "outputs.precision.score": 0,
                "outputs.recall.score": 0.0,
                "outputs.f1.score": 0.0,
            },
            {
                "outputs.search_result": [],
                "outputs.coded_query": "",
                "outputs.query_filter": "",
                "outputs.llm_output": "",
                "outputs.error": "mock error",
                "inputs.query_id": 3,
                "inputs.query": "error",
                "inputs.labels": {"label": "no"},
                "inputs.ground_truth": [],
                "outputs.precision.score": 0,
                "outputs.recall.score": 0.0,
                "outputs.f1.score": 0.0,
            },
        ],
        "metrics": {
            "f1.score": 0.22333333333333336,
            "precision.score": 0.3333333333333333,
            "recall.score": 0.16666666666666666,
        },
        "studio_url": None,
    }


def test_run_generates_html_report(output_dir: Path):
    report = output_dir / "report.html"
    assert report.is_file()


def test_run_generates_aggregated_results(output_dir: Path):
    report = output_dir / "metrics.csv"
    assert report.is_file()


def test_run_prints_metrics(mock_print: MagicMock):
    mock_print.assert_has_calls(
        [
            call("metric:precision.score = 0.3333333333333333", file=ANY),
            call("metric:recall.score = 0.16666666666666666", file=ANY),
            call("metric:f1.score = 0.22333333333333336", file=ANY),
        ]
    )
