import pytest
from azure.ai.evaluation import EvaluationResult
from bs4 import BeautifulSoup

from amulet.config.config import Config
from amulet.report import get_html_report


def test_html_report_generates_header_with_experiment_and_job(
    example_config: Config, mock_evaluation_result: EvaluationResult
):
    # when
    report = get_html_report(example_config, mock_evaluation_result)

    # then
    soup = BeautifulSoup(report, "html.parser")
    header = soup.h1
    assert header and header.text == "My_Experiment - My_Job"


def test_html_report_generates_header_with_experiment_and_without_job(
    mock_evaluation_result: EvaluationResult,
):
    # given
    config = Config.from_yaml("""
experiment:
  class: MyExperiment

pipeline:
  experiment_name: My_Experiment
  subscription_id: my-subscription-id
  resource_group: my-resource-group
  workspace_name: my-workspace
  dataset: azureml:my_dataset@latest
""")

    # when
    report = get_html_report(config, mock_evaluation_result)

    # then
    soup = BeautifulSoup(report, "html.parser")
    header = soup.h1
    assert header and header.text == "My_Experiment"


def test_html_report_generates_checkboxes(
    example_config: Config, mock_evaluation_result: EvaluationResult
):
    # when
    report = get_html_report(example_config, mock_evaluation_result)

    # then
    soup = BeautifulSoup(report, "html.parser")
    inputs = list(soup.body.find_all("input"))

    assert inputs[0].next.strip() == "outputs.search_result"
    assert inputs[1].next.strip() == "outputs.llm_output"
    assert inputs[2].next.strip() == "outputs.error"
    assert inputs[3].next.strip() == "inputs.query_id"
    assert inputs[4].next.strip() == "inputs.query"
    assert inputs[5].next.strip() == "inputs.labels"
    assert inputs[6].next.strip() == "inputs.ground_truth"
    assert inputs[7].next.strip() == "outputs.precision.score"
    assert inputs[8].next.strip() == "outputs.recall.score"
    assert inputs[9].next.strip() == "outputs.f1.score"

    assert inputs[-1]["type"] == "button"
    assert inputs[-1]["value"] == "Hide all"


def test_html_report_generates_table_columns(
    example_config: Config, mock_evaluation_result: EvaluationResult
):
    # when
    report = get_html_report(example_config, mock_evaluation_result)

    # then
    soup = BeautifulSoup(report, "html.parser")
    columns_row = list(soup.table.thead.tr.children)

    assert columns_row[0].text.strip() == "outputs.search_result"
    assert columns_row[1].text.strip() == "outputs.llm_output"
    assert columns_row[2].text.strip() == "outputs.error"
    assert columns_row[3].text.strip() == "inputs.query_id"
    assert columns_row[4].text.strip() == "inputs.query"
    assert columns_row[5].text.strip() == "inputs.labels"
    assert columns_row[6].text.strip() == "inputs.ground_truth"
    assert columns_row[7].text.strip() == "outputs.precision.score"
    assert columns_row[8].text.strip() == "outputs.recall.score"
    assert columns_row[9].text.strip() == "outputs.f1.score"


def test_report_throws_error_if_no_rows(example_config: Config):
    # given
    evaluation_result: EvaluationResult = {
        "rows": [],
        "metrics": {
            "f1.score": 0.5,
            "precision.score": 0.5,
            "recall.score": 0.5,
        },
        "studio_url": None,
    }

    # when
    with pytest.raises(Exception) as e:
        get_html_report(example_config, evaluation_result)

    # then
    assert "Evaluation result is empty" in str(e)


