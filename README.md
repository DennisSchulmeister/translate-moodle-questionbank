Translate Moodle Question Banks
===============================

1. [Description](#description)
1. [Usage](#usage)
1. [Important Commands](important-commands)
1. [Copyright](#copyright)

Description
-----------

This is a small utility script that uses an OpenAI-compatible LLM API endpoint to translated
Moodle question banks, that have been exported in the Moodle XML format, from one language
to another language.

Usage
-----

TODO - Describe usage

Important Commands
------------------

### Short version

* `poetry install`: install dependencies
* `poetry run tmqb --help`: show CLI help

### Poetry basics

This project uses [Poetry](https://python-poetry.org/) for dependency and virtual
environment management. The main project metadata lives in `pyproject.toml`.
Common commands:

| Command | Meaning |
|--------|---------|
| `poetry install` | Install dependencies from `pyproject.toml` |
| `poetry add xyz` | Add a dependency |
| `poetry remove xyz` | Remove a dependency |
| `poetry show --tree` | Show dependency tree |
| `poetry shell` | Open a shell with the venv activated |
| `poetry run …` | Run a command inside the venv |

The CLI entrypoint is registered in `[tool.poetry.scripts]` as `tmqb`, so you can run:

```sh
poetry run tmqb --help
```

Copyright
---------

Translate Moodle Question Banks \
© 2026 Dennis Schulmeister-Zimolong <dennis@wpvs.de> \
Licensed under the BSD 3-Clause license

