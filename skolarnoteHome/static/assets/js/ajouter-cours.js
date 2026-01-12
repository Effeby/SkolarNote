// Contenu du script de ajouter-cours.html
let chapterCount = 1;
const subtitleCounts = {1: 1};

function addChapter() {
    chapterCount++;
    subtitleCounts[chapterCount] = 1;
    
    const container = document.getElementById('chaptersContainer');
    const newChapter = document.createElement('div');
    newChapter.className = 'chapter-block';
    newChapter.setAttribute('data-chapter', chapterCount);
    newChapter.innerHTML = `
        <div class="chapter-header">
            <input type="text" class="chapter-title-input" placeholder="Titre du chapitre" required>
            <button type="button" class="btn-remove" onclick="removeChapter(${chapterCount})">🗑️ Supprimer</button>
        </div>
        <div class="subtitles-container">
            <div class="subtitle-item">
                <span>${chapterCount}.1</span>
                <input type="text" placeholder="Sous-titre" required>
                <button type="button" class="btn-remove" onclick="removeSubtitle(this)">🗑️</button>
            </div>
        </div>
        <button type="button" class="btn-add" onclick="addSubtitle(${chapterCount})">
            ➕ Ajouter un sous-titre
        </button>
    `;
    
    container.appendChild(newChapter);
}

function removeChapter(chapterId) {
    const chapter = document.querySelector(`[data-chapter="${chapterId}"]`);
    if (document.querySelectorAll('.chapter-block').length > 1) {
        chapter.remove();
    } else {
        alert('Vous devez avoir au moins un chapitre.');
    }
}

function addSubtitle(chapterId) {
    subtitleCounts[chapterId]++;
    const chapter = document.querySelector(`[data-chapter="${chapterId}"]`);
    const container = chapter.querySelector('.subtitles-container');
    
    const newSubtitle = document.createElement('div');
    newSubtitle.className = 'subtitle-item';
    newSubtitle.innerHTML = `
        <span>${chapterId}.${subtitleCounts[chapterId]}</span>
        <input type="text" placeholder="Sous-titre" required>
        <button type="button" class="btn-remove" onclick="removeSubtitle(this)">🗑️</button>
    `;
    
    container.appendChild(newSubtitle);
}

function removeSubtitle(button) {
    const subtitleItem = button.parentElement;
    const container = subtitleItem.parentElement;
    
    if (container.children.length > 1) {
        subtitleItem.remove();
        
        Array.from(container.children).forEach((item, index) => {
            const span = item.querySelector('span');
            const chapterId = span.textContent.split('.')[0];
            span.textContent = `${chapterId}.${index + 1}`;
        });
    } else {
        alert('Vous devez avoir au moins un sous-titre par chapitre.');
    }
}

document.getElementById('courseForm').addEventListener('submit', function(e) {
    e.preventDefault();

    const courseName = document.getElementById('courseName').value;
    const courseHours = document.getElementById('courseHours').value;
    const courseSessions = document.getElementById('courseSessions').value;

    const chapters = [];
    document.querySelectorAll('.chapter-block').forEach(block => {
        const title = block.querySelector('.chapter-title-input').value;
        const subtitles = [];

        block.querySelectorAll('.subtitle-item input').forEach(input => {
            subtitles.push(input.value);
        });

        chapters.push({title, subtitles});
    });

    const payload = {
        name: courseName,
        hours: courseHours,
        sessions: courseSessions,
        chapters: chapters
    };

    // Récupérer le token CSRF depuis le cookie
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }

    const csrftoken = getCookie('csrftoken');

    fetch(ADD_COURSE_URL, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrftoken
        },
        body: JSON.stringify(payload)
    })
    .then(resp => {
        if (!resp.ok) throw resp;
        return resp.json();
    })
    .then(data => {
        alert('Cours ajouté avec succès !');
        window.location.href = ADD_COURSE_SUCCESS_URL;
    })
    .catch(async err => {
        let msg = 'Erreur lors de l\'enregistrement.';
        try {
            const text = await err.text();
            msg += '\n' + text;
        } catch (e) {}
        alert(msg);
    });
});