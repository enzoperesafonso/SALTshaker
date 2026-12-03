Installation
============

``saltshaker`` requires Python 3.12 or newer. Install it from PyPI:

.. code-block:: bash

    pip install saltishaker              # core: astropy, astroplan, numpy
    pip install "saltishaker[plot]"      # + matplotlib, for saltshaker.plotting

The distribution is named ``saltishaker`` on PyPI, but you import it as ``saltshaker``.

To install the latest version from GitHub:

.. code-block:: bash

    pip install git+https://github.com/enzoperesafonso/saltshaker.git

Development
-----------

The project is managed with `uv <https://docs.astral.sh/uv/>`_:

.. code-block:: bash

    git clone https://github.com/enzoperesafonso/saltshaker.git
    cd saltshaker
    uv sync --extra plot --extra docs    # creates .venv with pytest, ruff and the extras

    uv run pytest                        # tests
    uv run ruff check .                  # lint
    uv run sphinx-build -b html docs docs/_build/html   # docs
