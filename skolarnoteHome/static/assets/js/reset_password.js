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

        function checkPasswordStrength(password) {
            let strength = 0;
            const requirements = {
                length: password.length >= 8,
                uppercase: /[A-Z]/.test(password),
                lowercase: /[a-z]/.test(password),
                number: /[0-9]/.test(password)
            };

            // Update requirements checklist
            document.getElementById('req-length').classList.toggle('valid', requirements.length);
            document.getElementById('req-uppercase').classList.toggle('valid', requirements.uppercase);
            document.getElementById('req-lowercase').classList.toggle('valid', requirements.lowercase);
            document.getElementById('req-number').classList.toggle('valid', requirements.number);

            // Calculate strength
            Object.values(requirements).forEach(req => {
                if (req) strength++;
            });

            const strengthBar = document.getElementById('strengthBar');
            strengthBar.className = 'password-strength-bar';

            if (strength <= 2) {
                strengthBar.classList.add('weak');
            } else if (strength === 3) {
                strengthBar.classList.add('medium');
            } else if (strength === 4) {
                strengthBar.classList.add('strong');
            }

            return Object.values(requirements).every(req => req);
        }

        document.getElementById('newPassword').addEventListener('input', function(e) {
            checkPasswordStrength(e.target.value);
        });

        document.getElementById('resetPasswordForm').addEventListener('submit', function(e) {
            e.preventDefault();

            const newPassword = document.getElementById('newPassword').value;
            const confirmPassword = document.getElementById('confirmPassword').value;
            const errorMessage = document.getElementById('errorMessage');

            // Vérifier la force du mot de passe
            if (!checkPasswordStrength(newPassword)) {
                errorMessage.textContent = 'Le mot de passe ne respecte pas tous les critères requis.';
                errorMessage.classList.add('show');
                return;
            }

            // Vérifier la correspondance des mots de passe
            if (newPassword !== confirmPassword) {
                errorMessage.textContent = 'Les mots de passe ne correspondent pas.';
                errorMessage.classList.add('show');
                return;
            }

            // Logique de réinitialisation du mot de passe à implémenter ici
            console.log('Nouveau mot de passe:', newPassword);

            // Désactiver le bouton
            const submitBtn = this.querySelector('button');
            submitBtn.disabled = true;
            submitBtn.textContent = 'Réinitialisation en cours...';

            // Simuler le processus et rediriger
            setTimeout(() => {
                alert('Mot de passe réinitialisé avec succès !');
                window.location.href = 'login.html';
            }, 1500);
        });

        // Cacher le message d'erreur lors de la frappe
        document.querySelectorAll('input').forEach(input => {
            input.addEventListener('input', () => {
                document.getElementById('errorMessage').classList.remove('show');
            });
        });
        