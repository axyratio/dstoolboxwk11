from django.db import models
from django.conf import settings

class Document(models.Model):
    file        = models.FileField(upload_to="documents/")
    title       = models.CharField(max_length=255, blank=True)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title or str(self.file)


class Embedding(models.Model):
    document    = models.ForeignKey(Document, on_delete=models.CASCADE, related_name="embeddings")
    chunk_index = models.PositiveIntegerField(default=0)
    chunk_text  = models.TextField()
    vector_json = models.TextField()
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["document", "chunk_index"]

    def __str__(self):
        return f"Embedding doc={self.document_id} chunk={self.chunk_index}"
