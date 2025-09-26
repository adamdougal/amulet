import os
from copy import deepcopy
from html import escape
from pathlib import Path
from textwrap import dedent

from azure.ai.evaluation import EvaluationResult
from tabulate import tabulate

from amulet.config import Config


def extract_ids(search_results: list[dict], target_field: str) -> list:
    if not isinstance(search_results, list):
        return search_results

    results = []

    for result in search_results:
        if not isinstance(result, dict):
            return search_results

        if target_field not in result:
            return search_results

        results.append(result[target_field])

    return results


def condense_search_results(rows: list[dict], target_field: str) -> list[dict]:
    rows = deepcopy(rows)

    for row in rows:
        if "outputs.search_result" in row:
            row["outputs.search_result"] = extract_ids(
                row["outputs.search_result"], target_field
            )

    return rows


def get_html_report(config: Config, results: EvaluationResult) -> str:
    run_name = config.pipeline.experiment_name
    job_name = config.pipeline.job_name or os.getenv("AZUREML_RUN_ID")
    if job_name:
        run_name += f" - {job_name}"

    assets_path = Path(__file__).parent / "assets"

    rows = results["rows"]

    if config.pipeline.condense_report:
        rows = condense_search_results(rows, config.experiment.target_field)

    if len(rows) == 0:
        raise Exception("Evaluation result is empty")

    fields = list(rows[0].keys())  # Assume each row has the same fields

    # Disable numparse to have consistent HTML for all columns
    table_html = tabulate(rows, headers="keys", tablefmt="html", disable_numparse=True)
    styles: str = "".join(
        [
            "\n".join(["<style>", assets_path.joinpath(p).read_text(), "</style>"])
            for p in ["html_report.skeleton.css", "html_report.css"]
        ]
    )
    # Checkboxes, javascript function and change in HTML to be able to hide/show columns
    checkboxes = "".join(
        [
            f'<input type="checkbox" checked data-column="#column-{i}"> {col} '
            for i, col in enumerate(fields)
        ]
    )
    scripts = "".join(
        [
            "\n".join(["<script>", assets_path.joinpath(p).read_text(), "</script>"])
            for p in ["html_report.js"]
        ]
    )
    for i in range(len(fields)):
        table_html = table_html.replace("<th>", f"<th id=column-{i}>", 1)
    html = dedent(
        f"""
        <!DOCTYPE html>
        <html>
        <head>
          <title>{escape(run_name)}</title>
          {styles}
        </head>
        <body>
          <h1>{escape(run_name)}</h1>
          {checkboxes}
          <input type='button' value="Hide all" id="uncheckButton" />
          {table_html}
          <script src="https://code.jquery.com/jquery-3.7.1.min.js"
                  integrity="sha384-1H217gwSVyLSIfaLxHbE7dRb3v4mYCKbpQvzx0cegeju1MVsGrX5xXxAvs/HgeFs"
                  crossorigin="anonymous"></script>
          {scripts}
        </body>
        </html>
        """
    )
    return html.lstrip("\n")
