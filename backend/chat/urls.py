from django.urls import path
from chat.views import simple_chat

urlpatterns = [
    path("", simple_chat, name="chat"),
]
