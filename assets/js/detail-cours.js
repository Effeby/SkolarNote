// Contenu du script de detail-cours.html
let courseFinished = false;

function switchTab(index) {
    const tabs = document.querySelectorAll('.tab');
    const contents = document.querySelectorAll('.tab-content');
    
    tabs.forEach(t => t.classList.remove('active'));
    contents.forEach(c => c.classList.remove('active'));
    
    tabs[index].classList.add('active');
    contents[index].classList.add('active');
}

function handleCheckbox(chapterId) {
    const checkbox = document.getElementById(`check${chapterId}`);
    const dateSpan = document.getElementById(`date${chapterId}`);
    
    if (checkbox.checked) {
        const today = new Date().toLocaleDateString('fr-FR');
        dateSpan.textContent = `Terminé le ${today}`;
    } else {
        dateSpan.textContent = '';
    }
}

function markPresent(studentId, isPresent) {
    if (courseFinished) return;
    
    const row = document.querySelector(`tr[data-student="${studentId}"]`);
    const buttons = row.querySelectorAll('.btn-present, .btn-absent');
    const editIcon = document.getElementById(`edit${studentId}`);
    
    buttons.forEach(btn => btn.classList.remove('active'));
    
    if (isPresent) {
        row.querySelector('.btn-present').classList.add('active');
    } else {
        row.querySelector('.btn-absent').classList.add('active');
    }
    
    editIcon.classList.add('visible');
}

function finishCourse() {
    if (confirm('Voulez-vous vraiment terminer ce cours ? Les présences/absences seront enregistrées.')) {
        courseFinished = true;
        
        const buttons = document.querySelectorAll('.btn-present, .btn-absent');
        buttons.forEach(btn => {
            btn.disabled = true;
            btn.style.opacity = '0.6';
            btn.style.cursor = 'not-allowed';
        });
        
        const finishBtn = document.getElementById('finishBtn');
        finishBtn.disabled = true;
        finishBtn.textContent = 'Cours terminé ✓';
        
        alert('Les présences et absences ont été enregistrées avec succès !');
    }
}