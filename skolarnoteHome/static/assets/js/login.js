// Comportement progressif pour le formulaire de connexion (version dupliquée)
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