import os
import sys

import mlflow

# "MLFLOW_TRACKING_URI" is set-up when running inside an Azure ML Job


def set_tags(tags: dict[str, str]) -> None:
    if os.getenv("MLFLOW_TRACKING_URI"):
        mlflow.set_tags(tags)
    else:
        for name, value in tags.items():
            print(f"tag:{name} = {value}", file=sys.stderr)


def log_metrics(metrics: dict[str, int | float]) -> None:
    for name, value in metrics.items():
        if os.getenv("MLFLOW_TRACKING_URI"):
            if isinstance(value, int | float):
                mlflow.log_metric(name, value)
        else:
            print(f"metric:{name} = {value}", file=sys.stderr)
