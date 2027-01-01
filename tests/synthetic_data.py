"""Made-up hourly files in the layout Step 1 reads. This is NOT real weather or real fuel moisture.

    python synthetic_data.py FOLDER          write all 1,008 files, about 30 MB

The weather is invented. The fuel moisture follows one simple drying law exactly, so the right answer is known:

    E = 0.03 + 0.0025 RH - 0.0005 (T - 273.15)        what the fuel settles to, or 0.28 in rain
    M(t) = E(t) + (M(t - 1 h) - E(t)) exp(-1 h / lag)   lag = 1, 10, 100 and 1000 hours

Every value depends only on SEED, so two runs give identical files. Step 1 finds its files by name, so they must be called
wrf_*.nc. The word "synthetic" is in the folder name and in each file's title instead.
"""
import sys
from datetime import datetime, timedelta
from pathlib import Path

import netCDF4
import numpy as np

SEED = 20270101
START, HOURS = datetime(2018, 10, 20), 42 * 24
NY, NX = 24, 20
LAGS = np.array([1, 10, 100, 1000])                      # hours, in the order of FMC_GC
FIRE_HOUR = datetime(2018, 11, 8, 22)                     # in the middle of a hot, dry spell
SECOND_SPELL = datetime(2018, 11, 24, 21)
RAIN = [(datetime(2018, 10, 27, 3), 9), (datetime(2018, 11, 14, 12), 14), (datetime(2018, 11, 28, 6), 7)]
NEVADA = {"remove_nevada": True, "j_nevada": 4, "i_nevada": 12, "j_anchor": 15, "i_anchor": 12}


def hour_index(time):
    return int((time - START).total_seconds() // 3600)


def equilibrium(temperature, humidity, rain):
    return np.where(rain > 0, 0.28, 0.03 + 0.0025 * humidity - 0.0005 * (temperature - 273.15))


def smooth_in_time(noise, hours):
    """Random changes that last about `hours`, scaled to a standard deviation of 1."""
    keep = np.exp(-1 / hours)
    for t in range(1, len(noise)):
        noise[t] = keep * noise[t - 1] + np.sqrt(1 - keep ** 2) * noise[t]
    return noise


def make_world():
    """All variables for all hours, as arrays of (hour, south_north, west_east)."""
    rng = np.random.default_rng(SEED)
    y, x = np.mgrid[0:NY, 0:NX]
    coast = 3 + np.sin(y / 4)
    height = np.where(x < coast, 0, 40 + 110 * (x - coast) + 60 * np.sin(y / 3) ** 2)
    hour = np.arange(HOURS)
    day = np.sin(2 * np.pi * ((START.hour + hour) % 24 - 15) / 24)[:, None, None]    # warmest at 21 UTC
    spell = sum(np.exp(-0.5 * ((hour - hour_index(t)) / 30) ** 2) for t in (FIRE_HOUR, SECOND_SPELL))[:, None, None]
    weather = smooth_in_time(rng.normal(size=(HOURS, 1, 1)), 60)                     # passing weather systems
    local = smooth_in_time(rng.normal(size=(HOURS, NY, NX)), 24)

    rain = np.zeros((HOURS, NY, NX))
    for start, length in RAIN:
        rain[hour_index(start):hour_index(start) + length] = rng.uniform(0.5, 4, (length, NY, NX))
    temperature = 289 + 6 * day + 9 * spell + 2 * weather + local - 0.0065 * height
    humidity = np.clip(58 - 16 * day - 32 * spell - 6 * weather + 3 * local + 25 * (rain > 0), 4, 100)
    u = 3 + 2 * spell + 1.5 * smooth_in_time(rng.normal(size=(HOURS, NY, NX)), 12)
    v = 1 + 1.5 * smooth_in_time(rng.normal(size=(HOURS, NY, NX)), 12)
    sun = np.maximum(0, 800 * day) * np.ones((NY, NX)) * np.where(rain > 0, 0.3, 1)

    # The drying law uses the values as stored, in 32 bits, so that the files obey it
    world = {k: a.astype("f4") for k, a in
             dict(T2=temperature, RH=humidity, PRECIP=rain, U10=u, V10=v, SWDOWN=sun).items()}
    settle = equilibrium(world["T2"].astype(float), world["RH"].astype(float), world["PRECIP"])
    fuel = np.empty((HOURS, NY, NX, 4))
    fuel[0] = settle[:48].mean(axis=0)[..., None]
    for t in range(1, HOURS):
        fuel[t] = settle[t][..., None] + (fuel[t - 1] - settle[t][..., None]) * np.exp(-1 / LAGS)
    world["FMC_GC"] = fuel.astype("f4")
    world["HGT"] = np.broadcast_to(height.astype("f4"), rain.shape)
    world["Q2"], world["PSFC"] = np.full_like(world["T2"], 0.006), np.full_like(world["T2"], 95000)
    return world


def file_path(folder, time):
    return Path(folder) / str(time.year) / f"wrf_{time:%Y-%m-%d_%H}.nc"


def write_hours(folder, world, times):
    """Write one file per hour."""
    for time in times:
        path = file_path(folder, time)
        path.parent.mkdir(parents=True, exist_ok=True)
        with netCDF4.Dataset(path, "w") as f:
            f.title = "SYNTHETIC test data for MLAP, not real weather or fuel moisture"
            f.createDimension("south_north", NY)
            f.createDimension("west_east", NX)
            f.createDimension("fuel_class", 4)
            for name, values in world.items():
                value = values[hour_index(time)]
                dims = ("south_north", "west_east", "fuel_class")[:value.ndim]
                f.createVariable(name, "f4", dims)[:] = value


def all_times():
    return [START + timedelta(hours=h) for h in range(HOURS)]


if __name__ == "__main__":
    write_hours(sys.argv[1], make_world(), all_times())
    print(len(all_times()), "synthetic files written to", sys.argv[1])
