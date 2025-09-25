from django.urls import path
from . import views
from rest_framework_simplejwt.views import TokenRefreshView
from django.contrib.auth.views import LogoutView

urlpatterns = [
    path('', views.index, name='base'),
    path('predict/', views.predict, name='predict'),
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', LogoutView.as_view(next_page='/'), name='logout'),
    path('api/predict/', views.api_predict, name='api_predict'),
    path('api/token/', views.MyTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/register/', views.register_user, name='register'),
    path('api/profile/', views.get_user_profile, name='profile'),
    path('api/tokens/', views.get_user_tokens, name='get_tokens'),
]
