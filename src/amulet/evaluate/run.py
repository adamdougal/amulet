import argparse
from pathlib import Path

from azure.ai.evaluation import EvaluationResult, evaluate

import amulet.experiments
from amulet.common.azure_ml_logger import log_metrics
from amulet.config import Config
from amulet.evaluate.evaluators import F1Evaluator, PrecisionEvaluator, RecallEvaluator
from amulet.experiments import Experiment
from amulet.report import get_html_report, save_aggregated_metrics


def save_html_report(config: Config, result: EvaluationResult, file: Path):
    html = get_html_report(config, result)
    file.write_text(html)

    print(f"Report saved to {file}")


def main(config_file: Path, input_file: Path, output_dir: Path):
    config = Config.from_file(config_file)

    ExperimentClass: type[Experiment] = getattr(
        amulet.experiments, config.experiment.class_
    )
    experiment = ExperimentClass(str(config_file))

    output_dir.mkdir(exist_ok=True, parents=True)

    result = evaluate(
        data=input_file,
        target=experiment,
        evaluators={
            "precision": PrecisionEvaluator(
                target_field=config.experiment.target_field
            ),
            "recall": RecallEvaluator(target_field=config.experiment.target_field),
            "f1": F1Evaluator(target_field=config.experiment.target_field),
        },
        evaluator_config={
            "default": {
                "column_mapping": {
                    "query": "${data.query}",
                    "search_result": "${target.search_result}",
                    "ground_truth": "${data.ground_truth}",
                }
            }
        },
        output_path=output_dir,
    )

    save_html_report(config, result, output_dir / "report.html")
    save_aggregated_metrics(result, output_dir / "metrics.csv")
    log_metrics(result["metrics"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    parser.add_argument(
        "--config-file",
        "-c",
        type=Path,
        help="The path to the config file.",
        default="./config.yaml",
    )
    parser.add_argument(
        "--input-file",
        "-i",
        type=Path,
        help="The path to the input file dataset containing the search queries and ground truths.",
        required=True,
        default=argparse.SUPPRESS,
    )
    parser.add_argument(
        "--output-dir",
        "-o",
        type=Path,
        help="The directory to save the evaluation results.",
        default="./outputs",
    )

    args = parser.parse_args()

    main(**vars(args))
