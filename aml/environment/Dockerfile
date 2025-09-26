FROM mcr.microsoft.com/azureml/openmpi5.0-ubuntu24.04

# Install uv
ARG UV_VERSION=0.8.22
RUN pip install uv==$UV_VERSION

# Set Python directory
ENV UV_PROJECT_ENVIRONMENT=/envs/search-evaluation-framework
ENV PATH=$UV_PROJECT_ENVIRONMENT/bin:$PATH

# Copy project files
COPY pyproject.toml uv.lock .python-version ./

# Install dependencies
RUN uv sync --no-install-project
