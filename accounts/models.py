from django.db import models
from django.contrib.auth.models import (AbstractBaseUser, PermissionsMixin, BaseUserManager)
from django.utils import timezone

# Create your models here.

class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        """Crée et sauvegarde un utilisateur avec l'email et le mot de passe donnés.

        Acceptons aussi le cas où le mot de passe est passé dans **extra_fields**
        sous la clé 'password' (certaines API internes le font)."""
        if not email:
            raise ValueError("L'adresse email doit être renseignée")
        # Récupérer password s'il a été fourni dans extra_fields (compatibilité)
        if password is None and 'password' in extra_fields:
            password = extra_fields.pop('password')

        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        # Définir le rôle par défaut pour le superuser afin que `createsuperuser`
        # ne demande pas le champ 'role'. On utilise self.model pour accéder
        # à la constante définie sur le modèle.
        extra_fields.setdefault('role', self.model.ADMIN_SCO)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Le superuser doit avoir is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Le superuser doit avoir is_superuser=True.')

        # Certaines commandes passent le mot de passe via la clé 'password'
        if password is None and 'password' in extra_fields:
            password = extra_fields.pop('password')

        return self.create_user(email, password, **extra_fields)


class CustomUser(AbstractBaseUser, PermissionsMixin):
    # Roles
    ETUDIANT = 'etudiant'
    PROFESSEUR = 'professeur'
    ADMIN_SCO = 'administration'

    ROLE_CHOICES = [
        (ETUDIANT, "etudiant"),
        (PROFESSEUR, "professeur"),
        (ADMIN_SCO, "administration scolaire"),
    ]

    # Genre
    HOMME = 'M'
    FEMME = 'F'
    AUTRE = 'A'
    GENRE_CHOICES = [
        (HOMME, 'Homme'),
        (FEMME, 'Femme'),
        (AUTRE, 'Autre'),
    ]

    # Champs de base
    email = models.EmailField('email', unique=True, max_length=255)
    nom = models.CharField('nom', max_length=150)
    prenom = models.CharField('prénom', max_length=150)
    contact = models.CharField('contact', max_length=50, blank=True, null=True)
    genre = models.CharField('genre', max_length=1, choices=GENRE_CHOICES, blank=True, null=True)

    role = models.CharField('rôle', max_length=20, choices=ROLE_CHOICES)

    matricule = models.CharField('matricule', max_length=100, blank=True, null=True)

    # Champs spécifiques Étudiant
    classe = models.CharField('classe', max_length=100, blank=True, null=True)
    filiere = models.CharField('filière', max_length=150, blank=True, null=True)

    # Champs spécifiques Professeur
    domaine_etude = models.CharField('domaine d\'étude', max_length=200, blank=True, null=True)
    experience = models.PositiveIntegerField('années d\'expérience', blank=True, null=True)
    diplomes = models.TextField('diplômes', blank=True, null=True)
    niveau_enseignement = models.CharField('niveau d\'enseignement', max_length=200, blank=True, null=True)

    # Champs spécifiques Administration
    poste = models.CharField('poste', max_length=150, blank=True, null=True)
    departement = models.CharField('département', max_length=150, blank=True, null=True)

    # Permissions / meta
    is_staff = models.BooleanField('staff', default=False,
                                   help_text="Accès admin site.")
    is_active = models.BooleanField('actif', default=True)
    date_joined = models.DateTimeField('date d\'inscription', default=timezone.now)

    objects = CustomUserManager()


    USERNAME_FIELD = 'email'
    # Ne pas demander 'role' lors de la création d'un superuser interactif.
    REQUIRED_FIELDS = ['nom', 'prenom']  # email et password sont requis par défaut

    class Meta:
        verbose_name = 'utilisateur'
        verbose_name_plural = 'utilisateurs'

    def __str__(self):
        return f"{self.prenom} {self.nom} <{self.email}>"

    # méthodes utilitaires facultatives
    def get_full_name(self):
        return f"{self.prenom} {self.nom}"

    def get_short_name(self):
        return self.prenom
