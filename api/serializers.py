from rest_framework import serializers
from django.contrib.auth.models import User


class RegisterSerializer(serializers.Serializer):

    username = serializers.CharField(max_length=150)

    password = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'}
    )

    company_name = serializers.CharField(max_length=255)

    email = serializers.EmailField()

    def validate_username(self, value):

        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError(
                "This username already exists."
            )

        return value
from .models import KBEntry


class KBEntrySerializer(serializers.ModelSerializer):

    class Meta:

        model = KBEntry

        fields = [
            'id',
            'question',
            'answer',
            'category'
        ]