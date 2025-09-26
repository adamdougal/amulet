import sys
from unittest.mock import MagicMock, call, patch

from pytest import MonkeyPatch

from amulet.common.azure_ml_logger import log_metrics, set_tags


@patch("amulet.common.azure_ml_logger.print")
def test_logger_prints_tags_when_mlflow_not_available(
    mock_print: MagicMock, monkeypatch: MonkeyPatch
):
    # given
    monkeypatch.delenv("MLFLOW_TRACKING_URI", raising=False)

    # when
    set_tags({"tag1": "value1", "tag2": "value2"})

    # then
    mock_print.assert_has_calls(
        [
            call("tag:tag1 = value1", file=sys.stderr),
            call("tag:tag2 = value2", file=sys.stderr),
        ]
    )


@patch("amulet.common.azure_ml_logger.print")
def test_logger_prints_metrics_when_mlflow_not_available(
    mock_print: MagicMock, monkeypatch: MonkeyPatch
):
    # given
    monkeypatch.delenv("MLFLOW_TRACKING_URI", raising=False)

    # when
    log_metrics({"metric1": 1, "metric2": 2})

    # then
    mock_print.assert_has_calls(
        [
            call("metric:metric1 = 1", file=sys.stderr),
            call("metric:metric2 = 2", file=sys.stderr),
        ]
    )


@patch("amulet.common.azure_ml_logger.mlflow")
def test_logger_sets_tags_when_mlflow_available(
    mock_mlflow: MagicMock, monkeypatch: MonkeyPatch
):
    # given
    monkeypatch.setenv("MLFLOW_TRACKING_URI", "mock-uri")

    # when
    set_tags({"tag1": "value1", "tag2": "value2"})

    # then
    mock_mlflow.set_tags.assert_called_once_with({"tag1": "value1", "tag2": "value2"})


@patch("amulet.common.azure_ml_logger.mlflow")
def test_logger_logs_metrics_when_mlflow_available(
    mock_mlflow: MagicMock, monkeypatch: MonkeyPatch
):
    # given
    monkeypatch.setenv("MLFLOW_TRACKING_URI", "mock-uri")

    # when
    log_metrics({"tag1": 1, "tag2": 2})

    # then
    mock_mlflow.log_metric.assert_has_calls(
        [
            call("tag1", 1),
            call("tag2", 2),
        ]
    )
