from azure.ai.ml import MLClient

from amulet.common.credential import AzureCredential
from amulet.config import Config


class AzureMLClient:
    @staticmethod
    def get_client(config: Config) -> MLClient:
        return MLClient(
            AzureCredential(),
            subscription_id=config.pipeline.subscription_id,
            resource_group_name=config.pipeline.resource_group,
            workspace_name=config.pipeline.workspace_name,
        )
