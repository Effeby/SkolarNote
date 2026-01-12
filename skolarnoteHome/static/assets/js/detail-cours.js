// Contenu du script de detail-cours.html
let courseFinished = false;
const COURSE_ID = (function(){
    // try to parse course id from URL (/cours/<id>/)
    const m = window.location.pathname.match(/cours\/(\d+)\//);
    return m ? parseInt(m[1],10) : null;
})();

function csrftoken(){
    const name = 'csrftoken=';
    const c = document.cookie.split(';').map(x=>x.trim()).find(x=>x.startsWith(name));
    return c ? decodeURIComponent(c.substring(name.length)) : '';
}

function switchTab(index) {
    const tabs = document.querySelectorAll('.tab');
    const contents = document.querySelectorAll('.tab-content');
    
    tabs.forEach(t => t.classList.remove('active'));
    contents.forEach(c => c.classList.remove('active'));
    
    tabs[index].classList.add('active');
    contents[index].classList.add('active');
}

function handleCheckbox(chapterId) {
    const checkbox = document.getElementById(`check-${chapterId}`);
    const dateSpan = document.getElementById(`date-${chapterId}`);
    
    if (checkbox.checked) {
        const today = new Date().toLocaleDateString('fr-FR');
        dateSpan.textContent = `Terminé le ${today}`;
        // send to server
        fetch(`/cours/${COURSE_ID}/chapter/${chapterId}/toggle/`, {
            method: 'POST',
            headers: {'Content-Type':'application/json', 'X-CSRFToken': csrftoken()},
            body: JSON.stringify({completed: true})
        }).catch(()=>{});
    } else {
        dateSpan.textContent = '';
        fetch(`/cours/${COURSE_ID}/chapter/${chapterId}/toggle/`, {
            method: 'POST',
            headers: {'Content-Type':'application/json', 'X-CSRFToken': csrftoken()},
            body: JSON.stringify({completed: false})
        }).catch(()=>{});
    }

    // Update finish course button: enable if at least one chapter checked
    try {
        const finishBtn = document.getElementById('finishBtn');
        if (finishBtn) {
            const anyChecked = !!document.querySelector('input[id^="check-"]:checked');
            finishBtn.disabled = !anyChecked;
        }
    } catch (e) {
        // ignore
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
    
    // show edit icon removed — only visual change until validation
    // mark row as edited (optional visual cue)
    editIcon && editIcon.classList.add('visible');
}


// validateAttendance removed: finishing the session now saves presences.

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
        // send finish request to server (server will persist missing attendances as absent)
        // collect attendances from table
        const rows = document.querySelectorAll('#studentsTable tr[data-student]');
        const attendances = [];
        rows.forEach(r => {
            const sid = parseInt(r.getAttribute('data-student'));
            const isPres = r.querySelector('.btn-present')?.classList.contains('active');
            attendances.push({student_id: sid, present: !!isPres});
        });

        fetch(`/cours/${COURSE_ID}/finish/`, {
            method: 'POST',
            headers: {'Content-Type':'application/json', 'X-CSRFToken': csrftoken()},
            body: JSON.stringify({attendances})
        }).then(resp=>{
            if (!resp.ok) throw resp;
            return resp.json();
        }).then(()=>{
            // disable chapter checkboxes as course is finished
            document.querySelectorAll('input[type=checkbox][id^="check-"]').forEach(cb=>{cb.disabled=true});
            alert('Les présences et absences ont été enregistrées avec succès ! Le cours est terminé.');
        }).catch(()=>{
            alert('Erreur lors de la finalisation du cours.');
        });
    }
}


function finishSession() {
    if (!confirm('Terminer cette séance ? Les présences seront enregistrées et verrouillées pour cette séance.')) return;

    const rows = document.querySelectorAll('#studentsTable tr[data-student]');
    const attendances = [];
    rows.forEach(r => {
        const sid = parseInt(r.getAttribute('data-student'));
        const isPres = r.querySelector('.btn-present')?.classList.contains('active');
        attendances.push({student_id: sid, present: !!isPres});
    });

    fetch(`/cours/${COURSE_ID}/session/finish/`, {
        method: 'POST',
        headers: {'Content-Type':'application/json', 'X-CSRFToken': csrftoken()},
        body: JSON.stringify({attendances})
    }).then(resp => {
        if (!resp.ok) throw resp;
        return resp.json();
    }).then(data => {
        // disable attendance controls for this séance
        document.querySelectorAll('.btn-present, .btn-absent').forEach(b=>{b.disabled=true; b.style.opacity='0.6'; b.style.cursor='not-allowed'});
        const btn = document.getElementById('finishSessionBtn');
        btn.textContent = 'Séance terminée ✓';
        btn.disabled = true;
        alert('Séance terminée et présences enregistrées.');
    }).catch(()=>{
        alert('Erreur lors de la clôture de la séance.');
    });
}