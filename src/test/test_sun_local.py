import datetime

try:
    import zoneinfo
except ImportError:
    from backports import zoneinfo  # type: ignore

import pytest  # type: ignore
from almost_equal import datetime_almost_equal

from astral import LocationInfo, sun
from astral.location import Location


@pytest.mark.parametrize(
    "day,dawn",
    [
        (datetime.date(2015, 12, 1), datetime.datetime(2015, 12, 1, 6, 30)),
        (datetime.date(2015, 12, 2), datetime.datetime(2015, 12, 2, 6, 31)),
        (datetime.date(2015, 12, 3), datetime.datetime(2015, 12, 3, 6, 31)),
        (datetime.date(2015, 12, 12), datetime.datetime(2015, 12, 12, 6, 38)),
        (datetime.date(2015, 12, 25), datetime.datetime(2015, 12, 25, 6, 45)),
    ],
)
def test_Sun_Local_tzinfo(
    day: datetime.date, dawn: datetime.datetime, new_delhi: Location
):
    dawn = dawn.replace(tzinfo=new_delhi.tzinfo)
    dawn_calc = sun.sun(new_delhi.observer, day, 6.0, new_delhi.tzinfo)["dawn"]
    assert datetime_almost_equal(dawn, dawn_calc)


@pytest.mark.parametrize(
    "day,dawn",
    [
        (datetime.date(2015, 12, 1), datetime.datetime(2015, 12, 1, 6, 30)),
        (datetime.date(2015, 12, 2), datetime.datetime(2015, 12, 2, 6, 31)),
        (datetime.date(2015, 12, 3), datetime.datetime(2015, 12, 3, 6, 31)),
        (datetime.date(2015, 12, 12), datetime.datetime(2015, 12, 12, 6, 38)),
        (datetime.date(2015, 12, 25), datetime.datetime(2015, 12, 25, 6, 45)),
    ],
)
def test_Sun_Local_str(
    day: datetime.date, dawn: datetime.datetime, new_delhi: Location
):
    dawn = dawn.replace(tzinfo=new_delhi.tzinfo)
    dawn_calc = sun.sun(new_delhi.observer, day, 6.0, "Asia/Kolkata")["dawn"]
    assert datetime_almost_equal(dawn, dawn_calc)


@pytest.mark.parametrize(
    "tz_arg",
    ["Europe/London", zoneinfo.ZoneInfo("Europe/London")],  # type: ignore
)
def test_Sun_ExplicitTzinfoOverridesDatetimeTzinfo(tz_arg):
    manchester = LocationInfo(
        name="Manchester",
        region="UK",
        timezone="Europe/London",
        latitude=53.4808,
        longitude=-2.2426,
    )
    dt_utc = datetime.datetime(2024, 6, 15, tzinfo=datetime.timezone.utc)
    plain_date = datetime.date(2024, 6, 15)

    from_dt = sun.sun(manchester.observer, date=dt_utc, tzinfo=tz_arg)
    from_date = sun.sun(manchester.observer, date=plain_date, tzinfo=tz_arg)

    for key in ("dawn", "sunrise", "noon", "sunset", "dusk"):
        assert from_dt[key].tzinfo == manchester.tzinfo
        assert from_dt[key].utcoffset() == datetime.timedelta(hours=1)
        assert from_dt[key] == from_date[key]


@pytest.mark.parametrize("func", [sun.dawn, sun.sunrise, sun.sunset, sun.dusk])
def test_SunFunctions_ExplicitTzinfoOverridesDatetimeTzinfo(func, london: Location):
    dt_utc = datetime.datetime(2024, 6, 15, tzinfo=datetime.timezone.utc)
    dt_london = datetime.datetime(2024, 6, 15, tzinfo=london.tzinfo)

    res_local_str = func(london.observer, date=dt_utc, tzinfo="Europe/London")
    assert res_local_str.tzinfo == london.tzinfo
    assert res_local_str.utcoffset() == datetime.timedelta(hours=1)

    res_local_tz = func(london.observer, date=dt_utc, tzinfo=london.tzinfo)
    assert res_local_tz.tzinfo == london.tzinfo
    assert res_local_tz.utcoffset() == datetime.timedelta(hours=1)

    res_utc = func(london.observer, date=dt_london, tzinfo=datetime.timezone.utc)
    assert res_utc.tzinfo == datetime.timezone.utc
    assert res_utc.utcoffset() == datetime.timedelta(0)


@pytest.mark.parametrize("func", [sun.dawn, sun.sunrise, sun.sunset, sun.dusk])
def test_SunFunctions_DefaultTzinfoFallback(func, london: Location):
    dt_london = datetime.datetime(2024, 6, 15, tzinfo=london.tzinfo)
    res_aware = func(london.observer, date=dt_london)
    assert res_aware.tzinfo == london.tzinfo
    assert res_aware.utcoffset() == datetime.timedelta(hours=1)

    dt_naive = datetime.datetime(2024, 6, 15)
    res_naive = func(london.observer, date=dt_naive)
    assert res_naive.tzinfo == datetime.timezone.utc

    plain_date = datetime.date(2024, 6, 15)
    res_date = func(london.observer, date=plain_date)
    assert res_date.tzinfo == datetime.timezone.utc


def test_Sun_HighOffsetTimezone_DatetimeMatchesDate(wellington: Location):
    dt_utc = datetime.datetime(2024, 6, 15, tzinfo=datetime.timezone.utc)
    plain_date = datetime.date(2024, 6, 15)

    from_dt = sun.sun(wellington.observer, date=dt_utc, tzinfo=wellington.tzinfo)
    from_date = sun.sun(wellington.observer, date=plain_date, tzinfo=wellington.tzinfo)

    for key in ("dawn", "sunrise", "noon", "sunset", "dusk"):
        assert from_dt[key].tzinfo == wellington.tzinfo
        assert from_dt[key] == from_date[key]


@pytest.mark.parametrize(
    "func",
    [sun.daylight, sun.night, sun.twilight, sun.rahukaalam],
)
def test_SunDerivedFunctions_ExplicitTzinfoOverridesDatetimeTzinfo(
    func, london: Location
):
    dt_utc = datetime.datetime(2024, 6, 15, tzinfo=datetime.timezone.utc)
    start, end = func(london.observer, date=dt_utc, tzinfo=london.tzinfo)
    assert start.tzinfo == london.tzinfo
    assert end.tzinfo == london.tzinfo
    assert start.utcoffset() == datetime.timedelta(hours=1)
    assert end.utcoffset() == datetime.timedelta(hours=1)
