from rest_framework import serializers

from . models import Profile

class ProfileSerializer(serializers.ModelSerializer):

    class Meta:

        model = Profile

        fields = ['username','password','first_name','role']

        extra_kwargs = {
            'password':{

                'write_only':True
            }
        }