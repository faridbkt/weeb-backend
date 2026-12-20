from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status, generics
from rest_framework.permissions import AllowAny, IsAuthenticated

from .serializers import UserSerializer, LoginSerializer, LogoutSerializer, UserProfileSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError



@api_view(['POST'])
@permission_classes([AllowAny])
def user_register(request):

    serializer = UserSerializer(data=request.data)

    if serializer.is_valid():
        serializer.save()
        return Response(
            {
            "message": "Votre compte a été créé. Il est en attente de validation par un administrateur.",
            "user": serializer.data
            },

            status=status.HTTP_201_CREATED
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )

@api_view(['POST'])
@permission_classes([AllowAny])
def user_login(request):

    serializer = LoginSerializer(data=request.data)

    if serializer.is_valid():
       
        return Response(
            serializer.validated_data,
            status=status.HTTP_200_OK
        )

    return Response(
        serializer.errors,
        status=status.HTTP_401_UNAUTHORIZED
    )

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def user_logout(request):
    serializer = LogoutSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    try:
        refresh_token = RefreshToken(serializer.validated_data['refresh'])

        if str(refresh_token['user_id']) != str(request.user.id):
            return Response(
                {"message": "Ce token ne correspond pas à l'utilisateur connecté."},
                status=status.HTTP_403_FORBIDDEN
            )

        refresh_token.blacklist()

    except TokenError:
        return Response(
            {"message": "Refresh token invalide ou déjà révoqué."},
            status=status.HTTP_401_UNAUTHORIZED
        )

    return Response(
        {"message": "Déconnexion réussie."},
        status=status.HTTP_200_OK
    )

class UserProfileView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user
