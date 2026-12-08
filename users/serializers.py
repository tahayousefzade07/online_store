from django.db.models import Q
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework import serializers

from .models import User


class UserRegistrationSerializer(serializers.ModelSerializer):

    username = serializers.CharField(
        required=False,
        allow_blank=True,
        allow_null=True,
        validators=[]
    )

    email = serializers.EmailField(
        required=False,
        allow_blank=True,
        allow_null=True,
        validators=[]
    )

    password = serializers.CharField(
        write_only=True,
        min_length=8,
        style={'input_type': 'password'}
    )

    class Meta:
        model = User
        fields = (
            'username',
            'email',
            'password',
        )

    def validate(self, attrs):

        username = attrs.get('username')
        email = attrs.get('email')

        if not username:
            attrs['username'] = None

        if not email:
            attrs['email'] = None

        if not attrs.get('username') and not attrs.get('email'):
            raise serializers.ValidationError(
                'Username or email is required.'
            )

        if attrs.get('username') and User.objects.filter(
            username=attrs['username']
        ).exists():
            raise serializers.ValidationError({
                'username': 'This username is already taken.'
            })

        if attrs.get('email') and User.objects.filter(
            email=attrs['email']
        ).exists():
            raise serializers.ValidationError({
                'email': 'This email is already registered.'
            })

        return attrs

    def create(self, validated_data):
        password = validated_data.pop('password')

        if not validated_data.get('email'):
            validated_data['email'] = None

        if not validated_data.get('username'):
            validated_data['username'] = None

        user = User(**validated_data)
        user.set_password(password)
        user.save()

        return user


class UserLoginSerializer(serializers.Serializer):

    identifier = serializers.CharField()
    password = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'}
    )

    def validate(self, attrs):

        identifier = attrs.get('identifier')
        password = attrs.get('password')

        # Find user by username or email
        users = User.objects.filter(
            Q(username=identifier) |
            Q(email__iexact=identifier)
        ).distinct()

        # Check if exactly one user exists
        if users.count() != 1:
            raise serializers.ValidationError(
                'Invalid username/email or password.'
            )

        user = users.first()

        # Check password
        if not user.check_password(password):
            raise serializers.ValidationError(
                'Invalid username/email or password.'
            )

        # Check account status
        if not user.is_active:
            raise serializers.ValidationError(
                'This account is inactive.'
            )

        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)

        attrs['user'] = user
        attrs['refresh'] = str(refresh)
        attrs['access'] = str(refresh.access_token)

        return attrs



class UserProfileSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = (
            'username',
            'email',
            'first_name',
            'last_name',
        )

    def validate(self, attrs):

        username = attrs.get('username', self.instance.username)
        email = attrs.get('email', self.instance.email)

        if not username and not email:
            raise serializers.ValidationError(
                'Username or email is required.'
            )

        return attrs


class ChangePasswordSerializer(serializers.Serializer):

    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(
        write_only=True,
        min_length=8
    )

    def validate_old_password(self, value):

        user = self.context['request'].user

        if not user.check_password(value):
            raise serializers.ValidationError(
                'Current password is incorrect.'
            )

        return value

    def save(self):

        user = self.context['request'].user

        user.set_password(self.validated_data['new_password'])
        user.save()

        return user