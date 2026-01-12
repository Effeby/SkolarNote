# signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings

from .models import CustomUser
from skolarnoteHome.models import StudentProfile


@receiver(post_save, sender=CustomUser)
def create_student_profile(sender, instance, created, **kwargs):
    """
    Crée automatiquement un StudentProfile
    lorsqu'un utilisateur étudiant est créé.
    """
    if created and instance.role == CustomUser.ETUDIANT:
        StudentProfile.objects.create(
            user=instance,
            classe=instance.classe,
            filiere=instance.filiere,
        )
