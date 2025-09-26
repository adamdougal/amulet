from unittest.mock import ANY, MagicMock, call, patch

import pytest
from azure.ai.ml.entities import APIKeyConnection, AzureOpenAIConnection

from amulet.clients import AzureOpenAIClient
from amulet.config.config import Config
from amulet.exceptions import ConfigValidationException, InvalidConnectionException


@patch("amulet.clients.azure_openai_client.AzureMLClient")
@patch("amulet.clients.azure_openai_client.AzureOpenAI")
@patch("amulet.clients.azure_openai_client.get_bearer_token_provider")
def test_init_creates_openai_client_using_connection_info(
    mock_get_bearer_token_provider: MagicMock,
    mock_AzureOpenAI: MagicMock,
    mock_AzureMLClient: MagicMock,
    example_config: Config,
):
    # given
    mock_client = mock_AzureMLClient.get_client.return_value
    mock_connection = MagicMock(
        spec=AzureOpenAIConnection,
        target="mock-target",
        metadata={
            "ApiVersion": "mock-api-version",
        },
    )
    mock_client.connections.get.return_value = mock_connection
    mock_token_provider = mock_get_bearer_token_provider.return_value

    chat_mock = MagicMock()
    embeddings_mock = MagicMock()
    mock_AzureOpenAI.side_effect = [
        MagicMock(chat=chat_mock),
        MagicMock(embeddings=embeddings_mock),
    ]

    # when
    client = AzureOpenAIClient(example_config)

    # then
    mock_AzureMLClient.get_client.assert_called_once_with(example_config)
    mock_client.connections.get.assert_called_once_with("openai-connection")
    mock_get_bearer_token_provider.assert_called_once_with(
        ANY,
        "https://cognitiveservices.azure.com/.default",
    )
    mock_AzureOpenAI.assert_has_calls(
        [
            call(
                api_version="mock-api-version",
                azure_endpoint="mock-target",
                azure_ad_token_provider=mock_token_provider,
                azure_deployment="gpt-4o",
            ),
            call(
                api_version="mock-api-version",
                azure_endpoint="mock-target",
                azure_ad_token_provider=mock_token_provider,
                azure_deployment="text-embedding-3-large",
            ),
        ]
    )
    assert client.chat is chat_mock
    assert client.embeddings is embeddings_mock


def test_config_file_missing_azure_openai():
    # given
    config = Config.from_yaml("""
experiment:
  class: MyExperiment

pipeline:
  experiment_name: My_Experiment
  subscription_id: my-subscription-id
  resource_group: my-resource-group
  workspace_name: my-workspace
  dataset: azureml:my_dataset@latest
""")

    # when
    with pytest.raises(ConfigValidationException) as e:
        AzureOpenAIClient(config)

    # then
    assert "experiment.azure_openai must be specified to use AzureOpenAIClient" in str(
        e
    )


@patch("amulet.clients.azure_openai_client.AzureMLClient")
@patch("amulet.clients.azure_openai_client.AzureOpenAI")
@patch("amulet.clients.azure_openai_client.get_bearer_token_provider")
def test_can_use_chat_without_specifying_embeddings(
    mock_get_bearer_token_provider: MagicMock,
    mock_AzureOpenAI: MagicMock,
    mock_AzureMLClient: MagicMock,
):
    # given
    config = Config.from_yaml("""
experiment:
  class: MyExperiment
  azure_openai:
    connection: openai-connection
    deployments:
      chat: gpt-4o

pipeline:
  experiment_name: My_Experiment
  subscription_id: my-subscription-id
  resource_group: my-resource-group
  workspace_name: my-workspace
  dataset: azureml:my_dataset@latest
""")
    mock_client = mock_AzureMLClient.get_client.return_value
    mock_connection = MagicMock(
        spec=AzureOpenAIConnection,
        target="mock-target",
        metadata={
            "ApiVersion": "mock-api-version",
        },
    )
    mock_client.connections.get.return_value = mock_connection

    chat_mock = MagicMock()
    embeddings_mock = MagicMock()
    mock_AzureOpenAI.side_effect = [
        MagicMock(chat=chat_mock),
        MagicMock(embeddings=embeddings_mock),
    ]

    # when
    client = AzureOpenAIClient(config)

    # then
    assert client.chat is chat_mock

    with pytest.raises(ConfigValidationException) as e:
        client.embeddings

    assert (
        "experiment.azure_openai.deployments.embeddings must be specified to use AzureOpenAIClient.embeddings"
        in str(e)
    )


