from django.shortcuts import render

from rest_framework.generics import ListCreateAPIView,RetrieveUpdateDestroyAPIView

from .models import Project,AssignedProject,Task

from .serializers import ProjectSerializer,AssignedProjectSerializer,TaskSerializer

from datetime import timedelta

from rest_framework_simplejwt.authentication import JWTAuthentication

from authentication.permissions import IsAdmin,IsDeveloper,IsProjectCoordinator

from rest_framework.permissions import IsAuthenticated

from rest_framework.views import APIView

from planner.utils import generate_tasks

from rest_framework.response import Response

from django.db import transaction

from .paginations import CustomPagination

# Create your views here.


class ProjectListCreateView(ListCreateAPIView):

    queryset = Project.objects.filter(active_status =True)

    serializer_class = ProjectSerializer

    pagination_class = CustomPagination

    authentication_classes = [JWTAuthentication]

    def get_permissions(self):

        permissions = []

        if self.request.method in ['GET']:

            permissions = [IsAuthenticated]

        elif self.request.method in ['POST']:

            permissions = [IsAdmin]

        return [permission() for permission in permissions]

class ProjectRetrieveUpdateDestroyView(RetrieveUpdateDestroyAPIView):

    queryset = Project.objects.filter(active_status =True)
    
    serializer_class = ProjectSerializer

    lookup_field = 'uuid'

    authentication_classes = [JWTAuthentication]

    def get_permissions(self):
    
            permissions = []
    
            if self.request.method in ['GET']:
    
                permissions = [IsAuthenticated]
    
            elif self.request.method in ['PATCH','DELETE']:
    
                permissions = [IsAdmin]
    
            return [permission() for permission in permissions]

    def perform_destroy(self, instance):

        instance.active_status = False

        instance.save()

class AssignedProjectListCreateView(ListCreateAPIView):

    queryset = AssignedProject.objects.filter(active_status=True).select_related('project','coordinator').prefetch_related('developers')

    serializer_class = AssignedProjectSerializer

    pagination_class = CustomPagination

    authentication_classes = [JWTAuthentication]

    def get_permissions(self):
    
            permissions = []
    
            if self.request.method in ['GET']:
    
                permissions = [IsAuthenticated]
    
            elif self.request.method in ['POST']:
    
                permissions = [IsAdmin]
    
            return [permission() for permission in permissions]

    def perform_create(self, serializer):

        duration = serializer.validated_data.get('duration')
        tentative_start_date = serializer.validated_data.get('tentative_start_date')
        tentative_end_date = tentative_start_date + timedelta(days = duration*30)

        serializer.save(tentative_end_date = tentative_end_date)

class AssignedProjectRetrieveUpdateDestroyView(RetrieveUpdateDestroyAPIView):

    queryset = AssignedProject.objects.filter(active_status=True).select_related('project','coordinator').prefetch_related('developers')
    
    serializer_class = AssignedProjectSerializer

    lookup_field = 'uuid'

    authentication_classes = [JWTAuthentication]

    def get_permissions(self):
    
            permissions = []
    
            if self.request.method in ['GET']:
    
                permissions = [IsAuthenticated]
    
            elif self.request.method in ['PATCH','DELETE']:
    
                permissions = [IsAdmin]
    
            return [permission() for permission in permissions]

    def perform_update(self, serializer):

        duration = serializer.validated_data.get('duration')

        tentative_start_date = serializer.validated_data.get('tentative_start_date')

        if duration and tentative_start_date:

            tentative_end_date = tentative_start_date + timedelta(days = duration*30)

            serializer.save(tentative_end_date = tentative_end_date) 
            

        elif duration:

            tentative_start_date = serializer.instance.tentative_start_date

            tentative_end_date = tentative_start_date + timedelta(days = duration*30)

            serializer.save(tentative_end_date = tentative_end_date) 

        elif tentative_start_date:

            duration = serializer.instance.duration

            tentative_end_date = tentative_start_date + timedelta(days = duration*30)

            serializer.save(tentative_end_date = tentative_end_date)

    def perform_destroy(self, instance):

        instance.active_status = False

        instance.save()


class TaskListCreateView(ListCreateAPIView):

     pagination_class = CustomPagination

     serializer_class = TaskSerializer

     def get_queryset(self):

          assigned_project_uuid = self.request.query_params.get('apuuid')

          assigned_project = AssignedProject.objects.get(uuid=assigned_project_uuid)

          tasks = assigned_project.tasks.filter(active_status=True).select_related('assigned_project','assigned_to')

          return tasks

class TaskRetrieveUpdateDestroyView(RetrieveUpdateDestroyAPIView):

     queryset = Task.objects.filter(active_status=True).select_related('assigned_project','assigned_to')

     serializer_class = TaskSerializer

     lookup_field = 'uuid'


     def perform_destroy(self, instance):

        instance.active_status = False

        instance.save()

class TaskCreateWithAI(APIView):

     def post(self,request,*args,**kwargs):

          uuid = kwargs.get('uuid')

          assigned_project = AssignedProject.objects.get(uuid=uuid)

          tasks = generate_tasks(assigned_project)

          generated =[Task(assigned_project=assigned_project,
                           assigned_to_id = task.developer_id,
                           title=task.title,
                           description =task.description,
                           priority=task.priority) for task in tasks.tasks]
          
          with transaction.atomic():

            Task.objects.bulk_create(generated)

            data = {'task created successfully'}

            return Response(data,status=201)

          data = {'msg':'failed to create tasks'}

          return Response(data,status=400)
