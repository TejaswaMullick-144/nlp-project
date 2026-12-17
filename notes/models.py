from django.db import models


class StudySet(models.Model):
    owner = models.CharField(max_length=64, db_index=True)
    title = models.CharField(max_length=100)
    source = models.TextField()
    result = models.JSONField()
    best = models.PositiveSmallIntegerField(null=True)
    created = models.DateTimeField(auto_now_add=True)
