
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from .serializers import UserRegistrationSerializer, UserLoginSerializer, UserProfileSerializer, ChangePasswordSerializer

from .permissions import IsSeller, IsCustomer


class UserRegistrationView(APIView):

    def post(self, request):

        serializer = UserRegistrationSerializer(
            data=request.data
        )

        if serializer.is_valid():
            user = serializer.save()

            return Response(
                {
                    'message': 'User registered successfully.',
                    'user': {
                        'id': user.id,
                        'username': user.username,
                        'email': user.email,
                    }
                },
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )



class UserLoginView(APIView):

    def post(self, request):

        serializer = UserLoginSerializer(
            data=request.data
        )

        if serializer.is_valid():

            return Response(
                {
                    'message': 'Login successful.',
                    'access': serializer.validated_data['access'],
                    'refresh': serializer.validated_data['refresh'],
                    'user': {
                        'id': serializer.validated_data['user'].id,
                        'username': serializer.validated_data['user'].username,
                        'email': serializer.validated_data['user'].email,
                        'role': serializer.validated_data['user'].role,
                    }
                },
                status=status.HTTP_200_OK
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )



class UserProfileView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        user = request.user
        serializer = UserProfileSerializer(user)

        return Response(serializer.data)

    def put(self, request):

        user = request.user

        serializer = UserProfileSerializer(
            user,
            data=request.data
        )

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    def patch(self, request):

        user = request.user

        serializer = UserProfileSerializer(
            user,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )



class ChangePasswordView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        serializer = ChangePasswordSerializer(
            data=request.data,
            context={'request': request}
        )

        if serializer.is_valid():
            serializer.save()

            return Response({
                'message': 'Password changed successfully.'
            })

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


class SellerDashboardView(APIView):

    permission_classes = [IsSeller]

    def get(self, request):

        return Response({
            'message': 'Welcome to Seller Dashboard!'
        })


class CustomerDashboardView(APIView):

    permission_classes = [IsCustomer]

    def get(self, request):

        return Response({
            'message': 'Welcome to Customer Dashboard!'
        })