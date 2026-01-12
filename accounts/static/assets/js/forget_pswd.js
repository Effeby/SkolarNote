document.getElementById('resetForm').addEventListener('submit', function(e) {
    // Validation client minimale; laisser la soumission réelle atteindre le serveur
    const email = document.getElementById('email').value;
    if (!email || !email.includes('@')) {
        e.preventDefault();
        alert('Veuillez renseigner une adresse email valide.');
        return;
    }
    // Laisser le navigateur soumettre le formulaire normalement -> backend enverra l'email
});