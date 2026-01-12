// Comportement progressif pour le formulaire de connexion.
// Si la variable globale `LOGIN_SUCCESS_URL` est définie dans le template,
// on effectue une redirection front-end (utile en mode mock). Sinon on
// laisse le formulaire se soumettre normalement vers la vue serveur.
const loginForm = document.getElementById('loginForm');
if (loginForm) {
    loginForm.addEventListener('submit', function(e) {
        if (typeof window.LOGIN_SUCCESS_URL !== 'undefined' && window.LOGIN_SUCCESS_URL && window.LOGIN_SUCCESS_URL !== 'undefined' && window.LOGIN_SUCCESS_URL !== 'null') {
            e.preventDefault();
            window.location.href = window.LOGIN_SUCCESS_URL;
        }
        // sinon: laisser la soumission POST normale
    });
}