#!/usr/bin/env python
import argparse
from pathlib import Path
from string import Template

from amulet.experiments import __all__


def parse_name() -> str:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "name", nargs="?", help="The name of the experiment to create.", type=str
    )
    args = parser.parse_args()

    name = args.name

    if not name:
        name = input("Enter experiment name: ")

    name = name.strip()

    if not name.isidentifier():
        raise Exception(f"Invalid experiment name: {name}")

    return name


def create_experiment_class(experiment_dir: Path) -> Path:
    template_class = Path(__file__).parent / "Experiment.tmpl"
    template = Template(template_class.read_text())
    new_class = template.substitute({"name": name})

    file = experiment_dir / f"{name}.py"

    if file.exists():
        raise Exception(f"{name} experiment already exists")

    file.write_text(new_class)

    return file


def update_init_file(experiment_dir: Path, symbols: list[str]):
    init_file = experiment_dir / "__init__.py"

    imports = [
        line for line in init_file.read_text().splitlines() if line.startswith("from")
    ]
    imports.append(f"from amulet.experiments.{name} import {name}")
    imports.sort()

    new_line = "\n"

    init_file.write_text(
        f"""\
{new_line.join(imports)}

__all__ = [
{new_line.join([f'    "{symbol}",' for symbol in symbols])}
]
"""
    )


if __name__ == "__main__":
    name = parse_name()

    experiment_dir = Path(__file__).parent.parent / "src" / "amulet" / "experiments"

    symbols = [*__all__]
    symbols.append(name)
    symbols.sort()

    experiment_file = create_experiment_class(experiment_dir)
    update_init_file(experiment_dir, symbols)

    print(f"""
New experiment {name} created at {experiment_file}
Update config file to use new experiment:

config.yaml
-------------------------------------

experiment:
  class: {name}
  ...
""")
