from io import BytesIO
from zipfile import ZipFile

import pytest

from afrie.market import acquire, parse


def test_archive(monkeypatch):
    def pack(name):
        b = BytesIO()
        with ZipFile(b, "w") as z:
            z.writestr(name, "Date,USD,JPY,GBP\n2020-01-02,1,2,3\n2020-01-01,2,3,4")
        return b.getvalue()

    with pytest.raises(ValueError):
        parse(pack("../x"))
    assert parse(pack("eurofxref-hist.csv")).USD.iloc[0] == 2

    def offline(*args, **kwargs):
        raise TimeoutError

    monkeypatch.setattr("requests.get", offline)
    with pytest.raises(TimeoutError):
        acquire()
