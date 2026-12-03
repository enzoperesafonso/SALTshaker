How SALT Visibility Works
=========================

SALT is tilted at a fixed **37° from the zenith** (altitude 53°) and only rotates in azimuth. It cannot
move up or down, so a target can only be observed while Earth's rotation carries it through a ring on
the sky, called the **visibility annulus**. During an observation the primary mirror stays still while a
**tracker** at the top of the telescope follows the target across the focal plane. The tracker's range
of motion is limited, so each observation has a maximum **track length**. Depending on declination, this
ranges from about 45 minutes to over 2 hours.

Depending on its declination, a target gets one of three outcomes:

* **Two tracks (East and West):** the target enters the annulus while rising, passes through the
  "zenith hole" where SALT cannot point, then re-enters the annulus while setting.
* **One long track:** the target just grazes the annulus and never enters the zenith hole.
* **No track:** the target is too far north or south. SALT can reach declinations from about
  **-76° to +11.25°**.

The remaining track length at any moment depends on the target's declination and hour angle.
``saltshaker`` interpolates a pre-computed table of these limits, so its calculations are fast and can
run on arrays of targets and times.
