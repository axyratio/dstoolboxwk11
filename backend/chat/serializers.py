from rest_framework import serializers
from chat.models import Conversation, Message

class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Message
        fields = ["id", "conversation", "sent_by_user", "text", "timestamp"]
        read_only_fields = ["timestamp"]

class ConversationSerializer(serializers.ModelSerializer):
    messages      = MessageSerializer(many=True, read_only=True)
    message_count = serializers.SerializerMethodField()
    class Meta:
        model  = Conversation
        fields = ["id", "user", "started_at", "updated_at", "message_count", "messages"]
        read_only_fields = ["user", "started_at", "updated_at"]
    def get_message_count(self, obj):
        return obj.messages.count()
