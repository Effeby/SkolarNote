from django.shortcuts import render, redirect
from django.contrib import messages, auth
from django.contrib.auth import authenticate, login
from django.utils.html import strip_tags
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordResetForm
from django.contrib import messages
from django.template.loader import render_to_string
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.conf import settings
from django.utils.http import urlsafe_base64_decode
from django.contrib.auth.tokens import default_token_generator
from django.contrib import messages
from django.shortcuts import render, redirect
from django.contrib.auth import get_user_model


# Create your views here.
def login_view(request):
    """Authentifie un utilisateur par email + mot de passe et ouvre une session.

    Formulaire attendu (POST): fields 'email' et 'password'.
    """
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = authenticate(request, username=email, password=password)
        if user is not None:
            if user.is_active:
                login(request, user)
                return redirect('dashboard')
            messages.error(request, "Compte inactif. Contactez l'administrateur.")
        else:
            messages.error(request, "Email ou mot de passe incorrect.")

    return render(request, 'login.html')


def register_view(request):
    """Gère l'inscription des utilisateurs.
    
    Valide les données, crée l'utilisateur et redirige vers login.
    """
    if request.method == 'POST':
        # Récupérer les données de base
        from .models import CustomUser
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        role = request.POST.get('role')
        email = request.POST.get('email')
        
        # Vérifier si les mots de passe correspondent
        if password != confirm_password:
            messages.error(request, 'Les mots de passe ne correspondent pas.')
            return render(request, 'inscription.html')
        
        # Vérifier si l'email existe déjà
        from .models import CustomUser
        if CustomUser.objects.filter(email=email).exists():
            messages.error(request, 'Cet email est déjà utilisé.')
            return render(request, 'inscription.html')
            
        try:
            # Préparer les champs supplémentaires selon le rôle
            extra_fields = {
                'nom': request.POST.get('nom'),
                'prenom': request.POST.get('prenom'),
                'genre': request.POST.get('genre'),
                'contact': request.POST.get('contact'),
                'role': role,
                'matricule': request.POST.get('matricule'),
            }

            if role == 'professeur':
                extra_fields.update({
                    'domaine_etude': request.POST.get('domaine_etude'),
                    'niveau_enseignement': request.POST.get('niveau_enseignement'),
                    'diplomes': request.POST.get('diplomes'),
                    'experience': request.POST.get('experience'),
                })
            elif role == 'etudiant':
                # Passer `classe` et `filiere` dès la création pour que le
                # signal `post_save` ait accès à ces valeurs.
                extra_fields.update({
                    'classe': request.POST.get('classe'),
                    'filiere': request.POST.get('filiere'),
                })
            elif role == 'administration':
                extra_fields.update({
                    'poste': request.POST.get('poste'),
                    'departement': request.POST.get('departement'),
                })

            # Créer l'utilisateur avec les champs de base + spécifiques
            user = CustomUser.objects.create_user(
                email=email,
                password=password,
                **extra_fields
            )

            messages.success(request, 'Votre compte a été créé avec succès. Vous pouvez vous connecter.')
            return redirect('login')

        except Exception as e:
            messages.error(request, f"Erreur lors de la création du compte : {e}")

    # GET -> afficher le formulaire d'inscription
    return render(request, 'inscription.html')




def logout_view(request):
    """Déconnecte l'utilisateur et redirige vers la page de login."""
    auth.logout(request)
    return redirect('login')


