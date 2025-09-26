import abc
from dataclasses import dataclass, field
from functools import cached_property, wraps

from amulet.clients import AzureAISearchClient, AzureOpenAIClient
from amulet.config import Config


@dataclass
class ExperimentResult:
    """
    Class to represent the experiment result model
    """

    search_result: list = field(default_factory=list)
    coded_query: str = ""
    query_filter: str = ""
    llm_output: str = ""
    error: str = ""


def catch_error(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            return ExperimentResult(error=str(e))

    return wrapper


class Experiment(abc.ABC):
    def __init__(self, config: str) -> None:
        self.config = Config.from_file(config)

    @cached_property
    def openai_client(self):
        return AzureOpenAIClient(self.config)

    @cached_property
    def search_client(self):
        return AzureAISearchClient(self.config)

    @abc.abstractmethod
    def __call__(self, query: str) -> ExperimentResult:
        """
        Implement the experiment in the __call__ method, using the clients
        defined above. The experiment should return a ExperimentResult object.

        Example:

        ```
        result = self.openai_client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": query,
                }
            ],
            model="",
        )

        response = result.choices[0].message.content

        assert response

        search_result = self.search_client.primary.search(response, top=5)

        return ExperimentResult(
            search_result=list(search_result),
            llm_output=response,
        )
        ```
        """
