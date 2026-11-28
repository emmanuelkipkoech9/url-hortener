from django.core.cache import cache
from django.db.models import Count
from django.http import Http404, HttpResponse, HttpResponseRedirect
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import AllowAny

from .models import Link
from .serializers import LinkSerializer
from .tasks import record_click
from .throttles import CreateLinkThrottle, RedirectThrottle

CACHE_TTL = 60 * 10


class LinkViewSet(viewsets.ModelViewSet):
    serializer_class = LinkSerializer

    def get_queryset(self):
        return Link.objects.filter(owner=self.request.user).annotate(click_count=Count("clicks"))

    def get_throttles(self):
        if self.action == "create":
            return [CreateLinkThrottle()]
        return super().get_throttles()

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    def perform_update(self, serializer):
        link = serializer.save()
        cache.delete(f"link:{link.code}")  # keep the redirect cache honest

    def perform_destroy(self, instance):
        cache.delete(f"link:{instance.code}")
        instance.delete()


def _client_ip(request) -> str:
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    return forwarded.split(",")[0].strip() if forwarded else request.META.get("REMOTE_ADDR", "")


@api_view(["GET"])
@permission_classes([AllowAny])
@throttle_classes([RedirectThrottle])
def redirect_view(request, code):
    key = f"link:{code}"
    data = cache.get(key)
    if data is None:
        data = Link.objects.filter(code=code).values("id", "target_url", "is_active", "expires_at").first()
        if data is None:
            raise Http404
        cache.set(key, data, CACHE_TTL)

    expired = data["expires_at"] and data["expires_at"] < timezone.now()
    if not data["is_active"] or expired:
        return HttpResponse("This link is no longer available.", status=410)

    record_click.delay(
        data["id"],
        _client_ip(request),
        request.META.get("HTTP_USER_AGENT", ""),
        request.META.get("HTTP_REFERER", ""),
    )
    return HttpResponseRedirect(data["target_url"])
