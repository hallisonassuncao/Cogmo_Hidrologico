from django.urls import path

from . import views

urlpatterns = [
    path("", views.ApiRootView.as_view(), name="api-root"),
    path("stations", views.StationListView.as_view(), name="station-list"),
    path("stations/", views.StationListView.as_view(schema=None)),
    path("stations/<str:station_id>/summary", views.StationSummaryView.as_view(), name="station-summary"),
    path("stations/<str:station_id>/summary/", views.StationSummaryView.as_view(schema=None)),
    path("stations/<str:station_id>/series", views.StationSeriesView.as_view(), name="station-series"),
    path("stations/<str:station_id>/series/", views.StationSeriesView.as_view(schema=None)),
]
