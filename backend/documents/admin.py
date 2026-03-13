from django.contrib import admin
from .models import Document, Embedding

@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ('title', 'uploaded_by', 'uploaded_at')

@admin.register(Embedding)
class EmbeddingAdmin(admin.ModelAdmin):
    list_display = ('document', 'created_at')
