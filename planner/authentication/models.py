from django.db import models

from django.contrib.auth.models import AbstractUser

# Create your models here.

class RoleChoices(models.TextChoices):

    ADMIN ='admin','admin'
    PROJECT_COORDINATOR = 'Project Coordinator','Project Coordinator'
    DEVELOPER ='Developer','Developer'

class DesignationChoices(models.TextChoices):

    FRONTEND ='Frontend Developer','Frontend Developer'

    BACKEND ='Backend Developer','Backend Developer'

    FULLSTACK ='Fullstack Developer','Fullstack Developer'

    UI_UX = 'UI/UX Designer','UI/UX Designer'

    TESTER ='Software Tester','Software Tester'

class Profile(AbstractUser):

    role = models.CharField(max_length=30,choices=RoleChoices.choices)

    designation =models.CharField(max_length=30,choices=DesignationChoices.choices,null=True,blank=True)


    def __str__(self):

        return f'{self.username}-{self.designation}'

    class Meta:

        verbose_name = 'Profile'
        verbose_name_plural = 'Profiles'

        