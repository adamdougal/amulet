from pathlib import Path

import pytest

from amulet.config import Config
from amulet.exceptions import ConfigValidationException

CONFIG_INVALID_YAML = """
- invalid
yaml
"""


CONFIG_NOT_A_DICT = """
- not
- a
- dict
"""


CONFIG_MISSING_FIELD = """
# missing experiment
pipeline:
  dataset: ./my_dataset
"""


def test_config_from_file(example_config_path: Path):
    # when
    config = Config.from_file(example_config_path)

    # then
    assert config.pipeline.dataset == "azureml:my_dataset@latest"
    assert config.experiment.azure_openai is not None
    assert config.experiment.azure_openai.connection == "openai-connection"


def test_invalid_path():
    # when
    with pytest.raises(ConfigValidationException) as e:
        Config.from_file("/some/path")

    # then
    assert "Config file '/some/path' not found" in str(e)


@pytest.mark.parametrize(
    "test_input,exception",
    [
        (CONFIG_INVALID_YAML, "Config file is invalid"),
        (CONFIG_NOT_A_DICT, "Config file is empty or not properly structured"),
        (CONFIG_MISSING_FIELD, "Config validation error:"),
    ],
)
def test_invalid_yaml(test_input: str, exception: str):
    # when
    with pytest.raises(ConfigValidationException) as e:
        Config.from_yaml(test_input)

    # then
    assert exception in str(e)
