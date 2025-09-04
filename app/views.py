from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import Client, Project
from .serializers import ClientSerializer, ProjectSerializer


@api_view(['POST'])
def register_user(request):
    """
    Register a new user and generate token
    """
    username = request.data.get('username')
    password = request.data.get('password')

    if not username or not password:
        return Response({"error": "Username and password are required"}, status=status.HTTP_400_BAD_REQUEST)

    if User.objects.filter(username=username).exists():
        return Response({"error": "Username already exists"}, status=status.HTTP_400_BAD_REQUEST)

    user = User.objects.create_user(username=username, password=password)
    token = Token.objects.create(user=user)

    return Response({
        "id": user.id,
        "username": user.username,
        "token": token.key
    }, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_clients(request):
    """
    List all clients
    """
    clients = Client.objects.all()
    serializer = ClientSerializer(clients, many=True)
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_client(request):
    """
    Create a new client
    """
    serializer = ClientSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(created_by=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def retrieve_client(request, pk):
    """
    Retrieve a client by ID
    """
    client = get_object_or_404(Client, pk=pk)
    serializer = ClientSerializer(client)
    return Response(serializer.data)

@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def update_client(request, pk):
    """
    Update a client (PUT full update, PATCH partial)
    """
    client = get_object_or_404(Client, pk=pk)
    serializer = ClientSerializer(client, data=request.data, partial=(request.method=='PATCH'))
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_client(request, pk):
    """
    Delete a client
    """
    client = get_object_or_404(Client, pk=pk)
    client.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_project(request, client_id):
    """
    Create a project for a client and assign users
    """
    client = get_object_or_404(Client, id=client_id)
    project_name = request.data.get('project_name', 'Django Python Machine Test')
    user_ids = request.data.get('users', [])

    project = Project.objects.create(project_name=project_name, client=client, created_by=request.user)
    if user_ids:
        project.users.set([user['id'] for user in user_ids])
    project.save()

    serializer = ProjectSerializer(project)
    return Response(serializer.data, status=status.HTTP_201_CREATED)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_user_projects(request):
    """
    List all projects assigned to the logged-in user
    """
    projects = Project.objects.filter(users=request.user)
    serializer = ProjectSerializer(projects, many=True)
    return Response(serializer.data)
