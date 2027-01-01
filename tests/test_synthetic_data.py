"""The synthetic data itself: if it were wrong, no other test would mean anything."""
import netCDF4
import numpy as np
import synthetic_data as synthetic
from pipeline import RAW

LAND = np.s_[:, 5:, 8:]


def test_every_run_gives_the_same_data(world):
    again = synthetic.make_world()
    assert all(np.array_equal(world[name], again[name]) for name in world)


def test_fuel_moisture_follows_the_law(world):
    settle = synthetic.equilibrium(world["T2"].astype(float), world["RH"].astype(float), world["PRECIP"])[..., None]
    fuel = world["FMC_GC"].astype(float)
    expected = settle[1:] + (fuel[:-1] - settle[1:]) * np.exp(-1 / synthetic.LAGS)
    np.testing.assert_allclose(fuel[1:], expected, atol=1e-7)


def test_it_has_what_the_tests_need(world):
    fuel, height = world["FMC_GC"][LAND][..., 1].mean(axis=(1, 2)), world["HGT"][0]
    assert 0.1 < (height == 0).mean() < 0.3                                              # sea
    for spell in (synthetic.FIRE_HOUR, synthetic.SECOND_SPELL):
        t = synthetic.hour_index(spell)
        assert fuel[t - 24:t + 25].max() < 0.75 * np.median(fuel)                       # dry for two days on end
    wet = synthetic.hour_index(synthetic.RAIN[1][0])
    assert fuel[wet + 13] > 1.3 * fuel[wet - 1]
    assert 5 <= world["RH"][LAND].min() + 1 and world["RH"].max() <= 100


def test_files(results, world):
    files = sorted(f.name for f in RAW.rglob("wrf_*.nc"))
    assert len(files) == synthetic.HOURS
    for time in (results.times[0], synthetic.FIRE_HOUR, results.times[-1]):
        with netCDF4.Dataset(synthetic.file_path(RAW, time)) as f:
            assert f.title.startswith("SYNTHETIC")
            for name, values in world.items():
                np.testing.assert_array_equal(f[name][:], values[synthetic.hour_index(time)])
