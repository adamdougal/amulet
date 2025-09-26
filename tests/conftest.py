from pathlib import Path

import pytest
from azure.ai.evaluation import EvaluationResult

from amulet.config import Config


@pytest.fixture(scope="session")
def example_config_path():
    return (Path(__file__) / ".." / ".." / "config.example.yaml").resolve()


@pytest.fixture(scope="session")
def example_config(example_config_path: Path):
    return Config.from_file(example_config_path)


@pytest.fixture(scope="session")
def evaluation_dir(tmp_path_factory: pytest.TempPathFactory):
    return tmp_path_factory.mktemp("evaluation")


@pytest.fixture
def mock_evaluation_result() -> EvaluationResult:
    return {
        "rows": [
            {
                "outputs.search_result": [{"ResultId": "1"}, {"ResultId": "3"}],
                "outputs.llm_output": "mock output 1",
                "outputs.error": "",
                "inputs.query_id": 1,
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
            },
            {
                "outputs.search_result": [{"ResultId": "2"}, {"ResultId": "4"}],
                "outputs.llm_output": "mock output 2",
                "outputs.error": "mock error",
                "inputs.query_id": 2,
                "inputs.query": "mock query 2",
                "inputs.ground_truth": ["2", "3"],
                "inputs.labels": {
                    "label1": "no",
                    "label2": "up",
                    "label3": True,
                },
                "outputs.precision.score": 0.5,
                "outputs.recall.score": 0.3,
                "outputs.f1.score": 0.37,
            },
            {
                "outputs.search_result": [{"ResultId": "3"}, {"ResultId": "5"}],
                "outputs.llm_output": "mock output 3",
                "outputs.error": "",
                "inputs.query_id": 3,
                "inputs.query": "mock query 3",
                "inputs.ground_truth": ["3", "5", "6"],
                "inputs.labels": {
                    "label1": "no",
                    "label2": "down",
                    "label3": True,
                },
                "outputs.precision.score": 0.1,
                "outputs.recall.score": 0.9,
                "outputs.f1.score": 0.18,
            },
        ],
        "metrics": {
            "precision.score": 0.3333333333333333,
            "recall.score": 0.6,
            "f1.score": 0.3433333333333333,
        },
        "studio_url": None,
    }
