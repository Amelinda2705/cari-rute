from django.db import models

class Building(models.Model):
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)
    faculty = models.CharField(max_length=100, null=True, blank=True)
    lat = models.FloatField()
    lng = models.FloatField()
    
    walk_node_id = models.BigIntegerField(null=True, blank=True)
    drive_node_id = models.BigIntegerField(null=True, blank=True)

    def __str__(self):
        return self.name


class BikunStop(models.Model):
    name = models.CharField(max_length=100)
    line = models.CharField(max_length=10)
    order = models.IntegerField()
    lat = models.FloatField()
    lng = models.FloatField()
    node_id = models.BigIntegerField(null=True, blank=True)

    def __str__(self):
        return self.name

