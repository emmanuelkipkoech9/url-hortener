from django.conf import settings
from rest_framework import serializers

from .models import Link, generate_code


class LinkSerializer(serializers.ModelSerializer):
    short_url = serializers.SerializerMethodField()
    click_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Link
        fields = ["id", "code", "target_url", "short_url", "is_active", "expires_at", "created_at", "click_count"]
        read_only_fields = ["id", "created_at"]
        extra_kwargs = {"code": {"required": False}}

    def get_short_url(self, obj):
        return f"{settings.SHORT_BASE_URL}/{obj.code}/"

    def validate_target_url(self, value):
        if not value.startswith(("http://", "https://")):
            raise serializers.ValidationError("Use a link that starts with http:// or https://")
        return value

    def create(self, validated_data):
        if not validated_data.get("code"):
            for _ in range(5):  # retry on rare collisions; the unique constraint is the real guard
                code = generate_code()
                if not Link.objects.filter(code=code).exists():
                    validated_data["code"] = code
                    break
            else:
                raise serializers.ValidationError("Could not generate a unique code. Try again.")
        return super().create(validated_data)
