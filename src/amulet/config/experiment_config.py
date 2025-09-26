from pydantic import BaseModel, Field


class DeploymentConfig(BaseModel):
    embeddings: str | None = Field(
        description="The name of the embeddings deployment.", default=None
    )
    chat: str | None = Field(
        description="The name of the chat deployment.", default=None
    )


class AzureOpenAIConfig(BaseModel):
    connection: str = Field(
        description="The name of the Azure OpenAI connection in Azure Machine Learning."
    )
    deployments: DeploymentConfig = Field(
        description="Specify the model deployments in Azure OpenAI."
    )


class AzureAISearchConfig(BaseModel):
    connection: str = Field(
        description="The name of the Azure AI Search connection in Azure Machine Learning."
    )
    top_k: int = Field(description="The number of retrieved nodes.", default=10)
    top_n: int = Field(description="The number of filtered nodes.", default=10)
    indexes: dict[str, str] = Field(
        description="Dictionary of indexes in Azure AI Search."
    )


class ExperimentConfig(BaseModel):
    class_: str = Field(
        description="The experiment class to run. Will be imported from `amulet.experiments`.",
        alias="class",
    )
    target_field: str = Field(
        description="The field containing the part number/ID, to compare against the ground truth.",
        default="ResultId",
    )
    azure_openai: AzureOpenAIConfig | None = None
    ai_search: AzureAISearchConfig | None = None
