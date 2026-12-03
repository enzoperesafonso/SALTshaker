Examples
========

Nightly visibility plot
-----------------------

.. plot::

    import astropy.units as u
    import matplotlib.pyplot as plt
    from astropy.coordinates import SkyCoord
    from saltshaker.plotting import plot_visibility

    sirius = SkyCoord(ra=101.287 * u.deg, dec=-16.716 * u.deg)
    ax = plot_visibility(sirius, "2026-01-15")
    ax.axhline(30, color="C3", ls="--", label="30 min exposure")
    ax.legend()
    plt.tight_layout()

Visibility through the year
---------------------------

This plot shows each night's visibility windows (blue) against astronomical dark time (grey), so you
can see when in the year a target is best placed.

.. plot::

    import astropy.units as u
    import matplotlib.pyplot as plt
    import numpy as np
    from astropy.coordinates import SkyCoord
    from astropy.time import Time
    from saltshaker import get_salt_observer, get_visibility_windows

    observer = get_salt_observer()
    target = SkyCoord(ra=101.287 * u.deg, dec=-16.716 * u.deg)  # Sirius

    fig, ax = plt.subplots(figsize=(10, 5))
    for day in Time("2026-01-01 12:00") + np.arange(0, 365, 2) * u.day:
        hours = lambda t: (t - day).to_value(u.hour)
        eve = observer.twilight_evening_astronomical(day, which="next")
        morn = observer.twilight_morning_astronomical(eve, which="next")
        ax.vlines(day.datetime, hours(eve), hours(morn), color="0.85", lw=2)
        for w in get_visibility_windows(target, day):
            ax.vlines(day.datetime, hours(w.start_time), hours(w.end_time), color="C0", lw=2)

    ax.set_ylim(18, 4)
    ax.set_ylabel("Hours after 12:00 UTC")
    ax.set_title("Sirius at SALT, 2026 (blue: visible, grey: astronomical night)")
    plt.tight_layout()

Semester planning with constraints
----------------------------------

This example estimates how many hours of dark, gray-moon time each target gets over a semester when
every observation needs at least 30 minutes of tracking. The time grid is 15 minutes, so the totals are
approximate. It evaluates 184 nights, so it takes a while to run.

.. code-block:: python

    import astropy.units as u
    import numpy as np
    from astroplan import FixedTarget, is_event_observable
    from astropy.coordinates import SkyCoord
    from saltshaker import (SaltMoonConstraint, SaltTrackLengthConstraint,
                            get_salt_observer, get_semester_nights)

    observer = get_salt_observer()
    constraints = [SaltTrackLengthConstraint(min_track_length=30 * u.min),
                   SaltMoonConstraint(max_illumination=0.5)]
    nights = get_semester_nights(2026, 1)

    for name in ["NGC 1365", "M83", "Centaurus A", "NGC 253", "M104"]:
        target = FixedTarget(SkyCoord.from_name(name), name=name)
        minutes, n_nights = 0, 0
        for evening, morning in nights:
            n_steps = int((morning - evening).to_value(u.min) / 15)
            times = evening + np.linspace(0, (morning - evening).to_value(u.hour), n_steps) * u.hour
            ok = is_event_observable(constraints, observer, target, times=times)[0]
            if ok.any():
                n_nights += 1
                minutes += ok.sum() * 15
        print(f"{name:12s} {n_nights:4d} nights  {minutes / 60:5.1f} h")

.. code-block:: text

    NGC 1365       68 nights   38.2 h
    M83            66 nights   39.8 h
    Centaurus A    68 nights   48.0 h
    NGC 253        97 nights   60.8 h
    M104           53 nights   40.8 h
