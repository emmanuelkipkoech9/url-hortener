from datetime import timedelta

from django.db.models import Count
from django.db.models.functions import TruncDate
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView

from links.models import Click, Link


class LinkStatsView(APIView):
    """GET /api/links/<id>/stats/?days=30"""

    def get(self, request, pk):
        link = get_object_or_404(Link, pk=pk, owner=request.user)
        days = min(int(request.query_params.get("days", 30)), 365)
        since = timezone.now() - timedelta(days=days)
        clicks = Click.objects.filter(link=link, clicked_at__gte=since)

        def breakdown(field):
            rows = clicks.values(field).annotate(n=Count("id")).order_by("-n")[:10]
            return [{"label": r[field] or "Unknown", "count": r["n"]} for r in rows]

        per_day = (
            clicks.annotate(day=TruncDate("clicked_at"))
            .values("day").annotate(n=Count("id")).order_by("day")
        )
        return Response({
            "total": clicks.count(),
            "per_day": [{"date": r["day"].isoformat(), "count": r["n"]} for r in per_day],
            "countries": breakdown("country"),
            "devices": breakdown("device"),
            "referrers": breakdown("referrer"),
        })
