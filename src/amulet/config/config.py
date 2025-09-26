from pathlib import Path

import yaml
from pydantic import BaseModel, Field, ValidationError

from amulet.config.experiment_config import ExperimentConfig
from amulet.config.pipeline_config import PipelineConfig
from amulet.exceptions import ConfigValidationException


class Config(BaseModel):
    experiment: ExperimentConfig = Field(
        description="Configuration used within an experiment."
    )
    pipeline: PipelineConfig = Field(
        description="Configuration used for Azure Machine Learning pipelines."
    )

    @classmethod
    def from_yaml(cls, yaml_string: str):
        try:
            yaml_dict = yaml.safe_load(yaml_string)

            if not isinstance(yaml_dict, dict):
                raise ConfigValidationException(
                    "Config file is empty or not properly structured"
                )

            return cls(**yaml_dict)
        except yaml.YAMLError as e:
            raise ConfigValidationException("Config file is invalid") from e
        except ValidationError as e:
            raise ConfigValidationException(f"Config validation error: {str(e)}") from e

    @classmethod
    def from_file(cls, file: Path | str):
        try:
            path = Path(file)
            return cls.from_yaml(path.read_text())
        except FileNotFoundError as e:
            raise ConfigValidationException(f"Config file '{file}' not found") from e
