from django.urls import path

from .views import LinkStatsView

urlpatterns = [path("links/<int:pk>/stats/", LinkStatsView.as_view())]
