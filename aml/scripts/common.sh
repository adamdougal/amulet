SCRIPTS_DIR="$(realpath $(dirname "$BASH_SOURCE")/../../scripts)"

check_az_cli_and_ml_extension() {
  if ! command -v az &>/dev/null; then
    echo "Error: Azure CLI (az) is not installed."
    echo "Please install the Azure CLI: https://learn.microsoft.com/en-us/cli/azure/install-azure-cli"
    exit 1
  fi

  if ! az extension show --name ml &>/dev/null; then
    echo "Error: Azure ML extension is not installed."
    echo "Please install the Azure ML extension: https://learn.microsoft.com/en-us/azure/machine-learning/how-to-configure-cli"
    exit 1
  fi
}

load_config() {
  uv run "$SCRIPTS_DIR/config_to_json.py" "$1"
}
