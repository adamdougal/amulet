from azure.ai.ml.entities import AzureOpenAIConnection
from azure.identity import get_bearer_token_provider
from openai import AzureOpenAI

from amulet.clients.azure_ml_client import AzureMLClient
from amulet.common.credential import AzureCredential
from amulet.config import Config
from amulet.exceptions import ConfigValidationException, InvalidConnectionException

AZURE_OPENAI_SCOPE = "https://cognitiveservices.azure.com/.default"


class AzureOpenAIClient:
    """
    Wrapper client around `openai.AzureOpenAI`, for chat and embeddings.

    The chat and embeddings model deployments are read from the config and bound
    to the client, therefore `model` is not used and can be set to any value,
    despite being a required argument.

    ```
    client = AzureOpenAIClient(config)

    client.embeddings.create(
        input="Text",
        model="",  # This argument is required, but is not used
    )

    client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": "hello",
            },
        ],
        model="",  # This argument is required, but is not used
    )
    ```
    """

    def __init__(self, config: Config) -> None:
        if not config.experiment.azure_openai:
            raise ConfigValidationException(
                "experiment.azure_openai must be specified to use AzureOpenAIClient"
            )

        self._azure_openai_config = config.experiment.azure_openai

        ml_client = AzureMLClient.get_client(config)

        connection = ml_client.connections.get(
            config.experiment.azure_openai.connection
        )

        if not isinstance(connection, AzureOpenAIConnection):
            raise InvalidConnectionException(
                "Connection must be of type AzureOpenAIConnection"
            )

        if not connection.target:
            raise InvalidConnectionException(
                f"Target missing from connection {connection.name}"
            )

        if not connection.metadata or not connection.metadata.get("ApiVersion"):
            raise InvalidConnectionException(
                f"ApiVersion missing from connection {connection.name} metadata"
            )

        token_provider = get_bearer_token_provider(
            AzureCredential(), AZURE_OPENAI_SCOPE
        )

        self.target = connection.target

        self._chat = AzureOpenAI(
            api_version=connection.metadata["ApiVersion"],
            azure_endpoint=connection.target,
            azure_ad_token_provider=token_provider,
            azure_deployment=config.experiment.azure_openai.deployments.chat,
        ).chat

        self._embeddings = AzureOpenAI(
            api_version=connection.metadata["ApiVersion"],
            azure_endpoint=connection.target,
            azure_ad_token_provider=token_provider,
            azure_deployment=config.experiment.azure_openai.deployments.embeddings,
        ).embeddings

    @property
    def chat(self):
        if self._azure_openai_config.deployments.chat is None:
            raise ConfigValidationException(
                "experiment.azure_openai.deployments.chat must be specified to use AzureOpenAIClient.chat"
            )

        return self._chat

    @property
    def embeddings(self):
        if self._azure_openai_config.deployments.embeddings is None:
            raise ConfigValidationException(
                "experiment.azure_openai.deployments.embeddings must be specified to use AzureOpenAIClient.embeddings"
            )

        return self._embeddings
