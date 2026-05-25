import django_filters
from .models import Event, EventEditRequest


class EventFilter(django_filters.FilterSet):
    start_date__gte = django_filters.DateFilter(field_name="start_date", lookup_expr="gte")
    end_date__lte = django_filters.DateFilter(field_name="end_date", lookup_expr="lte")
    virtual = django_filters.BooleanFilter(method="filter_virtual", label="Virtual only")
    topics = django_filters.CharFilter(method="filter_topics", label="Topic IDs (comma-separated)")

    def filter_virtual(self, queryset, name, value):
        if value:
            return queryset.filter(location="")
        return queryset

    def filter_topics(self, queryset, name, value):
        ids = [int(x.strip()) for x in value.split(",") if x.strip().isdigit()]
        if ids:
            return queryset.filter(topics__in=ids).distinct()
        return queryset

    status__in = django_filters.CharFilter(method="filter_status_in", label="Statuses (comma-separated)")

    def filter_status_in(self, queryset, name, value):
        statuses = [s.strip() for s in value.split(",") if s.strip()]
        if statuses:
            return queryset.filter(status__in=statuses)
        return queryset

    class Meta:
        model = Event
        fields = ["organizer", "status", "status__in", "start_date__gte", "end_date__lte", "virtual", "topics"]


class EventEditRequestFilter(django_filters.FilterSet):
    request_status__in = django_filters.CharFilter(method="filter_status_in", label="Statuses (comma-separated)")

    def filter_status_in(self, queryset, name, value):
        statuses = [s.strip() for s in value.split(",") if s.strip()]
        if statuses:
            return queryset.filter(request_status__in=statuses)
        return queryset

    class Meta:
        model = EventEditRequest
        fields = ["event", "request_status", "request_status__in"]
