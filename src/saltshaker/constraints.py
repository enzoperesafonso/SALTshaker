"""
SALT-specific observation constraints for astroplan.

This module provides constraint classes that integrate with the `astroplan` 
scheduling ecosystem to enforce SALT's unique tracking and lunar limits.
"""

import astropy.units as u
import numpy as np
from astroplan import Constraint, moon_illumination
from astroplan.target import get_skycoord
from astropy.coordinates import SkyCoord

from saltshaker.model import get_model


def _as_constraint_targets(targets):
    """
    Returns targets shaped for broadcasting against ``times``.

    When called through ``Constraint.__call__`` (``is_observable``, schedulers,
    ``is_event_observable`` ...) astroplan already passes a `SkyCoord` shaped to
    broadcast against the times: ``(n_targets, 1)`` when gridding, or matching
    the times element-wise otherwise. That is returned unchanged. A list of
    targets (direct calls to ``compute_constraint``) is gridded to
    ``(n_targets, 1)`` so the result is ``(n_targets, n_times)``.
    """
    if isinstance(targets, SkyCoord):
        return targets
    return get_skycoord(targets)[:, np.newaxis]


class SaltTrackLengthConstraint(Constraint):
    """
    Constraint on the remaining track length of a target.
    
    This constraint ensures that at any given time, the target has a 
    remaining track length of at least `min_track_length`. This is 
    essential for scheduling exposures that must not be interrupted by 
    the tracker reaching its physical limit.

    Attributes:
        min_track_length (Quantity): The minimum required track duration.
        tracking_model (SaltTrackingModel): The singleton model used for 
            calculations.
    """
    def __init__(self, min_track_length=None):
        """
        Initializes the SaltTrackLengthConstraint.

        Args:
            min_track_length (Quantity | None): The minimum duration needed. 
                Defaults to 0 seconds.
        """
        self.min_track_length = min_track_length if min_track_length is not None else 0 * u.second
        self.tracking_model = get_model()

    def compute_constraint(self, times, observer, targets):
        """
        Evaluates the constraint for a set of times and targets.
        
        This implementation is fully vectorized for maximum performance.
        """
        targets = _as_constraint_targets(targets)
        lst = observer.local_sidereal_time(times)

        # Hour angles broadcast over times and targets, normalised to [-12, 12)
        ha = (lst - targets.ra).to_value(u.hourangle)
        ha = (ha + 12) % 24 - 12
        dec = np.broadcast_to(targets.dec.deg, np.shape(ha))

        track_lens = self.tracking_model.track_length(dec, ha)
        return np.asarray(track_lens) >= self.min_track_length.to_value(u.second)

class SaltMoonConstraint(Constraint):
    """
    Constraint on Moon phase and position.
    
    This constraint is satisfied if:

    1. The Moon's illuminated fraction is less than or equal to 
       `max_illumination`.
    2. OR, the Moon is currently below the horizon.

    Attributes:
        max_illumination (float): Maximum allowed illuminated fraction (0 to 1).
    """
    def __init__(self, max_illumination=1.0):
        """
        Initializes the SaltMoonConstraint.

        Args:
            max_illumination (float): Maximum illuminated fraction. 
                Defaults to 1.0 (no constraint).
        """
        self.max_illumination = max_illumination

    def compute_constraint(self, times, observer, targets):
        """
        Evaluates the constraint for a set of times and targets.
        """
        targets = _as_constraint_targets(targets)

        illum_ok = moon_illumination(times) <= self.max_illumination
        moon_down = observer.moon_altaz(times).alt <= 0 * u.deg

        # Satisfied if (Moon illumination <= max) OR (Moon is below horizon).
        # This does not depend on the target, so broadcast it over the targets.
        satisfied = np.logical_or(illum_ok, moon_down)
        shape = np.broadcast_shapes(np.shape(satisfied), targets.shape)
        return np.broadcast_to(satisfied, shape)
