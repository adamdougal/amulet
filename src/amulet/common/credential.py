import os

from azure.identity import DefaultAzureCredential


class AzureCredential(DefaultAzureCredential):
    def __init__(self):
        super().__init__(
            # Set managed identity client ID for running on AML compute
            managed_identity_client_id=os.getenv("DEFAULT_IDENTITY_CLIENT_ID")
        )
