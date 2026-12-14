from django.db import models

from django_ckeditor_5.fields import CKEditor5Field

import uuid


# Create your models here.


class BaseClass(models.Model):

    uuid = models.UUIDField(unique=True,default=uuid.uuid4)

    active_status = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:

        abstract =True

class Project(BaseClass):

    name = models.CharField(max_length=255)

    description = CKEditor5Field()

    documentation = models.FileField(upload_to='documentations/')

    class Meta :

        verbose_name = 'Project'

        verbose_name_plural = 'Projects'

    def __str__(self):

        return self.name

class AssignedProject(BaseClass):

    project = models.OneToOneField('Project',on_delete=models.PROTECT)

    coordinator = models.ForeignKey('authentication.Profile',on_delete=models.PROTECT,related_name='coordinator')

    developers = models.ManyToManyField('authentication.Profile',related_name='developers')

    duration = models.IntegerField()

    tentative_start_date = models.DateField()

    tentative_end_date = models.DateField()

    project_completed = models.BooleanField(default=False)

    class Meta:

        verbose_name =  'Assigned Projects'

        verbose_name_plural =  'Assigned Projects'

    def __str__(self):

        return self.project.name

class PriorityChoices(models.TextChoices):

    LOW = 'Low','Low'

    MEDIUM = 'Medium','Medium'

    HIGH = 'High','High'

class Task(BaseClass):

    assigned_project = models.ForeignKey('AssignedProject',on_delete=models.PROTECT,related_name='tasks')

    assigned_to = models.ForeignKey('authentication.Profile',on_delete=models.PROTECT)

    title = models.CharField(max_length=255)

    description = models.TextField()

    priority = models.CharField(max_length=20,choices=PriorityChoices.choices)

    start_date = models.DateField(null=True,blank=True)

    end_date = models.DateField(null=True,blank=True)

    completed = models.BooleanField(default=False)

    class Meta:

        verbose_name =  'Tasks'

        verbose_name_plural =  'Tasks'

    def __str__(self):

        return f'{self.title}-{self.assigned_to.first_name}'



    