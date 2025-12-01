from typing import Any

from rest_framework.exceptions import ValidationError
from rest_framework.fields import CharField, IntegerField, SerializerMethodField, BooleanField
from rest_framework.serializers import ModelSerializer, Serializer
from rest_framework_simplejwt.tokens import RefreshToken

from apps.models import Chat
from apps.models.users import User
from apps.utils import normalize_phone, check_phone


class UserModelSerializer(ModelSerializer):
    class Meta:
        model = User
        fields = 'id', 'phone', 'first_name', 'last_name', 'bio',


class SendCodeSerializer(Serializer):
    phone = CharField(default='998901001010')

    def validate_phone(self, phone):
        return normalize_phone(phone)


class VerifyCodeSerializer(Serializer):
    phone = CharField(default='998901001010')
    code = IntegerField()

    def validate_phone(self, phone):
        return normalize_phone(phone)

    def validate(self, attrs: dict[str, Any]) -> dict[Any, Any]:
        is_valid = check_phone(**attrs)
        if not is_valid:
            raise ValidationError({'message': 'invalid or expired code'})

        self.user, self.is_new = User.objects.get_or_create(phone=attrs['phone'])

        return attrs

    @classmethod
    def get_token(cls, user):
        return RefreshToken.for_user(user)

    def get_data(self):
        refresh = self.get_token(self.user)
        user_data = UserModelSerializer(self.user).data

        tokens = {
            'access_token': str(refresh.access_token),
            'refresh_token': str(refresh)
        }

        data = {
            'message': 'success',
            'data': {**tokens, **user_data, 'is_new': self.is_new}
        }
        return data


class ChatModelSerializer(ModelSerializer):
    full_name = SerializerMethodField()
    last_message = SerializerMethodField()
    last_message_created_at = SerializerMethodField()

    class Meta:
        model = Chat
        fields = ['id', 'full_name', 'image', 'last_message', 'last_message_created_at']

    def get_full_name(self, obj):
        user = obj.members.first()
        if user:
            return f"{user.first_name} {user.last_name}"
        return ''

    def get_last_message(self, obj):
        last_msg = obj.messages.order_by('-created_at').first()
        return last_msg.message if last_msg else ''

    def get_last_message_created_at(self, obj):
        last_msg = obj.messages.order_by('-created_at').first()
        return last_msg.created_at if last_msg else ''


class DeleteAccountSerializer(Serializer):
    are_you_sure = BooleanField()

    def validate_are_you_sure(self, value):
        if value is not True:
            raise ValidationError("Confirm delete = true bo‘lishi kerak.")
        return value
