saltshaker: Observation Planning for SALT
==========================================

.. image:: _static/salt_shaker_logo.png
   :align: center
   :width: 400px
   :alt: saltshaker Logo

**saltshaker** works out when the Southern African Large Telescope (SALT) can observe a target and for
how long. SALT points at a fixed altitude, so a target can only be observed while it passes through a
narrow ring on the sky. ``saltshaker`` computes these visibility windows and track lengths, and adds
SALT constraints to `astroplan <https://astroplan.readthedocs.io/>`_.

.. important::
   ``saltshaker`` is a community tool for **pre-planning only**. It is not an official SAAO/SALT product.
   Always validate final visibility windows and proposals in the official **SALT Phase I Proposal Tool
   (PIPT)**.

Quick Start
-----------

.. code-block:: bash

    pip install saltishaker

The package is installed as ``saltishaker`` but imported as ``saltshaker``.

.. code-block:: python

    import astropy.units as u
    from astropy.coordinates import SkyCoord
    from saltshaker import get_visibility_windows

    sirius = SkyCoord(ra=101.287 * u.deg, dec=-16.716 * u.deg)

    for w in get_visibility_windows(sirius, "2026-01-15", night_only=True):
        print(w.start_time_utc, "->", w.end_time_utc)

.. code-block:: text

    2026-01-15 19:24:04.612 -> 2026-01-15 19:44:25.762
    2026-01-15 23:37:56.624 -> 2026-01-16 00:42:05.735

Or from the shell: ``saltshaker visibility Sirius 2026-01-15 --night-only``.

.. toctree::
   :maxdepth: 2

   installation
   theory
   usage
   examples
   api
