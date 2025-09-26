from azure.ai.ml.entities import AzureAISearchConnection
from azure.search.documents import SearchClient

from amulet.clients.azure_ml_client import AzureMLClient
from amulet.common.credential import AzureCredential
from amulet.config import Config
from amulet.exceptions import ConfigValidationException, InvalidConnectionException


class AzureAISearchClient:
    """
    Wrapper client around `azure.search.documents.SearchClient`.

    ```
    client = AzureAISearchClient(config)

    client.primary.search(search_text="Search query")
    ```
    """

    def __init__(self, config: Config) -> None:
        if not config.experiment.ai_search:
            raise ConfigValidationException(
                "experiment.ai_search must be specified to use AzureAISearchClient"
            )

        ml_client = AzureMLClient.get_client(config)

        connection = ml_client.connections.get(config.experiment.ai_search.connection)

        if not isinstance(connection, AzureAISearchConnection):
            raise InvalidConnectionException(
                "Connection must be of type AzureAISearchConnection"
            )

        if not connection.target:
            raise InvalidConnectionException(
                f"Target missing from connection {connection.name}"
            )

        if not connection.metadata or not connection.metadata.get("ApiVersion"):
            raise InvalidConnectionException(
                f"ApiVersion missing from connection {connection.name} metadata"
            )

        self.target = connection.target
        self._indexes: dict[str, SearchClient] = {}

        for name, index in config.experiment.ai_search.indexes.items():
            self._indexes[name] = SearchClient(
                endpoint=connection.target,
                index_name=index,
                credential=AzureCredential(),
                api_version=connection.metadata.get("ApiVersion"),
            )

    def __getattr__(self, name: str) -> SearchClient:
        if name in self._indexes:
            return self._indexes[name]

        raise ConfigValidationException(f"Index {name} not found in config")
