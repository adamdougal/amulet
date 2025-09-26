# Evaluation

## Azure AI Evaluation SDK

The evaluation framework uses the [Azure AI Evaluation SDK](https://learn.microsoft.com/en-us/azure/ai-studio/how-to/develop/evaluate-sdk) to perform search evaluation.
The package includes an `evaluate()` function which performs evaluation on a given dataset, calculates metrics, and generates aggregated results.

```py
result = evaluate(
    data=input_file,
    target=experiment,
    evaluators={
        "precision": PrecisionEvaluator(),
        "recall": RecallEvaluator(),
        "f1": F1Evaluator(),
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
```

### `data`

The dataset to use for the evaluation. Either a JSON lines or CSV file.

### `target`

A function that will be called for each row in the dataset.
This is where the search takes place; the results of which will be used in conjunction with the dataset to calculate the overall evaluation metrics.

### `evaluators`

A mapping where the key is the evaluator name, and the value is a function that will be used to calculate the evaluator's metric(s).
The arguments passed to the evaluator are determined by the `column_mapping` in the [`evaluator_config`](#evaluator_config).

### `evaluator_config`

A mapping that determines how values are passed to each evaluator.

The key of the mapping is the name of the evaluator (from [`evaluators`](#evaluators)) that the corresponding column mapping will apply to.
Use `default` to apply the mapping to all evaluators.

For the column mapping itself, each key is the name of the argument that will be passed to the evaluator, and the value is where the argument will be sourced from.

The syntax is `${data.ARG}` to fetch the value directly from the dataset, and `${target.ARG}` to fetch the value from the result of calling the [`target`](#target) function.

### `output_path`

The location to save the evaluation results.
This can either be a file or a directory.

## Evaluation pipeline

The repository includes an evaluation pipeline for running search and evaluation in AML.
It is used to run search for each query in a given dataset, then compare each search result against a ground truth to calculate evaluation metrics.

### Datasets

TBD

### New Experiments

To create a new experiment, run the following command:

```bash
make experiment
```

The command will prompt for the name of the new experiment, which must be a valid Python identifier (e.g. `MyNewExperiment`).
This will create a new experiment in the [`src/amulet/experiments/`](/src/amulet/experiments/) directory.

To use the new experiment, add the experiment name to the config file (see [below](#config-file)):

```yaml
experiment:
  class: MyNewExperiment
  ...
```

### Running the pipeline

The repository includes a script for launching the pipeline in AML, with parameters passed to the pipeline via a configuration file.

#### Config file

The config file contains all parameters used both for launching the pipeline and for the search experiment within the pipeline.
[`config.example.yaml`](/config.example.yaml) can be copied and used as an example to see which parameters can be set.

> To take advantage of the YAML [schema](/config.schema.json) validation within VS Code, the config file should begin with `config` and use the `.yml` or `.yaml` file extension. For example: `config.dev.yaml`.

Datasets can be set within the config file using either a local file or a data asset uploaded to AML. For example:

```text
/path/to/my_dataset.txt # Absolute path

./my_dataset.txt # Relative path, relative to the config file directory

azureml:my_dataset:1 # Use version 1 of the `my_dataset` data asset registered in AML

azureml:my_dataset@latest # Use the latest version of the `my_dataset` data asset registered in AML
```

#### Script

```bash
./aml/scripts/evaluation.sh
```

The config file defaults to `config.yaml` in the current working directory, however a different config file can be used using `--config-file/-c`. For example:

```bash
./aml/scripts/evaluation.sh -c ./config.dev.yaml
```

For convenience, the script can also be run using the Makefile, if the default `config.yaml` file is used.

```bash
# Run the evaluation, using ./config.yaml
make evaluate
```

### Running locally

The evaluation can also be run locally, by providing the input dataset as a local path.
The results of the evaluation will be saved to a local directory, and will not be tracked in AML.

```bash
uv run python -m amulet.evaluate.run -i ./path/to/dataset.jsonl
```
