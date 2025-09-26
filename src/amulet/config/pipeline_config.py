from pydantic import BaseModel, Field


class PipelineConfig(BaseModel):
    experiment_name: str = Field(description="The experiment name.")
    job_name: str = Field(
        description="The job name. If not provided, an auto-generated name will be used.",
        default="",
    )
    subscription_id: str = Field(description="The Azure subscription ID.")
    resource_group: str = Field(description="The Azure resource group name.")
    workspace_name: str = Field(
        description="The Azure Machine Learning workspace name."
    )
    compute_name: str | None = Field(
        description="The compute target to use for the pipeline, using the `azureml:<compute-name>` syntax. If not provided, serverless compute will be used.",
        default=None,
        pattern=r"^azureml:.+$",
    )
    dataset: str = Field(
        description="The input data asset to use for search and evaluation, containing queries and ground truths. This can be a data asset in Azure Machine Learning, or a local path (relative to the config file directory). See https://learn.microsoft.com/en-us/azure/machine-learning/reference-yaml-job-pipeline?view=azureml-api-2#job-inputs."
    )
    concurrency: int = Field(
        description="The number of rows in the dataset to process at once, in both search and evaluation. A higher concurrency should result in a faster overall experiment time, however setting the concurrency too high may cause API throttling or rate-limiting errors.",
        default=4,
        gt=0,
    )
    condense_report: bool = Field(
        description="Whether to condense the search results on the final HTML report to only include the `target_field`. Defaults to `true`.",
        default=True,
    )
