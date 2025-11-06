document.getElementById('resetForm').addEventListener('submit', function(e) {
            e.preventDefault();
            
            const email = document.getElementById('email').value;
            
            // Logique d'envoi d'email à implémenter ici
            console.log('Email de réinitialisation envoyé à:', email);
            
            // Afficher le message de succès
            document.getElementById('successMessage').classList.add('show');
            
            // Désactiver le formulaire temporairement
            this.querySelector('button').disabled = true;
            this.querySelector('button').textContent = 'Email envoyé ✓';
            
            // Réactiver après 3 secondes
            setTimeout(() => {
                this.querySelector('button').disabled = false;
                this.querySelector('button').textContent = 'Envoyer le lien de réinitialisation';
            }, 3000);
        });