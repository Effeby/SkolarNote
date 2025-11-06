// Contenu du script de emploi-temps.html
document.getElementById('pdfUpload').addEventListener('change', function(e) {
    const file = e.target.files[0];
    if (file && file.type === 'application/pdf') {
        const viewer = document.getElementById('pdfViewer');
        viewer.innerHTML = `
            <embed src="${URL.createObjectURL(file)}" 
                   type="application/pdf" 
                   width="100%" 
                   height="100%" 
                   style="border-radius: 10px;">
        `;
    }
});