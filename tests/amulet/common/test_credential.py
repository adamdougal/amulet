from unittest.mock import MagicMock, patch

from azure.identity import DefaultAzureCredential
from pytest import MonkeyPatch

from amulet.common.credential import AzureCredential


@patch("amulet.common.credential.DefaultAzureCredential.__init__")
def test_azure_credential(
    mock_init_DefaultAzureCredential: MagicMock, monkeypatch: MonkeyPatch
):
    # given
    monkeypatch.setenv("DEFAULT_IDENTITY_CLIENT_ID", "mock-client-id")

    # when
    credential = AzureCredential()

    # then
    assert isinstance(credential, DefaultAzureCredential)
    mock_init_DefaultAzureCredential.assert_called_once_with(
        managed_identity_client_id="mock-client-id"
    )
