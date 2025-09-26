#!/usr/bin/env bash

set -ue

source "$(dirname "$0")/common.sh"

# Defaults
config_file="./config.yaml"

display_help() {
  echo "Usage: $0  [-c <file>] [-h]"
  echo
  echo "Options:"
  echo "  -c, --config-file <file>         The config file. (Default: "$config_file")"
  echo "  -h, --help                       Display this help message and exit."
}

while [[ $# -gt 0 ]]; do
  case $1 in
    -c|--config-file)
      config_file="$2"
      shift 2
      ;;
    -h|--help)
      display_help
      exit 0
      ;;
    *)
      echo "Unknown option: $1"
      echo
      display_help
      exit 1
      ;;
  esac
done

# Load Config JSON
config=$(load_config "$config_file")

# Read values from config
pipeline_config=$(echo $config | jq -r '.pipeline')

experiment_name=$(echo $pipeline_config | jq -r '.experiment_name')
job_name=$(echo $pipeline_config | jq -r '.job_name')
resource_group=$(echo $pipeline_config | jq -r '.resource_group')
workspace_name=$(echo $pipeline_config | jq -r '.workspace_name')
compute_name=$(echo $pipeline_config | jq -r '.compute_name')
input_file=$(echo $pipeline_config | jq -r '.dataset')
concurrency=$(echo $pipeline_config | jq -r '.concurrency')

# Change the config file path to an absolute path
config_file="$(realpath "$config_file")"

# Get the directory with the config file
config_dir=$(dirname $config_file)

# The file paths may be relative to the config file directory,
# therefore change to absolute paths
if [[ -f "$config_dir/$input_file" ]]; then
  input_file="$(realpath "$config_dir/$input_file")"
fi

args=(
  "--set" "experiment_name=$experiment_name"
  "--set" "display_name=$job_name"
  "--set" "inputs.config_file.path=$config_file"
  "--set" "inputs.input_file.path=$input_file"
  "--set" "environment_variables.PF_WORKER_COUNT=$concurrency"
)

if [[ "$compute_name" != "null" ]]; then
  args+=("--set" "compute=$compute_name")
fi

check_az_cli_and_ml_extension

echo "Running evaluation with the following parameters:"
echo "$pipeline_config" | jq

az ml job create \
  -f "$(dirname "$0")/../jobs/evaluation.yaml" \
  -g "$resource_group" \
  -w "$workspace_name" \
  --web \
  "${args[@]}"
