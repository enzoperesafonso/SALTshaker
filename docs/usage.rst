Usage
=====

All functions accept a ``SkyCoord``, an ``astroplan.FixedTarget`` or a target name. Names are resolved
online with ``SkyCoord.from_name``. The examples use Sirius:

.. code-block:: python

    import astropy.units as u
    import numpy as np
    from astropy.coordinates import SkyCoord
    from astropy.time import Time

    sirius = SkyCoord(ra=101.287 * u.deg, dec=-16.716 * u.deg)

Visibility windows
------------------

``get_visibility_windows(target, date)`` returns the UTC intervals when the target is inside SALT's
tracking range, as a list of ``VisibilityWindow`` objects (``start_time``, ``end_time``, ``duration`` in
seconds, ``start_time_utc`` / ``end_time_utc`` strings).

.. code-block:: python

    from saltshaker import get_visibility_windows

    for w in get_visibility_windows(sirius, "2026-01-15"):
        print(w)

.. code-block:: text

    <VisibilityWindow 2026-01-15 18:40:59.324 to 2026-01-15 19:44:25.762 (3806.4s)>
    <VisibilityWindow 2026-01-15 23:37:56.624 to 2026-01-16 00:42:05.735 (3849.1s)>

* The search covers **24 hours**. A date-only string starts at 12:00 UTC on that day, while a ``Time``
  (or a string with a time) is used exactly as given. Tracks that cross either end of the period are
  cut off at that end.
* Windows are purely geometric and include daytime. Pass ``night_only=True`` to clip them to
  astronomical night (Sun below -18°). Applied to the example above, this shortens the first track
  to 19:24–19:44.
* Passing an array ``SkyCoord`` returns one list of windows per target. A target that is never
  observable gives an empty list.

Track length
------------

``get_track_length(target, time)`` returns how long SALT can keep tracking from that moment on, as a
``Quantity`` in seconds (0 when the target is not in the annulus). Both arguments can be arrays.

.. code-block:: python

    from saltshaker import get_track_length

    get_track_length(sirius, Time("2026-01-15 19:15")).to(u.min)              # 29.5 min
    times = Time("2026-01-15 12:00") + np.arange(0, 24, 4) * u.hour
    get_track_length(sirius, times).to(u.min).round(1)  # [ 0.  0.  0. 42.  0.  0.] min

Screening catalogs
------------------

``is_target_observable`` checks whether a declination is reachable at all (-76° to +11.25°). It also
accepts arrays and plain declinations in degrees. ``visibility_table`` returns an ``astropy.table.Table``
with one row per window:

.. code-block:: python

    from saltshaker import is_target_observable, visibility_table

    is_target_observable(sirius)   # True
    is_target_observable(45.0)     # False

    catalog = SkyCoord(ra=[101.287, 11.888, 10.685] * u.deg, dec=[-16.716, -25.288, 41.269] * u.deg)
    table = visibility_table(catalog, "2026-01-15", names=["Sirius", "NGC 253", "M31"])

.. code-block:: text

      name     ra     dec        start_utc            end_utc       duration
              deg     deg                                              s
    ------- ------- ------- ------------------- ------------------- --------
     Sirius 101.287 -16.716 2026-01-15 18:40:59 2026-01-15 19:44:25   3806.4
     Sirius 101.287 -16.716 2026-01-15 23:37:56 2026-01-16 00:42:05   3849.1
    NGC 253  11.888 -25.288 2026-01-15 12:26:26 2026-01-15 13:27:45   3679.1
    NGC 253  11.888 -25.288 2026-01-15 18:01:31 2026-01-15 19:02:49   3678.2

M31 is out of range, so it has no rows. Use ``table.write("windows.csv")`` or ``table.to_pandas()`` to
export.

astroplan constraints
---------------------

``get_salt_observer()`` returns a ``SaltObserver``, an ``astroplan.Observer`` located at SALT. It works
with every astroplan function (twilight, Moon, airmass, ...) and also provides ``get_tracks`` and
``track_length`` methods. Two SALT constraints work alongside the standard astroplan ones:

* ``SaltTrackLengthConstraint(min_track_length)``: at least this much tracking time remains.
* ``SaltMoonConstraint(max_illumination)``: the Moon is at most this illuminated, **or** below the
  horizon.

.. code-block:: python

    from astroplan import AtNightConstraint, FixedTarget, is_observable
    from saltshaker import SaltMoonConstraint, SaltTrackLengthConstraint, get_salt_observer

    observer = get_salt_observer()
    targets = [FixedTarget(sirius, name="Sirius"),
               FixedTarget(SkyCoord(ra=11.888 * u.deg, dec=-25.288 * u.deg), name="NGC 253")]
    constraints = [SaltTrackLengthConstraint(min_track_length=30 * u.min),
                   SaltMoonConstraint(max_illumination=0.5),
                   AtNightConstraint.twilight_astronomical()]

    is_observable(constraints, observer, targets,
                  time_range=Time(["2026-01-15 17:00", "2026-01-16 04:00"]))   # [ True False]

Semesters
---------

Semester 1 runs from 1 May to 31 October, and semester 2 from 1 November to 30 April.
``get_semester_nights`` lists every night of a semester as ``(evening, morning)`` astronomical twilight
pairs:

.. code-block:: python

    from saltshaker import get_semester_end, get_semester_nights, get_semester_start

    get_semester_start(2026, 1).iso   # '2026-05-01 12:00:00.000'
    get_semester_end(2026, 1).iso     # '2026-11-01 12:00:00.000'
    evening, morning = get_semester_nights(2026, 1)[0]   # 2026-05-01 17:21 to 2026-05-02 03:46 UTC

Plotting
--------

``plot_visibility`` draws the track length over 24 hours with the visibility windows shaded. It
requires ``saltishaker[plot]``.

.. code-block:: python

    from saltshaker.plotting import plot_visibility

    plot_visibility(sirius, "2026-01-15", night_only=True)

Command line
------------

.. code-block:: bash

    saltshaker visibility Sirius 2026-01-15 --night-only          # name resolved online
    saltshaker visibility --ra 101.287 --dec -16.716 2026-01-15   # coordinates in degrees
    saltshaker observable --dec 60                                # is a declination ever reachable?

.. code-block:: text

    2026-01-15 19:24:04.612 -> 2026-01-15 19:44:25.762  (20.4 min)
    2026-01-15 23:37:56.624 -> 2026-01-16 00:42:05.735  (64.2 min)

The exit code is 0 when there is something to report and 1 otherwise, so the commands work in shell
scripts.
