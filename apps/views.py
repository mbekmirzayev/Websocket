from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.generics import RetrieveUpdateAPIView
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.models import Chat
from apps.serializers import SendCodeSerializer, VerifyCodeSerializer
from apps.serializers.users import ChatModelSerializer, UserModelSerializer, DeleteAccountSerializer
from apps.utils import send_code


@extend_schema(tags=["Auth"])
class SendCodeAPIView(APIView):
    serializer_class = SendCodeSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        valid, _ttl = send_code(data['phone'])
        if valid:
            return Response({'message': "sms code sent"})

        return Response({'message': f'You have {_ttl} seconds left'})


@extend_schema(tags=["Auth"])
class VerifyCodeAPIView(APIView):
    serializer_class = VerifyCodeSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(serializer.get_data(), status=status.HTTP_201_CREATED)


@extend_schema(tags=["Chats"])
class ChatAPIView(APIView):
    permission_classes = [IsAuthenticated, ]

    def get(self, request):
        user = request.user
        chats = Chat.objects.filter(members=user)
        serializer = ChatModelSerializer(chats, many=True)
        return Response(serializer.data)


@extend_schema(tags=["Profile"])
class UserProfile(RetrieveUpdateAPIView):
    serializer_class = UserModelSerializer
    permission_classes = [IsAuthenticated, ]
    parser_classes = [MultiPartParser, FormParser]

    def get_object(self):
        return self.request.user


@extend_schema(
    request=DeleteAccountSerializer,
    responses={200: None},
    tags=["Delete Account"]
)
class DeleteAccount(APIView):
    permission_classes = [IsAuthenticated, ]

    def post(self, request):
        serializer = DeleteAccountSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = request.user
        user.delete()

        return Response(
            {"message": "Account deleted successfully"},
            status=status.HTTP_200_OK
        )
