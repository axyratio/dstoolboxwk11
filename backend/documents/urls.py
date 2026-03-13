from django.urls import include, path
from rest_framework.routers import DefaultRouter
from documents.views import DocumentViewSet, EmbeddingViewSet

router = DefaultRouter()
router.register(r"documents",  DocumentViewSet,  basename="document")
router.register(r"embeddings", EmbeddingViewSet, basename="embedding")
urlpatterns = [path("", include(router.urls))]
