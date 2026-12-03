# saltshaker

<p align="center">
  <img src="https://raw.githubusercontent.com/enzoperesafonso/saltshaker/main/salt_shaker_logo.png" width="500" alt="saltshaker Logo">
</p>

<p align="center">
  <a href="https://github.com/enzoperesafonso/saltshaker/actions/workflows/ci.yml"><img src="https://github.com/enzoperesafonso/saltshaker/actions/workflows/ci.yml/badge.svg" alt="CI Status"></a>
  <a href="https://saltishaker.readthedocs.io/en/latest/"><img src="https://readthedocs.org/projects/saltishaker/badge/?version=latest" alt="Documentation"></a>
  <a href="https://pypi.org/project/saltishaker/"><img src="https://img.shields.io/pypi/v/saltishaker" alt="PyPI"></a>
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/python-3.12+-blue.svg" alt="Python 3.12+"></a>
  <a href="https://doi.org/10.5281/zenodo.19878634"><img src="https://zenodo.org/badge/1124345702.svg" alt="DOI"></a>
</p>

**saltshaker** works out when the Southern African Large Telescope (SALT) can observe a target and for how long. It provides visibility windows, track lengths, semester tools and SALT constraints for [astroplan](https://astroplan.readthedocs.io/).

> [!IMPORTANT]
> `saltshaker` is a community tool for **pre-planning only**. It is not an official SALT product. Always validate final windows and proposals in the official SALT Phase I Proposal Tool (PIPT).

## Installation

```bash
pip install saltishaker            # or "saltishaker[plot]" for the plotting helper
```

The package is installed as `saltishaker` but imported as `saltshaker`.

## Quick start

```python
import astropy.units as u
from astropy.coordinates import SkyCoord
from saltshaker import get_track_length, get_visibility_windows

sirius = SkyCoord(ra=101.287 * u.deg, dec=-16.716 * u.deg)

for w in get_visibility_windows(sirius, "2026-01-15", night_only=True):
    print(w.start_time_utc, "->", w.end_time_utc)

print(get_track_length(sirius, "2026-01-15 19:15").to(u.min))   # remaining track time
```

A date-only string starts a 24-hour search at 12:00 UTC. Windows are purely geometric unless you pass `night_only=True`, which clips them to astronomical night.

From the command line:

```bash
saltshaker visibility Sirius 2026-01-15 --night-only
saltshaker observable --dec -30
```

See the **[documentation](https://saltishaker.readthedocs.io/en/latest/)** for astroplan constraints, catalog screening, semester planning and examples.

## Development

```bash
git clone https://github.com/enzoperesafonso/saltshaker.git
cd saltshaker
uv sync --extra plot --extra docs
uv run pytest
```

## License

MIT. If you use saltshaker in your research, please cite it ([CITATION.cff](CITATION.cff), DOI above).
