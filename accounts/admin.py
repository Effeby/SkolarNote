from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django import forms
from django.utils.translation import gettext_lazy as _
from .models import CustomUser

from django.contrib.auth.forms import ReadOnlyPasswordHashField


class CustomUserCreationForm(forms.ModelForm):
    """
    Formulaire utilisé dans l'admin pour créer un utilisateur.
    """
    mot_passe1 = forms.CharField(label='Mot de passe', widget=forms.PasswordInput)
    mot_passe2 = forms.CharField(label='Confirmer le mot de passe', widget=forms.PasswordInput)

    class Meta:
        model = CustomUser
        fields = ('email', 'nom', 'prenom', 'role',)

    def clean_mot_passe2(self):
        p1 = self.cleaned_data.get("mot_passe1")
        p2 = self.cleaned_data.get("mot_passe2")
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError("Les mots de passe ne correspondent pas")
        return p2

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["mot_passe1"])
        if commit:
            user.save()
        return user


class CustomUserChangeForm(forms.ModelForm):
    """
    Formulaire utilisé dans l'admin pour modifier un utilisateur.
    """
    # Le champ lié au modèle s'appelle 'password' (hérité d'AbstractBaseUser).
    password = ReadOnlyPasswordHashField(label=_("Mot de passe"),
        help_text=_("Les mots de passe ne sont pas stockés en clair, "
                    "vous pouvez changer le mot de passe en utilisant "
                    "le lien 'changer le mot de passe'."))

    class Meta:
        model = CustomUser
        fields = '__all__'


class CustomUserAdmin(BaseUserAdmin):
    form = CustomUserChangeForm
    add_form = CustomUserCreationForm

    list_display = ('email', 'nom', 'prenom', 'role', 'is_staff', 'is_active')
    list_filter = ('role', 'is_staff', 'is_active')

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Informations personnelles', {
            'fields': (
                'nom', 'prenom', 'contact', 'genre', 'role', 'matricule',
                'classe', 'filiere',
                'domaine_etude', 'experience', 'diplomes', 'niveau_enseignement',
                'poste', 'departement'
            )
        }),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Dates', {'fields': ('date_joined',)}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'nom', 'prenom', 'role', 'mot_passe1', 'mot_passe2', 'is_staff', 'is_active')}
        ),
    )

    search_fields = ('email', 'nom', 'prenom', 'matricule')
    ordering = ('email',)
    filter_horizontal = ('groups', 'user_permissions',)


admin.site.register(CustomUser, CustomUserAdmin)
