import logging
import re
from pathlib import Path

import pandas as pd
from azure.ai.evaluation import EvaluationResult

logger = logging.getLogger(__name__)


def percentage(vals, total: int) -> int:
    return round(len(vals) / total * 100)


def save_aggregated_metrics(result: EvaluationResult, file: Path | str) -> None:
    try:
        if (total := len(result["rows"])) == 0:
            raise Exception("No rows found in results")

        rows_df = pd.DataFrame.from_dict(result["rows"])

        for row in ("inputs.labels", "inputs.query_id"):
            if row not in rows_df:
                raise Exception(f"{row} not found in results")

        normalized_labels = pd.json_normalize(rows_df["inputs.labels"]).rename(
            columns=lambda x: f"labels.{x}"
        )

        report = pd.concat((rows_df, normalized_labels), axis=1)

        target_metrics = list(result["metrics"].keys())
        target_metrics_columns = [f"outputs.{metric}" for metric in target_metrics]

        all_results = pd.DataFrame()

        for label in normalized_labels.columns:
            mean_metrics = (
                report.groupby(label)[target_metrics_columns].agg(["mean"]).round(2)
            )

            percentage_metrics = report.groupby(label)["inputs.query_id"].agg(
                [lambda x: percentage(x, total)]
            )

            mean_metrics.columns = target_metrics
            percentage_metrics.columns = ["percentage"]

            aux = pd.concat([percentage_metrics, mean_metrics], axis=1)
            aux.index = [
                # Remove the "labels." prefix that was added earlier
                re.sub(r"^labels.", "", aux.index.name) + "." + str(i)
                for i in aux.index.values
            ]

            all_results = pd.concat((all_results, aux))

        all_results.to_csv(file)
    except Exception as e:
        logger.warning("Error saving aggregated metrics: %s", str(e))
