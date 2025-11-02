from django.urls import path

from accounts.views import *


urlpatterns = [
    # Auth URL
    path('logout/', logoutView, name='user-logout'),
    path('register/', registerView, name='user-register'),
    path('login/', LoginView.as_view(), name='user-login'),
    path('refresh/token/', CustomTokenRefreshView.as_view(), name='user-token-refresh'),

    # User URL
    path('user/', UserView.as_view(), name='user-detail'),
    path('user/update/', UserView.as_view(), name='user-update'),
]