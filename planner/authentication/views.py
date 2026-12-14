from django.shortcuts import render

from rest_framework.views import APIView

from rest_framework.response import Response

from rest_framework_simplejwt.tokens import RefreshToken

from django.contrib.auth import authenticate

from . serializers import ProfileSerializer

from planner.utils import send_email

import threading


# Create your views here.

class LoginView(APIView):

    def post(self,request,*args,**kwargs):

        username = request.data.get('username')

        password = request.data.get('password')

        user = authenticate(username=username,password=password)

        if user:
            
            refresh_token=RefreshToken.for_user(user)

            access_token = refresh_token.access_token

            data = {'access_token':str(access_token),'refresh_token':str(refresh_token)}

            status = 200

        else:

            data = {'msg:invalid username or password'}

            status = 400

        return Response(data,status)


class RegisterView(APIView):

    serializer_class = ProfileSerializer


    def post(self,request,*args,**kwargs):

        serializer = self.serializer_class(data=request.data)

        if serializer.is_valid():

            username = serializer.validated_data.get('username')

            password = serializer.validated_data.get('password')

            user = serializer.save()

            user.email = username

            user.set_password(password)

            user.save()

            recipient = user.email

            subject = 'Cake Tales | Successfull Registration'

            template = 'emails/registration.html'

            context = {'name' :user.first_name}

            send_email(recipient,subject,template,context)

        ## Thread class
## target : attribute in thread cls to call the function
## args : to pass arguments


            # thread = threading.Thread(target = send_email,args = (recipient,subject,template,context))

            ## start() : to start the thread
            
            # thread.start()

            data = {'msg:user created successfully'}

            return Response(data,status=201)
        return Response(serializer.errors,status=400)



