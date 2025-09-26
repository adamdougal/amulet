# AMULET

Azure Machine-learning Unified Evaluation Toolkit

This module includes an evaluation pipeline for running search and evaluation in AML. It is used to run search for each
query in a given dataset, then compare each search result against a ground truth to calculate evaluation metrics.

## Pre-requisites

Before running the evaluation pipeline, make sure you have the following in place:

### Azure resources

- An Azure subscription with contributor access to the resource group you plan to use.
- An [Azure Machine Learning workspace](https://learn.microsoft.com/azure/machine-learning/) with a compute target
  capable of running evaluation jobs.
- An [Azure OpenAI](https://learn.microsoft.com/azure/ai-services/openai/) resource with deployed chat and embedding
  models.
- An [Azure AI Search](https://learn.microsoft.com/azure/search/) service containing the indexes you want to evaluate.
- Any datasets you plan to evaluate registered as Azure ML data assets or accessible from local paths.

### Local development tools

- Git for cloning the repository.
- Docker and VS Code with the Dev Containers extension (recommended workflow) **or** a local environment with:
  - Python 3.12+
  - [uv](https://docs.astral.sh/uv/) 0.8 or later
  - GNU Make
- [Azure CLI](https://learn.microsoft.com/cli/azure/) authenticated to the same subscription, required for the AML 
  pipeline script.

## How to use

First you need to create a configuration file and define a new experiment.

### Create config file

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

### Define new experiment

To create a new experiment, run the following command:

```bash
make experiment
```

The command will prompt for the name of the new experiment, which must be a valid Python identifier
(e.g. `MyNewExperiment`). This will create a new experiment in the [`src/amulet/experiments/`](/src/amulet/experiments/)
directory.

To use the new experiment, add the experiment name to the config file (see [above](#create-config-file)):

```yaml
experiment:
  class: MyNewExperiment
  ...
```

### Running the experiment

The repository includes a script for launching the pipeline in AML, with parameters passed to the pipeline via a
configuration file.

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

## Contributing

### Dev Container

We’re using [Dev Containers](https://code.visualstudio.com/docs/devcontainers/containers) to provide a consistent,
ready-to-use development environment for this project. By using a Dev container, we ensure that everyone on the team has
the same tools, dependencies, and configurations, regardless of their local setup.

The Dev container configuration can be found in the [.devcontainer/](.devcontainer/) directory. If you need to add a new
dependency or VS Code extension then please configure it here.

To open the project in the Dev Container, follow these steps:

1. Ensure you have the following installed:
    - [VS Code](https://code.visualstudio.com/)
    - [VS Code Dev Containers Extension](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers)
    - [Docker](https://www.docker.com/)
2. Clone and open the project in VS Code
3. Reopen in the Dev Container by:
    1. Press `Ctrl+Shift+P`
    2. Search for and select "Dev Containers: Reopen in Container"
4. Wait for the setup to complete

### Make

A [Makefile](Makefile) is a simple way to automate tasks. It defines a set of rules and commands that can be run by the
make utility to perform common tasks like building, testing, cleaning, or deploying projects. Makefiles are particularly
useful for ensuring consistency, reducing manual effort and avoiding the need to remember long commands.

To see the tasks available run:

```bash
make help
```

### uv

uv is a package manager for Python that allows developers to manage dependencies, create virtual environments and
package their projects for distribution.

uv is set up for you in the devcontainer, but should you need to set this up manually you can run:

```bash
make setup
```

Dependencies for different environments (dev, test etc.) can be managed by creating groups in the
[pyproject.toml](pyproject.toml) file. You can manually edit the file to add the required dependency or run:

```bash
uv add <package-name>
```

You can then install this dependency by running:

```bash
make install
```

For more information on uv, see [https://docs.astral.sh/uv](https://docs.astral.sh/uv).

### Pre-Commit

[Pre-Commit](https://pre-commit.com/) is a framework for managing and maintaining Git hooks. It helps automate checks on
the codebase before changes are committed. This ensures code quality, enforces style guidelines, and catches common
issues early—saving time during code reviews or status checks.

Pre-Commit is installed automatically within the Dev Container, but should you need to set this up manually you can run:

```bash
make setup
```

Configuration for Pre-Commit can be found in the [.pre-commit-config.yaml](.pre-commit-config.yaml) file.
