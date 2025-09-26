from unittest.mock import ANY, MagicMock, patch

import pytest
from azure.ai.ml.entities import APIKeyConnection, AzureAISearchConnection
from azure.search.documents import SearchClient

from amulet.clients import AzureAISearchClient
from amulet.config.config import Config
from amulet.exceptions import ConfigValidationException, InvalidConnectionException


@patch("amulet.clients.azure_ai_search_client.AzureMLClient")
@patch("amulet.clients.azure_ai_search_client.SearchClient.__init__")
def test_init_creates_search_client_using_connection_info(
    mock_init_SearchClient: MagicMock,
    mock_AzureMLClient: MagicMock,
    example_config: Config,
):
    # given
    mock_client = mock_AzureMLClient.get_client.return_value
    mock_connection = MagicMock(
        spec=AzureAISearchConnection,
        target="mock-target",
        metadata={
            "ApiVersion": "mock-api-version",
        },
    )
    mock_connection.name = "mock-connection"
    mock_client.connections.get.return_value = mock_connection
    mock_init_SearchClient.return_value = None

    # when
    AzureAISearchClient(example_config)

    # then
    mock_AzureMLClient.get_client.assert_called_once_with(example_config)
    mock_client.connections.get.assert_called_once_with("search-connection")
    mock_init_SearchClient.assert_called_once_with(
        endpoint="mock-target",
        index_name="my-index",
        credential=ANY,
        api_version="mock-api-version",
    )


@patch("amulet.clients.azure_ai_search_client.AzureMLClient")
@patch("amulet.clients.azure_ai_search_client.SearchClient.__init__")
def test_get_search_client(
    mock_init_SearchClient: MagicMock,
    mock_AzureMLClient: MagicMock,
    example_config: Config,
):
    # given
    mock_client = mock_AzureMLClient.get_client.return_value
    mock_connection = MagicMock(
        spec=AzureAISearchConnection,
        target="mock-target",
        metadata={
            "ApiVersion": "mock-api-version",
        },
    )
    mock_connection.name = "mock-connection"
    mock_client.connections.get.return_value = mock_connection
    mock_init_SearchClient.return_value = None
    client = AzureAISearchClient(example_config)

    # when
    index = client.primary

    # then
    assert isinstance(index, SearchClient)


@patch("amulet.clients.azure_ai_search_client.AzureMLClient")
@patch("amulet.clients.azure_ai_search_client.SearchClient.__init__")
def test_get_invalid_search_client_throws_error(
    mock_init_SearchClient: MagicMock,
    mock_AzureMLClient: MagicMock,
    example_config: Config,
):
    # given
    mock_client = mock_AzureMLClient.get_client.return_value
    mock_connection = MagicMock(
        spec=AzureAISearchConnection,
        target="mock-target",
        metadata={
            "ApiVersion": "mock-api-version",
        },
    )
    mock_connection.name = "mock-connection"
    mock_client.connections.get.return_value = mock_connection
    mock_init_SearchClient.return_value = None
    client = AzureAISearchClient(example_config)

    # when
    with pytest.raises(ConfigValidationException) as e:
        client.invalid_index

    # then
    assert "Index invalid_index not found in config" in str(e)


def test_config_file_missing_ai_search():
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
        AzureAISearchClient(config)

    # then
    assert "experiment.ai_search must be specified to use AzureAISearchClient" in str(e)


@patch("amulet.clients.azure_ai_search_client.AzureMLClient")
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
        AzureAISearchClient(example_config)

    # then
    assert "Connection must be of type AzureAISearchConnection" in str(e)


@patch("amulet.clients.azure_ai_search_client.AzureMLClient")
def test_connection_is_missing_target(
    mock_AzureMLClient: MagicMock,
    example_config: Config,
):
    # given
    mock_client = mock_AzureMLClient.get_client.return_value
    mock_connection = MagicMock(
        spec=AzureAISearchConnection,
        target=None,
    )
    mock_connection.name = "mock-connection"
    mock_client.connections.get.return_value = mock_connection

    # when
    with pytest.raises(InvalidConnectionException) as e:
        AzureAISearchClient(example_config)

    # then
    assert "Target missing from connection mock-connection" in str(e)


@pytest.mark.parametrize(
    "metadata",
    [None, {}],
)
@patch("amulet.clients.azure_ai_search_client.AzureMLClient")
def test_connection_is_missing_metadata(
    mock_AzureMLClient: MagicMock, example_config: Config, metadata
):
    # given
    mock_client = mock_AzureMLClient.get_client.return_value
    mock_connection = MagicMock(
        spec=AzureAISearchConnection,
        target="mock-target",
        metadata=metadata,
    )
    mock_connection.name = "mock-connection"
    mock_client.connections.get.return_value = mock_connection

    # when
    with pytest.raises(InvalidConnectionException) as e:
        AzureAISearchClient(example_config)

    # then
    assert "ApiVersion missing from connection mock-connection" in str(e)
