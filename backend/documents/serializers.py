from rest_framework import serializers
from documents.models import Document, Embedding

class DocumentSerializer(serializers.ModelSerializer):
    embedding_count = serializers.SerializerMethodField()
    class Meta:
        model  = Document
        fields = ["id", "title", "file", "uploaded_by", "uploaded_at", "embedding_count"]
        read_only_fields = ["uploaded_by", "uploaded_at"]
    def get_embedding_count(self, obj):
        return obj.embeddings.count()

class EmbeddingSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Embedding
        fields = ["id", "document", "chunk_index", "chunk_text", "created_at"]
