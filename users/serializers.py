from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):

    email = serializers.EmailField(required=True)
    first_name = serializers.CharField(required=True, max_length=150)
    last_name = serializers.CharField(required=True, max_length=150)
    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
    )

    class Meta:
        model = User
        fields = ['id','first_name','last_name','email', 'password']
        read_only_fields = ["id"]

    def validate_email(self, value):
        email = value.strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError("Cette adresse e-mail est déjà utilisée.")
        return email

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class LoginSerializer (TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        return data

class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()

class UserProfileSerializer (serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id','first_name','last_name','email','is_active', 'is_staff', 'is_superuser']
        read_only_fields = ["id", "email", "is_active", "is_staff", "is_superuser"]