@patch("amulet.clients.azure_openai_client.AzureMLClient")
@patch("amulet.clients.azure_openai_client.AzureOpenAI")
@patch("amulet.clients.azure_openai_client.get_bearer_token_provider")
def test_can_use_embeddings_without_specifying_chat(
    mock_get_bearer_token_provider: MagicMock,
    mock_AzureOpenAI: MagicMock,
    mock_AzureMLClient: MagicMock,
):
    # given
    config = Config.from_yaml("""
experiment:
  class: MyExperiment
  azure_openai:
    connection: openai-connection
    deployments:
      embeddings: text-embedding-3-large

pipeline:
  experiment_name: My_Experiment
  subscription_id: my-subscription-id
  resource_group: my-resource-group
  workspace_name: my-workspace
  dataset: azureml:my_dataset@latest
""")
    mock_client = mock_AzureMLClient.get_client.return_value
    mock_connection = MagicMock(
        spec=AzureOpenAIConnection,
        target="mock-target",
        metadata={
            "ApiVersion": "mock-api-version",
        },
    )
    mock_client.connections.get.return_value = mock_connection

    chat_mock = MagicMock()
    embeddings_mock = MagicMock()
    mock_AzureOpenAI.side_effect = [
        MagicMock(chat=chat_mock),
        MagicMock(embeddings=embeddings_mock),
    ]

    # when
    client = AzureOpenAIClient(config)

    # then
    assert client.embeddings is embeddings_mock

    with pytest.raises(ConfigValidationException) as e:
        client.chat

    assert (
        "experiment.azure_openai.deployments.chat must be specified to use AzureOpenAIClient.chat"
        in str(e)
    )


@patch("amulet.clients.azure_openai_client.AzureMLClient")
def test_connection_is_wrong_type(
    mock_AzureMLClient: MagicMock,
    example_config: Config,
):
    # given
    mock_client = mock_AzureMLClient.get_client.return_value
    mock_connection = MagicMock(
        spec=APIKeyConnection,
    )
    mock_connection.name = "mock-connection"
    mock_client.connections.get.return_value = mock_connection

    # when
    with pytest.raises(InvalidConnectionException) as e:
        AzureOpenAIClient(example_config)

    # then
    assert "Connection must be of type AzureOpenAIConnection" in str(e)


@patch("amulet.clients.azure_openai_client.AzureMLClient")
def test_connection_is_missing_target(
    mock_AzureMLClient: MagicMock,
    example_config: Config,
):
    # given
    mock_client = mock_AzureMLClient.get_client.return_value
    mock_connection = MagicMock(
        spec=AzureOpenAIConnection,
        target=None,
    )
    mock_connection.name = "mock-connection"
    mock_client.connections.get.return_value = mock_connection

    # when
    with pytest.raises(InvalidConnectionException) as e:
        AzureOpenAIClient(example_config)

    # then
    assert "Target missing from connection mock-connection" in str(e)


@pytest.mark.parametrize(
    "metadata",
    [None, {}],
)
@patch("amulet.clients.azure_openai_client.AzureMLClient")
def test_connection_is_missing_metadata(
    mock_AzureMLClient: MagicMock, example_config: Config, metadata
):
    # given
    mock_client = mock_AzureMLClient.get_client.return_value
    mock_connection = MagicMock(
        spec=AzureOpenAIConnection,
        target="mock-target",
        metadata=metadata,
    )
    mock_connection.name = "mock-connection"
    mock_client.connections.get.return_value = mock_connection

    # when
    with pytest.raises(InvalidConnectionException) as e:
        AzureOpenAIClient(example_config)

    # then
    assert "ApiVersion missing from connection mock-connection" in str(e)
