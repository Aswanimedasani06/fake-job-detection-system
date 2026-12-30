from django.contrib import admin
from .models import PredictionHistory


@admin.register(PredictionHistory)
class PredictionHistoryAdmin(admin.ModelAdmin):
    list_display = (
        "job_title",
        "company_name",
        "prediction",
        "created_at",
    )

    search_fields = (
        "job_title",
        "company_name",
        "prediction",
    )

    list_filter = (
        "prediction",
        "created_at",
    )

    ordering = ("-created_at",)
