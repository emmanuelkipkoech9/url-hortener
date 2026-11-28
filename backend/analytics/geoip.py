from functools import lru_cache
from pathlib import Path

from django.conf import settings


@lru_cache(maxsize=1)
def _reader():
    if not settings.GEOIP_PATH:
        return None
    path = Path(settings.GEOIP_PATH) / "GeoLite2-Country.mmdb"
    if not path.exists():
        return None
    import geoip2.database
    return geoip2.database.Reader(str(path))


def country_for_ip(ip: str) -> str:
    reader = _reader()
    if not reader or not ip:
        return ""
    try:
        return reader.country(ip).country.iso_code or ""
    except Exception:
        return ""
