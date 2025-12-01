from django.conf.urls.static import static
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from apps.views import SendCodeAPIView, VerifyCodeAPIView, ChatAPIView, UserProfile, DeleteAccount
from root import settings

urlpatterns = [
    path("delete-account", DeleteAccount.as_view()),
    path('userprofile', UserProfile.as_view()),
    path('chats', ChatAPIView.as_view()),
    path('auth/register', SendCodeAPIView.as_view()),
    path("auth/verify", VerifyCodeAPIView.as_view()),
    # path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh', TokenRefreshView.as_view(), name='token_refresh'),
]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
