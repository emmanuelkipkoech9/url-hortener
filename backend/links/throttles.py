from rest_framework.throttling import AnonRateThrottle, UserRateThrottle


class CreateLinkThrottle(UserRateThrottle):
    scope = "create_link"


class RedirectThrottle(AnonRateThrottle):
    scope = "redirect"
