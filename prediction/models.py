
from django.db import models
from django.contrib.auth.models import User


class PredictionHistory(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    job_title = models.CharField(max_length=255)
    company_name = models.CharField(max_length=255, default="")
    job_description = models.TextField()
    requirements = models.TextField(blank=True, default="")
    benefits = models.TextField(blank=True, default="")
    prediction = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Prediction History"
        verbose_name_plural = "Prediction Histories"

    def __str__(self):
        return self.job_title
