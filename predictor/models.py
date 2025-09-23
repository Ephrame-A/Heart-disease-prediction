from django.db import models

class Prediction(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    input_data = models.JSONField()
    result = models.IntegerField()

    def __str__(self):
        return f"Prediction {self.id} -> {self.result}"
