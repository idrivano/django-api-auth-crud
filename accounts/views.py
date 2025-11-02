
from django.db import transaction
from django.utils import timezone
from django.contrib.auth import authenticate

from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.decorators import api_view, permission_classes
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from accounts.models import *
from accounts.serializers import *



# Create your views here.
class LoginView(TokenObtainPairView):
    def post(self, request, *args, **kwargs):
        email = request.data.get('email')
        password = request.data.get('password')
        remember_me = request.data.get('remember_me', False)

        user = authenticate(email=email, password=password)
        if user:
            if not user.is_verified:
                return Response({'detail': "This account is not verified."}, status=status.HTTP_401_UNAUTHORIZED)
            
            if not user.is_active:
                return Response({'detail': "This account is blocked. Please contact the administrator."}, status=status.HTTP_403_FORBIDDEN)
        
            user.last_login = timezone.now()
            user.save()
            
            # Generate JWT tokens
            refresh_token = RefreshToken.for_user(user)
            access_token = str(refresh_token.access_token)

            serializer = UserSerializer(user)
            response_data = {
                'detail': "Connected successfully",
                'access_token': access_token,
                'refresh_token': str(refresh_token),
                'data': serializer.data,
            }

            return Response(response_data, status=status.HTTP_200_OK)
        
        return Response({"detail": "Incorrect username or password."}, status=status.HTTP_400_BAD_REQUEST)
      
        
class CustomTokenRefreshView(TokenRefreshView):
    def post(self, request, *args, **kwargs):
        refresh_token = request.data.get('refresh_token')

        if not refresh_token:
            return Response({'detail': 'The refresh token is required.'}, status=status.HTTP_400_BAD_REQUEST)

        request.data._mutable = True
        request.data['refresh'] = refresh_token

        try:
            response = super().post(request, *args, **kwargs)
            tokens = response.data
            access_token = tokens.get('access')
            new_refresh_token = tokens.get('refresh')
            
            response_data = {
                'refreshed': True,
                'access_token': access_token,
                'refresh_token': new_refresh_token,
                'detail': "New tokens generated successfully.",
            }

            return Response(response_data, status=status.HTTP_200_OK)

        except InvalidToken:
            return Response({'detail': 'The refresh token is invalid.'}, status=status.HTTP_401_UNAUTHORIZED)
        except TokenError as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'detail': 'An unexpected error has occurred.'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
def registerView(request):
    try:
        email = request.data.get('email')
        password = request.data.get('password')
        last_name = request.data.get('last_name')
        first_name = request.data.get('first_name')
        phone_number = request.data.get('phone_number')

        if not all([email, password, last_name, first_name]):
            return Response({'detail': 'All fields are required.'}, status=status.HTTP_400_BAD_REQUEST)

        if User.objects.filter(email=email).exists():
            return Response({'detail': 'This email address is already in use, please log in directly.'}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            user = User.objects.create_user(
                username=email,
                email=email,
                password=password,
                last_name=last_name,
                first_name=first_name,
                phone_number=phone_number,
                auth_provider="plateform",
                last_login=timezone.now()
            )
                
        # Generate JWT tokens
        refresh_token = RefreshToken.for_user(user)
        access_token = str(refresh_token.access_token)

        # token = generate_verification_token(user.email)
        # send_verification_email(user, token)

        serializer = UserSerializer(user)
        response_data = {
            'detail': "Account created and logged in successfully.",
            'access_token': access_token,
            'refresh_token': str(refresh_token),
            'data': serializer.data,
        }

        return Response(response_data, status=status.HTTP_200_OK)

    except Exception as e:
        return Response({'detail': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logoutView(request):
    try:
        refresh_token = request.data["refresh_token"]
        token = RefreshToken(refresh_token)
        token.blacklist()

        request.user.last_login = timezone.now()
        request.user.save()

        return Response({'detail': "Successfully logged out."}, status=status.HTTP_200_OK)

    except Exception as e:
        return Response({'detail': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class UserView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        user = request.user
        serializer = UserSerializer(user)
        return Response({'data': serializer.data}, status=status.HTTP_200_OK)
    
    def put(self, request):
        user = request.user

        fields = ['first_name', 'last_name', 'phone_number']
        for field in fields:
            if field in request.data:
                setattr(user, field, request.data[field])

        if 'profile' in request.FILES:
            user.profile = request.FILES['profile']

        user.save()

        serializer = UserSerializer(user)
        return Response({'data': serializer.data}, status=status.HTTP_200_OK)
