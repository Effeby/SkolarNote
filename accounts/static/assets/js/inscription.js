let selectedProfile = null;

function selectProfile(profileType) {
    // Retirer la sélection précédente
    document.querySelectorAll('.profile-card').forEach(card => {
        card.classList.remove('selected');
    });

    // Ajouter la sélection
    event.currentTarget.classList.add('selected');
    selectedProfile = profileType;

    // Mettre à jour le champ caché
    document.getElementById('profileType').value = profileType;

    // Afficher l'info du profil
    const profileInfo = document.getElementById('profileInfo');
    const profileText = document.getElementById('selectedProfileText');
    
    const profileNames = {
        'professeur': 'Professeur 👨‍🏫',
        'etudiant': 'Étudiant 🎓',
        'administration': 'Administration 💼'
    };

    profileText.textContent = profileNames[profileType];
    profileInfo.style.display = 'block';

    // Masquer tous les champs conditionnels
    document.querySelectorAll('.conditional-field').forEach(field => {
        field.classList.remove('show');
        // Désactiver les champs requis
        field.querySelectorAll('[required]').forEach(input => {
            input.removeAttribute('required');
        });
    });

    // Afficher les champs correspondants
    const fieldsToShow = document.getElementById(profileType + 'Fields');
    if (fieldsToShow) {
        fieldsToShow.classList.add('show');
        // Activer les champs requis
        fieldsToShow.querySelectorAll('select, input[type="text"], input[type="tel"]').forEach(input => {
            if (input.closest('.form-group').querySelector('.required')) {
                input.setAttribute('required', 'required');
            }
        });
    }
}

function togglePassword(inputId, icon) {
    const input = document.getElementById(inputId);
    if (input.type === 'password') {
        input.type = 'text';
        icon.textContent = '🙈';
    } else {
        input.type = 'password';
        icon.textContent = '👁️';
    }
}

document.addEventListener('DOMContentLoaded', function() {
    document.getElementById('registerForm').addEventListener('submit', function(e) {
        e.preventDefault();

        // Vérifier qu'un profil est sélectionné
        if (!selectedProfile) {
            alert('Veuillez sélectionner un profil avant de continuer.');
            return;
        }

        // Vérifier la correspondance des mots de passe
        const password = document.getElementById('password').value;
        const confirmPassword = document.getElementById('confirmPassword').value;

        if (password !== confirmPassword) {
            alert('Les mots de passe ne correspondent pas.');
            return;
        }

        // Collecter toutes les données du formulaire
        const formData = new FormData(this);
        const data = Object.fromEntries(formData.entries());

        console.log('Données d\'inscription:', data);

        // Logique d'inscription à implémenter ici
        alert(`Compte ${selectedProfile} créé avec succès !\nEmail: ${data.email}`);
        
        // Rediriger vers la page de login
        setTimeout(() => {
            window.location.href = 'login.html';
        }, 1500);
    });
});