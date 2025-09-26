import json
import logging
import traceback

from azure.identity.aio import DefaultAzureCredential
from azure.storage.blob.aio import BlobServiceClient

from amulet.config import Config
from amulet.exceptions import ConfigValidationException

logger = logging.getLogger(__name__)


class AzureBlobStorageClient:
    def __init__(self, config: Config) -> None:
        if not config.azure_storage:
            raise ConfigValidationException(
                "azure_storage must be specified to use AzureBlobStorageClient"
            )
        self.blob_storage_client = BlobServiceClient(
            config.azure_storage.storage_endpoint, credential=DefaultAzureCredential()
        )
        self.feedback_container_client = self.blob_storage_client.get_container_client(
            config.azure_storage.feedback_container
        )

    async def upload_blob_data(self, container_name: str, blob_name: str, data):
        try:
            blob_client = self.blob_storage_client.get_blob_client(
                container_name, blob_name
            )
            await blob_client.upload_blob(
                json.dumps(data, indent=4, ensure_ascii=False), overwrite=True
            )
        except Exception:
            logger.exception(f"Error uploading data to blob: {traceback.format_exc()}")
            raise
