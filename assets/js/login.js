// Contenu du script de login.html
document.getElementById('loginForm').addEventListener('submit', function(e) {
    e.preventDefault();
    // Simulation de connexion - redirection vers dashboard
    
    // N'UTILISEZ PAS "dashboard.html"
    // Utilisez la variable globale définie dans le template HTML
    window.location.href = LOGIN_SUCCESS_URL;
});