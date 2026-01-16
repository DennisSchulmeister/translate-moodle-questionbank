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

Export your Moodle question bank as an XML file and then run the following command to translate
all contained questions. Afterwards reimport the question bank in Moodle and create your tests.
Make sure to have the environment variables set that are mentioned in [.env.template](.env.template),
e.g. by copying it to `.env` and editing it accordingly.

```sh
poetry run tmqb -i example/webdev.xml -o example/webdev-en.xml -l English
```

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

### User-local shortcut (symlink into the Poetry venv)

If you want to run the CLI without typing `poetry run` every time, you can create a
user-local shortcut that points at the *current* Poetry virtualenv.

From the project root:

```sh
./update_local_bin.sh
```

This creates (or recreates) the symlink:

* `~/.local/bin/tmqb` → `<poetry-venv>/bin/tmqb`

Notes:

* If Poetry recreates the virtualenv (e.g. after dependency changes), the old symlink may become
	broken. Re-run `./update_local_bin.sh` to update it.
* If `~/.local/bin/tmqb` exists but is *not* a symlink, the script aborts to avoid
	overwriting anything.
* Ensure `~/.local/bin` is on your `PATH`.

### Other local install options

1) Editable install into your user site-packages (no isolation)

From the project root:

```sh
python -m pip install --user -e .
```

This creates the console script `tmqb` in `~/.local/bin` and links it to your current source
directory. Imports always resolve to your live code, and you typically don’t need `poetry run`.
Downside: dependencies are installed into your user site-packages, so there’s no isolation from
other `--user` installs.

2) Proper isolated user install (recommended for CLIs)

Use `pipx` to install the CLI in an isolated environment while still exposing the command
globally for your user:

```sh
pipx install .
```

This provides the `tmqb` command on your `PATH` (isolated from other Python projects). To update
after changes, re-run `pipx install --force .`.


Copyright
---------

Translate Moodle Question Banks \
© 2026 Dennis Schulmeister-Zimolong <dennis@wpvs.de> \
Licensed under the BSD 3-Clause license

