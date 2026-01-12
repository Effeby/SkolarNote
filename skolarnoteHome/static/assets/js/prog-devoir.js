// Fonction pour basculer entre les champs de date selon le type de devoir
function toggleDateFields() {
    const aRendre = document.getElementById('aRendre').checked;
    const dateEcheance = document.getElementById('dateEcheance');
    const dateCompo = document.getElementById('dateCompo');
    const echeanceInput = document.getElementById('echeanceDate');
    const compoInput = document.getElementById('compoDate');
    
    if (aRendre) {
        dateEcheance.classList.add('active');
        dateCompo.classList.remove('active');
        echeanceInput.required = true;
        compoInput.required = false;
        compoInput.value = '';
    } else {
        dateEcheance.classList.remove('active');
        dateCompo.classList.add('active');
        echeanceInput.required = false;
        compoInput.required = true;
        echeanceInput.value = '';
    }
}

// Validation et soumission du formulaire
document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('devoirForm');
    
    if (form) {
        form.addEventListener('submit', function(e) {
            const devoirName = document.getElementById('devoirName').value.trim();
            const courseConcerne = document.getElementById('courseConcerne');
            const detailsDevoir = document.getElementById('detailsDevoir').value.trim();
            const typeDevoir = document.querySelector('input[name="typeDevoir"]:checked').value;
            
            // Validation des champs obligatoires
            if (!devoirName) {
                e.preventDefault();
                alert('⚠️ Veuillez saisir le nom du devoir');
                document.getElementById('devoirName').focus();
                return false;
            }
            
            if (!courseConcerne.value) {
                e.preventDefault();
                alert('⚠️ Veuillez sélectionner un cours');
                courseConcerne.focus();
                return false;
            }
            
            if (!detailsDevoir) {
                e.preventDefault();
                alert('⚠️ Veuillez saisir les détails du devoir');
                document.getElementById('detailsDevoir').focus();
                return false;
            }
            
            // Validation de la date selon le type
            let dateValue, dateLabel;
            if (typeDevoir === 'aRendre') {
                dateValue = document.getElementById('echeanceDate').value;
                dateLabel = "date d'échéance";
            } else {
                dateValue = document.getElementById('compoDate').value;
                dateLabel = "date de composition";
            }
            
            if (!dateValue) {
                e.preventDefault();
                alert(`⚠️ Veuillez saisir la ${dateLabel}`);
                if (typeDevoir === 'aRendre') {
                    document.getElementById('echeanceDate').focus();
                } else {
                    document.getElementById('compoDate').focus();
                }
                return false;
            }
            
            // Vérifier que la date n'est pas dans le passé
            const selectedDate = new Date(dateValue);
            const now = new Date();
            if (selectedDate < now) {
                const confirmer = confirm(`⚠️ La ${dateLabel} est dans le passé. Voulez-vous continuer quand même ?`);
                if (!confirmer) {
                    e.preventDefault();
                    return false;
                }
            }
            
            // Créer un aperçu de l'email pour confirmation
            const courseName = courseConcerne.options[courseConcerne.selectedIndex].text;
            const date = new Date(dateValue);
            const dateFormatted = date.toLocaleDateString('fr-FR') + ' à ' + 
                                date.toLocaleTimeString('fr-FR', {hour: '2-digit', minute: '2-digit'});
            
            const emailPreview = `
📧 APERÇU DE L'EMAIL
═══════════════════════════════════════
Cours: ${courseName}
Devoir: ${devoirName}
Type: ${typeDevoir === 'aRendre' ? 'À rendre' : 'Composition en classe'}
Date: ${dateFormatted}

Détails:
${detailsDevoir.substring(0, 100)}${detailsDevoir.length > 100 ? '...' : ''}
═══════════════════════════════════════

Un email sera envoyé à tous les étudiants inscrits.
Voulez-vous continuer ?`;
            
            // Confirmation finale
            const confirmer = confirm(emailPreview);
            if (!confirmer) {
                e.preventDefault();
                return false;
            }
            
            // Désactiver le bouton pour éviter les doubles soumissions
            const submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn) {
                submitBtn.disabled = true;
                submitBtn.textContent = '⏳ Envoi en cours...';
            }
            
            // Laisser le formulaire se soumettre normalement
            // Ne pas faire e.preventDefault() ici !
            return true;
        });
    }
    
    // Initialiser l'affichage correct au chargement
    toggleDateFields();
});