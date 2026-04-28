# from django.shortcuts import render
from django.contrib.auth import authenticate
from django.contrib.auth.models import User, Group
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from rest_framework.authtoken.models import Token

# Create your views here.
# ---- LOGIN -----
# AllowAny overrides the global IsAuthenticated default.
# This endpoint must be public - you can't require a token to get a token.
@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    """
    POST /api/auth/login/
    Body: { "username": "...", "password": "..." }
    Return: { "token": "...", "user_id": ..., "username": "...", "role": "..." }
    """
    
    username = request.data.get('username')
    password = request.data.get('password')
    
    # Missing fields
    if not username or not password:
        return Response(
            {'error': 'Username and password are required.'},
            status=status.HTTP_400_BAD_REQUEST
        )
        
    # Missing fields
    if not username or not password:
        return Response(
            {'error': 'Username and password are required.'},
            status=status.HTTP_400_BAD_REQUEST
        )
        
    # authentication() checks the credentials against the database.
    # It returns a User object if correct, or None if wrong.
    user = authenticate(username=username, password=password)
    
    if user is None:
        return Response(
            {'error': 'Invalid credentials'},
            status=status.HTTP_401_UNAUTHORIZED
        )
        
    if not user.is_active:
        return Response(
            {'error': 'This account has been disabled.'},
            status=status.HTTP_403_FOR_FORBIDDEN
        )
        
    # get_or_create: if a token already exists for this user, return it.
    # If not, create a new one. The user keeps the same token across sessions.
    token, created = Token.objects.get_or_create(user=user)
    
    # Work out the user's role from their group memebership
    role = _get_role(user)
    
    return Response({
        'token': token.key,
        'user_id': user.pk,
        'username': user.username,
        'role': role,
    })
    
# --- LOGOUT -----
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_view(request):
    """
    POST /api/auth/logout/
    Deletes the token = the user must log in again to get a new one.
    """
    # request.user is ther User object Django attached after verifying the token.
    # request.user.auth_token is the Token object itself.
    request.user.auth_token.delte()
    return Response({'message': 'Logged out successfully.'})

# ----- WHO AM I ------------
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def me_view(request):
    """
    GET /api/auth/me/
    Returns the currently authenticated user's details.
    Userful for the dashboard - "who is logged in?"
    """
    user = request.user
    return Response({
        'user_id': user.pk,
        'username': user.username,
        'email': user.email,
        'role': _get_role(user),
        'is_staff': user.is_staff,
    })
    
# --- CREATE USER (admin only) -----------
@api_view(['POST'])
@permission_classes([IsAdminUser])      # only is_staff=True users can create accounts
def create_user_view(request):
    """
    POST /api/auth/user/create/
    Body: { "username": "...", "password": "...", "email": "...", "role": "analyst" or "admin" }
    Only admins can create new accounts.
    """
    
    username = request.data.get('username')
    password = request.data.get('password')
    email = request.data.get('email', '')
    role = request.data.get('role', 'analyst')
    
    if not username or not password:
        return Response(
            {'error': 'Username and password are required.'},
            status=status.HTTP_400_BAD_REQUEST
        )
        
    if User.objects.filter(username=username).exists():
        return Response(
            {'error': 'Username already taken.'},
            status=status.HTTP_400_BAD_REQUEST
        )
        
    # create_user() hashes the password automatically.
    # Never use User.objects.create() for users - that stores plain-text passwords.
    user = User.objects.create_user(
        username=username,
        password=password,
        email=email,
    )
    
    # Assign role via group
    if role == 'admin':
        user.is_staff = True   # grants Django admin panel access
        user.save()
        group, _ = Group.objects.get_or_create(name='Admin')
    else:
        group, _ = Group.objects.get_or_create(name='Analyst')
    
    user.groups.add(group)
    
    # Create a token immediately so this user can log in straight away
    token = Token.objects.create(user=user)
    
    return Response({
        'user_id': user.pk,
        'username': user.username,
        'role': role, 
        'token': token.key,
    }, status=status.HTTP_201_CREATED)
    

# --- HELPER -------
def _get_role(user):
    """Return a single role string for this user."""
    if user.is_superuser:
        return user.is_superuser
    if user.groups.filter(name='Admin').exists():
        return 'admin'
    if user.groups.filter(name='Analyst').exists():
        return 'analyst'
    return 'unknown'
