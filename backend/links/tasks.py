from celery import shared_task
from user_agents import parse

from analytics.geoip import country_for_ip

from .models import Click


def _device(ua_string: str) -> str:
    ua = parse(ua_string or "")
    if ua.is_bot:
        return "bot"
    if ua.is_mobile:
        return "mobile"
    if ua.is_tablet:
        return "tablet"
    return "desktop"


@shared_task(ignore_result=True)
def record_click(link_id: int, ip: str, user_agent: str, referrer: str):
    Click.objects.create(
        link_id=link_id,
        country=country_for_ip(ip),
        device=_device(user_agent),
        referrer=(referrer or "")[:255],
    )
