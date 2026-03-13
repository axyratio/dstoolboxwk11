import logging
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from documents.models import Document, Embedding
from documents.serializers import DocumentSerializer, EmbeddingSerializer
from documents.document_service import ingest_document

logger = logging.getLogger(__name__)

class DocumentViewSet(viewsets.ModelViewSet):
    queryset = Document.objects.all().order_by("-uploaded_at")
    serializer_class = DocumentSerializer

    def perform_create(self, serializer):
        document = serializer.save(uploaded_by=self.request.user)
        _trigger_ingest(document)

    @action(detail=True, methods=["post"], url_path="ingest")
    def ingest(self, request, pk=None):
        document = self.get_object()
        count = _trigger_ingest(document)
        return Response({"detail": f"ingested {count} chunks", "doc_id": document.id})

class EmbeddingViewSet(viewsets.ModelViewSet):
    queryset = Embedding.objects.select_related("document").all()
    serializer_class = EmbeddingSerializer

def _trigger_ingest(document):
    try:
        count = ingest_document(document)
        logger.info("[Views] ingest done doc_id=%s chunks=%d", document.id, count)
        return count
    except Exception as e:
        logger.error("[Views] ingest failed: %s", e); return 0
