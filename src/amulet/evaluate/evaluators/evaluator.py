from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class EvaluatorResult:
    """
    Class to represent the evaluator result model
    """

    score: float


class Evaluator(ABC):
    def __init__(self, *, target_field: str):
        self.target_field = target_field

    @abstractmethod
    def __call__(self, **kwargs) -> EvaluatorResult:
        """
        The __call__ method will be called with the arguments as defined in the
        `evaluator_config` column mapping of the evaluation.
        """
