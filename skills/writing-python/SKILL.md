---
name: writing-python
description: Sets the Python tools (uv, ruff, ty, deptry, pytest) and style rules for package and module names, call arguments, type checking, docstrings and imports. Use when writing, editing, testing or reviewing Python code, or setting up a Python repo. General naming, comment and layout rules are in the writing-code skill.
---

# Writing Python

If a repo has its own Python conventions (docs/style-guide.md, pyproject.toml, ruff config), read them first and follow them where they conflict.

## Choosing tools

- Manage packages with uv, format and lint with ruff, check types with ty, check dependencies with deptry and test with pytest.

## Checking dependencies

- Check with deptry that each package imports only what its own `pyproject.toml` declares, and declares nothing it does not use. Ruff has no rule for this, and ty resolves imports against the shared venv, so an undeclared import still passes both.
- Add it with `uv add --dev deptry`, run it with `uv run deptry .` from a `check:deps` task, and call that task from the repo's main check task.
- In a repo with several packages, such as a uv workspace with plugins, run deptry once per package from inside its directory: `uv run --directory plugins/<name> deptry .`. Passing a path (`deptry plugins/<name>`) still reads the `pyproject.toml` of the working directory.
- Configure it under `[tool.deptry]` in each package's `pyproject.toml`. Set `known_first_party` to the package's own modules when deptry cannot detect them, and use `extend_exclude` for tests and scripts that import dev-only packages.
- Ignore a finding only with `per_rule_ignores` and a one-line comment saying why, such as a backend a library loads at runtime that no code imports (`openpyxl` for pandas Excel files).
- Declare a sibling package of the same repo as a real dependency with a `{ workspace = true }` source. Never rely on the shared venv to provide it, because the package then breaks when installed alone.

```toml
# plugins/dataclean-pandas/pyproject.toml
[project]
dependencies = ["dataclean", "pandas<3"]

[tool.uv.sources]
dataclean = { workspace = true }

[tool.deptry]
known_first_party = ["dataclean_pandas"]
extend_exclude = ["tests"]
```

## Choosing case

- Write values, functions and modules in `snake_case`, types in `PascalCase` and constants in `UPPER_SNAKE`.
- Name files `snake_case.py`.

## Naming packages and modules

- Name a package plural when it holds many peers of one kind, each its own module: `cleaners/`, `plugins/`, `operators/`, `utils/`.
- Name a package singular when it is one subsystem or concept: `engine/`, `pipeline/`, `config/`.
- Name a module singular after the one thing it defines: `cleaner.py` holds `Cleaner`.
- Follow the repo's existing pattern when it differs, because consistency within a repo beats either choice.

```text
cleaners/           # many cleaners
    cleaner.py      # the Cleaner base class
    email_cleaner.py
    phone_cleaner.py
engine/             # one subsystem
    catalog.py
```

## Passing call arguments

- Pass every argument by name. Write `some_function(arg1="hello", arg2=3)`, never `some_function("hello", 3)`.
- Apply this to every call: functions, methods, constructors, and calls into the standard library and third-party code.
- Pass an argument by position only when the call cannot take a keyword: a positional-only parameter (`/` in the signature) or a C-implemented builtin that rejects keywords, such as `len(x)` and `isinstance(x, T)`.

```python
# good
user = create_user(name="Asha", email="asha@example.com", active=True)

# bad
user = create_user("Asha", "asha@example.com", True)
```

## Checking types

- Annotate every parameter and return type of every function and method, public or private.
- In a package, call `beartype_this_package()` once in the top-level `__init__.py`, so every function is checked at runtime without per-function decorators.
- Outside a package (scripts, single modules), decorate with `@beartype` instead.
- Keep `ty` for static checks where the repo has it, because beartype adds runtime checks and does not replace it.
- Add the dependency with `uv add beartype`.

```python
# package/__init__.py
from beartype.claw import beartype_this_package

beartype_this_package()
```

```python
# standalone script
from beartype import beartype


@beartype
def area(width: float, height: float) -> float:
    ...
```

## Writing docstrings

- Use Google style with triple double quotes: a one-line summary, then `Args:`, `Returns:` and `Raises:` sections.
- Leave types out of `Args:` when the signature has type hints. Write `width: Horizontal side length.`
- Explain the purpose and the reason, in simple language, not what each line does.
- Omit a section that has nothing to say, such as `Raises:` for a function that raises nothing.
- Add a docstring with an `Example:` section to every public module, class and function. Give a private helper only the one-line summary.
- Write examples as doctest-style `>>>` lines with the expected output, so `pytest --doctest-modules` runs them. Use `Examples:` for several.
- Show typical use in an example, and add an edge case or the raised error when it teaches something. Calls in examples follow the keyword-argument rule above.
- Set `convention = "google"` under `[tool.ruff.lint.pydocstyle]` if the repo has no docstring config.

```python
def area(width: float, height: float) -> float:
    """Return the area of a rectangle.

    Args:
        width: Horizontal side length.
        height: Vertical side length.

    Returns:
        The product of width and height.

    Raises:
        ValueError: If either side is negative.

    Example:
        >>> area(width=3, height=4)
        12
        >>> area(width=-1, height=4)
        Traceback (most recent call last):
            ...
        ValueError: sides must be non-negative
    """
```

## Importing within a package

- Import modules of the same package or its sub-directories with a relative import. Write `from .path import name`, not `from package.path import name`.
- Use the dot form to go down: `from .sub.module import thing` for a sibling or child module. Use `from ..x import y` only to reach the parent package.
- Keep absolute imports for code outside the package: the standard library and third-party packages.

```python
# inside package/core/service.py
from .models import User           # sibling module
from .helpers.text import slugify  # module in a sub-directory
import json                        # standard library stays absolute
```