def settings_view(request):
    """Affiche et gère la page des paramètres utilisateur."""
    if not request.user.is_authenticated:
        return redirect('login')

    if request.method == 'POST':
        user = request.user
        # déterminer quel formulaire a été soumis via 'form_type'
        form_type = request.POST.get('form_type', 'info')

        if form_type == 'info':
            # Récupérer les données du formulaire d'informations
            user.nom = request.POST.get('nom')
            user.prenom = request.POST.get('prenom')
            # Ne pas autoriser la modification de l'email si vous préférez, ici on l'autorise
            new_email = request.POST.get('email')
            if new_email and new_email != user.email:
                # vérifier unicité
                from .models import CustomUser
                if CustomUser.objects.filter(email=new_email).exclude(pk=user.pk).exists():
                    messages.error(request, 'Cet email est déjà utilisé par un autre compte.')
                    return render(request, 'settings.html')
                user.email = new_email

            user.genre = request.POST.get('genre')
            user.contact = request.POST.get('contact')

            # Mettre à jour les champs spécifiques au rôle professeur
            if getattr(user, 'role', '') == 'professeur':
                user.domaine_etude = request.POST.get('domaine_etude')
                user.experience = request.POST.get('experience') or None
                user.niveau_enseignement = request.POST.get('niveau_enseignement')
                user.diplomes = request.POST.get('diplomes')

            try:
                user.save()
                messages.success(request, "Vos informations ont été mises à jour avec succès.")
            except Exception as e:
                messages.error(request, f"Une erreur est survenue : {str(e)}")

        elif form_type == 'password':
            # Changement de mot de passe
            new_password = request.POST.get('new_password')
            confirm_password = request.POST.get('confirm_password')
            if not new_password or not confirm_password:
                messages.error(request, 'Veuillez renseigner les deux champs de mot de passe.')
                return render(request, 'settings.html')
            if new_password != confirm_password:
                messages.error(request, 'Les mots de passe ne correspondent pas.')
                return render(request, 'settings.html')
            try:
                user.set_password(new_password)
                user.save()
                # Mettre à jour la session pour éviter la déconnexion
                update_session_auth_hash(request, user)
                messages.success(request, 'Votre mot de passe a été modifié avec succès.')
            except Exception as e:
                messages.error(request, f"Impossible de changer le mot de passe : {e}")

    return render(request, 'settings.html')




def forget_password_view(request):
    if request.method == "POST":
        email = request.POST.get('email')
        form = PasswordResetForm(data={'email': email})

        if form.is_valid():
            # Vérifie si l'email existe
            for user in form.get_users(email):
                # Génération du token + uid
                uid = urlsafe_base64_encode(force_bytes(user.pk))
                token = default_token_generator.make_token(user)

                # Construction du lien de réinitialisation
                reset_url = request.build_absolute_uri(
                    f"/reset/{uid}/{token}/"
                )

                # Préparer le mail
                subject = "Réinitialisation de votre mot de passe SkolarNote"
                message = render_to_string(
                    "reset_password_email.html",
                    {
                        'user': user,
                        'reset_url': reset_url
                    }
                )
                send_mail(
                    subject,
                    '',  # texte brut vide ou texte alternatif
                    settings.DEFAULT_FROM_EMAIL,
                    [user.email],
                    fail_silently=False,
                    html_message=message  # ton HTML
                )


            messages.success(request, f"Un email de réinitialisation a été envoyé à {email}.")
            return render(request, 'confirm_send_email.html', {'email': email})

        else:
            messages.error(request, "Email invalide ou inconnu.")
    return render(request, 'forget_password.html')



CustomUser = get_user_model()

def custom_reset_password_view(request, uidb64, token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = CustomUser.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, CustomUser.DoesNotExist):
        user = None

    if user is None or not default_token_generator.check_token(user, token):
        messages.error(request, "Lien invalide ou expiré.")
        return redirect('forget_password')

    if request.method == 'POST':
        new_password = request.POST.get('newPassword')
        confirm_password = request.POST.get('confirmPassword')

        # Vérifier correspondance des mots de passe
        if new_password != confirm_password:
            messages.error(request, "Les mots de passe ne correspondent pas.")
            return render(request, 'reset_password.html', {'uidb64': uidb64, 'token': token})

        # Vérifier la force du mot de passe côté serveur
        if len(new_password) < 8 or not any(c.isupper() for c in new_password) \
           or not any(c.islower() for c in new_password) or not any(c.isdigit() for c in new_password):
            messages.error(request, "Le mot de passe ne respecte pas les critères de sécurité.")
            return render(request, 'reset_password.html', {'uidb64': uidb64, 'token': token})

        # Tout est OK → changer le mot de passe
        user.set_password(new_password)
        user.save()
        update_session_auth_hash(request, user)  # pour garder l’utilisateur connecté si nécessaire

        messages.success(request, "Mot de passe réinitialisé avec succès !")
        return redirect('login')

    # GET → afficher le formulaire
    return render(request, 'reset_password.html', {'uidb64': uidb64, 'token': token})