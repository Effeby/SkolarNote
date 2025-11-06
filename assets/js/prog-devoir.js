// Contenu du script de programmer-devoir.html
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

document.getElementById('devoirForm').addEventListener('submit', function(e) {
    e.preventDefault();

    const devoirName = document.getElementById('devoirName').value;
    const courseConcerne = document.getElementById('courseConcerne');
    const courseName = courseConcerne.options[courseConcerne.selectedIndex].text;
    const typeDevoir = document.querySelector('input[name="typeDevoir"]:checked').value;
    const detailsDevoir = document.getElementById('detailsDevoir').value;

    let dateInfo = '';
    if (typeDevoir === 'aRendre') {
        const echeanceDate = document.getElementById('echeanceDate').value;
        const date = new Date(echeanceDate);
        dateInfo = `Date d'échéance: ${date.toLocaleDateString('fr-FR')} à ${date.toLocaleTimeString('fr-FR', {hour: '2-digit', minute: '2-digit'})}`;
    } else {
        const compoDate = document.getElementById('compoDate').value;
        const date = new Date(compoDate);
        dateInfo = `Date de composition: ${date.toLocaleDateString('fr-FR')} à ${date.toLocaleTimeString('fr-FR', {hour: '2-digit', minute: '2-digit'})}`;
    }

    const emailPreview = `
═══════════════════════════════════════
📧 APERÇU DE L'EMAIL À ENVOYER
═══════════════════════════════════════

Objet: ${courseName} - ${devoirName}

Corps du message:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📚 Cours: ${courseName}

📝 Titre du devoir: ${devoirName}

📅 ${dateInfo}

📋 Détails / Consignes:
${detailsDevoir}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Ce message sera envoyé à tous les étudiants
inscrits au cours de ${courseName}.

═══════════════════════════════════════
    `;

    console.log(emailPreview);
    alert('Devoir programmé avec succès !\n\n' + emailPreview + '\n\nLes emails ont été envoyés aux étudiants.');
    
    this.reset();
    toggleDateFields();
});

toggleDateFields();