def test_html_report_includes_rows(
    example_config: Config, mock_evaluation_result: EvaluationResult
):
    # when
    report = get_html_report(example_config, mock_evaluation_result)

    # then
    soup = BeautifulSoup(report, "html.parser")
    tbody = soup.table.tbody
    rows = list(tbody.find_all("tr"))
    assert len(rows) == 3

    row = rows[0]
    columns = [child for child in list(row.children)]

    assert columns[0].text.strip() == "['1', '3']"
    assert columns[1].text.strip() == "mock output 1"
    assert columns[2].text.strip() == ""
    assert columns[3].text.strip() == "1"
    assert columns[4].text.strip() == "mock query 1"
    assert (
        columns[5].text.strip() == "{'label1': 'yes', 'label2': 'up', 'label3': True}"
    )
    assert columns[6].text.strip() == "['1', '2']"
    assert columns[7].text.strip() == "0.4"
    assert columns[8].text.strip() == "0.6"
    assert columns[9].text.strip() == "0.48"


def test_html_report_generates_uncondensed_results(
    mock_evaluation_result: EvaluationResult,
):
    # given
    config = Config.from_yaml("""
experiment:
  class: MyExperiment

pipeline:
  experiment_name: My_Experiment
  subscription_id: my-subscription-id
  resource_group: my-resource-group
  workspace_name: my-workspace
  dataset: azureml:my_dataset@latest
  condense_report: false
""")

    # when
    report = get_html_report(config, mock_evaluation_result)

    # then
    soup = BeautifulSoup(report, "html.parser")
    tbody = soup.table.tbody
    rows = list(tbody.find_all("tr"))

    assert rows[0].td.text.strip() == "[{'ResultId': '1'}, {'ResultId': '3'}]"
    assert rows[1].td.text.strip() == "[{'ResultId': '2'}, {'ResultId': '4'}]"


def test_html_report_does_not_condense_if_target_field_missing_from_results(
    example_config: Config,
):
    # given
    evaluation_result: EvaluationResult = {
        "rows": [
            {
                "outputs.search_result": [{"field": "1"}, {"other_field": "3"}],
                "outputs.llm_output": "mock output 1",
                "outputs.error": "",
                "inputs.query_id": 1,
                "inputs.query": "mock query 1",
                "inputs.labels": {
                    "label1": "yes",
                },
                "inputs.ground_truth": ["1", "2"],
                "outputs.precision.score": 0.5,
                "outputs.recall.score": 0.5,
                "outputs.f1.score": 0.5,
            },
            {
                "outputs.search_result": [1, 2, 3],
                "outputs.llm_output": "mock output 1",
                "outputs.error": "",
                "inputs.query_id": 2,
                "inputs.query": "mock query 1",
                "inputs.labels": {
                    "label1": "yes",
                },
                "inputs.ground_truth": ["1", "2"],
                "outputs.precision.score": 0.5,
                "outputs.recall.score": 0.5,
                "outputs.f1.score": 0.5,
            },
            {
                "outputs.search_result": "not a list",
                "outputs.llm_output": "mock output 2",
                "outputs.error": "mock error",
                "inputs.query_id": 3,
                "inputs.query": "mock query 2",
                "inputs.labels": {
                    "label1": "yes",
                },
                "inputs.ground_truth": ["2", "3"],
                "outputs.precision.score": 0.5,
                "outputs.recall.score": 0.5,
                "outputs.f1.score": 0.5,
            },
            {
                # "outputs.search_result": "", no search_result
                "outputs.llm_output": "mock output 2",
                "outputs.error": "mock error",
                "inputs.query_id": 4,
                "inputs.query": "mock query 2",
                "inputs.labels": {
                    "label1": "yes",
                },
                "inputs.ground_truth": ["2", "3"],
                "outputs.precision.score": 0.5,
                "outputs.recall.score": 0.5,
                "outputs.f1.score": 0.5,
            },
        ],
        "metrics": {
            "f1.score": 0.5,
            "precision.score": 0.5,
            "recall.score": 0.5,
        },
        "studio_url": None,
    }

    # when
    report = get_html_report(example_config, evaluation_result)

    # then
    soup = BeautifulSoup(report, "html.parser")
    tbody = soup.table.tbody
    rows = list(tbody.find_all("tr"))

    assert rows[0].td.text.strip() == "[{'field': '1'}, {'other_field': '3'}]"
    assert rows[1].td.text.strip() == "[1, 2, 3]"
    assert rows[2].td.text.strip() == "not a list"
    assert rows[3].td.text.strip() == ""
