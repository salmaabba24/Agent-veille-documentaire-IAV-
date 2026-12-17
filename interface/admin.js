// -*- coding: utf-8 -*-

const API_URL = 'http://localhost:5000';
const ADMIN_PASSWORD = 'admin123';  // MOT DE PASSE ADMIN

// ============================================================
// 0. AUTHENTIFICATION
// ============================================================

let estAuthentifie = false;

function authentifier(event) {
    event.preventDefault();
    const password = document.getElementById('passwordInput').value;
    const errorDiv = document.getElementById('loginError');
    
    if (password === ADMIN_PASSWORD) {
        estAuthentifie = true;
        document.getElementById('loginPage').style.display = 'none';
        document.getElementById('adminPage').style.display = 'block';
        errorDiv.style.display = 'none';
        initialiserAdmin();
    } else {
        errorDiv.style.display = 'block';
        document.getElementById('passwordInput').value = '';
        document.getElementById('passwordInput').focus();
    }
    return false;
}

function deconnecter() {
    estAuthentifie = false;
    document.getElementById('adminPage').style.display = 'none';
    document.getElementById('loginPage').style.display = 'flex';
    document.getElementById('passwordInput').value = '';
    document.getElementById('loginError').style.display = 'none';
}

function verifierAuthentification() {
    if (!estAuthentifie) {
        document.getElementById('loginPage').style.display = 'flex';
        document.getElementById('adminPage').style.display = 'none';
        return false;
    }
    return true;
}

// ============================================================
// B. MODALE D'INFORMATION ADMIN
// ============================================================

function fermerAdminInfoModal() {
    document.getElementById('adminInfoModal').classList.remove('active');
}

function afficherAdminInfoModal() {
    setTimeout(function() {
        document.getElementById('adminInfoModal').classList.add('active');
    }, 400);
}

// ============================================================
// 0C. MODALE DE CONFIRMATION
// ============================================================

let confirmCallback = null;

function afficherConfirm(message, onConfirm) {
    confirmCallback = onConfirm;
    document.getElementById('confirmMessage').textContent = message;
    document.getElementById('confirmModal').classList.add('active');
}

function confirmerAction() {
    document.getElementById('confirmModal').classList.remove('active');
    if (confirmCallback) {
        confirmCallback();
        confirmCallback = null;
    }
}

function annulerAction() {
    document.getElementById('confirmModal').classList.remove('active');
    confirmCallback = null;
}

// ============================================================
// 1. DASHBOARD
// ============================================================

function chargerStats() {
    fetch(API_URL + '/admin/stats')
        .then(response => response.json())
        .then(data => {
            document.getElementById('totalArticles').textContent = data.total || 0;
            document.getElementById('scrapingCount').textContent = data.par_methode?.scraping || 0;
            document.getElementById('apiCount').textContent = data.par_methode?.api || 0;
            document.getElementById('rssCount').textContent = data.par_methode?.rss || 0;
            document.getElementById('derniereCollecte').textContent = data.derniere_collecte || 'Aucune';
            
            let sources = '';
            for (const [nom, stats] of Object.entries(data.par_source || {})) {
                sources += `${nom} (${stats}), `;
            }
            document.getElementById('sourcesActives').textContent = sources.slice(0, -2) || 'Aucune';
            
            mettreAJourGraphique(data);
        })
        .catch(error => {
            console.error('Erreur stats:', error);
            document.getElementById('totalArticles').textContent = 'Erreur';
        });
}

function mettreAJourGraphique(data) {
    const ctx = document.getElementById('collecteChart');
    if (!ctx) return;
    
    const chartData = {
        labels: ['Web Scraping', 'API REST', 'Flux RSS'],
        datasets: [{
            label: 'Articles par methode',
            data: [
                data.par_methode?.scraping || 0,
                data.par_methode?.api || 0,
                data.par_methode?.rss || 0
            ],
            backgroundColor: [
                'rgba(5, 179, 141, 0.8)',
                'rgba(10, 203, 162, 0.8)',
                'rgba(13, 107, 84, 0.8)'
            ],
            borderColor: [
                'rgba(5, 179, 141, 1)',
                'rgba(10, 203, 162, 1)',
                'rgba(13, 107, 84, 1)'
            ],
            borderWidth: 2,
            borderRadius: 8
        }]
    };
    
    if (window.collecteChartInstance) {
        window.collecteChartInstance.data = chartData;
        window.collecteChartInstance.update();
    } else {
        window.collecteChartInstance = new Chart(ctx, {
            type: 'doughnut',
            data: chartData,
            options: {
                responsive: true,
                maintainAspectRatio: false,
                cutout: '60%',
                plugins: {
                    legend: {
                        display: true,
                        position: 'bottom',
                        labels: {
                            color: '#1a2a3a',
                            padding: 16,
                            font: { size: 13 }
                        }
                    },
                    title: {
                        display: true,
                        text: 'Repartition des articles par methode de collecte',
                        font: {
                            size: 16,
                            weight: 'bold'
                        },
                        color: '#0d6b54'
                    }
                }
            }
        });
    }
}

function afficherNotification(message) {
    const toast = document.getElementById('adminToast');
    toast.textContent = message;
    toast.classList.add('active');
    
    setTimeout(() => {
        toast.classList.remove('active');
    }, 10000);
}

// ============================================================
// 2. GESTION DES SOURCES
// ============================================================

function chargerSources() {
    fetch(API_URL + '/admin/sources')
        .then(response => response.json())
        .then(data => {
            const container = document.getElementById('sourcesList');
            
            if (Object.keys(data).length === 0) {
                container.innerHTML = '<p>Aucune source configuree.</p>';
                return;
            }
            
            let html = '<table><tr><th>Nom</th><th>URL</th><th>Methode</th><th>Statut</th><th>Actions</th></tr>';
            for (const [nom, details] of Object.entries(data)) {
                const statut = details.actif !== false ? 'Actif' : 'Inactif';
                html += `
                    <tr>
                        <td><strong>${nom}</strong></td>
                        <td>${details.url || '-'}</td>
                        <td>${details.methode || 'scraping'}</td>
                        <td>${statut}</td>
                        <td>
                            <button onclick="toggleSource('${nom}')" class="btn-editer">${details.actif !== false ? 'Desactiver' : 'Activer'}</button>
                            <button onclick="supprimerSource('${nom}')" class="btn-supprimer">Supprimer</button>
                        </td>
                    </tr>
                `;
            }
            html += '</table>';
            container.innerHTML = html;
        })
        .catch(error => {
            console.error('Erreur sources:', error);
            document.getElementById('sourcesList').innerHTML = '<p>Erreur de chargement</p>';
        });
}

function ajouterSource() {
    const nom = document.getElementById('sourceNom').value.trim();
    const url = document.getElementById('sourceUrl').value.trim();
    const methode = document.getElementById('sourceMethode').value;
    
    if (!nom || !url) {
        alert('Veuillez remplir tous les champs');
        return;
    }
    
    fetch(API_URL + '/admin/sources', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ nom, url, methode, actif: true })
    })
        .then(response => response.json())
        .then(() => {
            document.getElementById('sourceNom').value = '';
            document.getElementById('sourceUrl').value = '';
            chargerSources();
            chargerStats();
            afficherNotification('Source ajoutee avec succes');
        })
        .catch(error => alert('Erreur: ' + error));
}

function toggleSource(nom) {
    fetch(API_URL + '/admin/sources/' + nom + '/toggle', { method: 'POST' })
        .then(() => {
            chargerSources();
            chargerStats();
            afficherNotification('Source mise a jour');
        })
        .catch(error => alert('Erreur: ' + error));
}

function supprimerSource(nom) {
    afficherConfirm(`Supprimer la source "${nom}" ?`, function() {
        fetch(API_URL + '/admin/sources/' + nom, { method: 'DELETE' })
            .then(() => {
                chargerSources();
                chargerStats();
                afficherNotification('Source supprimee');
            })
            .catch(error => alert('Erreur: ' + error));
    });
}

// ============================================================
// 3. GESTION DES ARTICLES
// ============================================================

function chargerArticles() {
    const afficherCaches = document.getElementById('afficherCaches').checked;
    const container = document.getElementById('articlesList');
    container.innerHTML = '<p class="loading">Chargement...</p>';
    
    fetch(API_URL + '/admin/articles')
        .then(response => response.json())
        .then(data => {
            let articles = data;
            if (!afficherCaches) {
                articles = articles.filter(a => !a.cache);
            }
            
            if (articles.length === 0) {
                container.innerHTML = '<p>Aucun article trouve.</p>';
                return;
            }
            
            let html = `<table>
                <tr>
                    <th>Titre</th>
                    <th>Source</th>
                    <th>Score</th>
                    <th>Statut</th>
                    <th>Actions</th>
                </tr>`;
            
            articles.forEach(a => {
                const cache = a.cache ? 'Cache' : 'Visible';
                const id = a.id || a.titre;
                html += `
                    <tr>
                        <td>${a.titre || 'Sans titre'}</td>
                        <td>${a.source || 'Inconnue'}</td>
                        <td>${a.score || 0}</td>
                        <td>${cache}</td>
                        <td>
                            ${a.cache ? 
                                `<button onclick="restaurerArticle('${id}')" class="btn-restaurer">Restaurer</button>` :
                                `<button onclick="cacherArticle('${id}')" class="btn-cacher">Cacher</button>`
                            }
                            <button onclick="supprimerArticle('${id}')" class="btn-supprimer">Supprimer</button>
                        </td>
                    </tr>
                `;
            });
            html += '</table>';
            container.innerHTML = html;
        })
        .catch(error => {
            console.error('Erreur articles:', error);
            container.innerHTML = '<p>Erreur de chargement</p>';
        });
}

function cacherArticle(id) {
    afficherConfirm('Cacher cet article ?', function() {
        fetch(API_URL + '/admin/articles/' + encodeURIComponent(id) + '/hide', { method: 'POST' })
            .then(() => {
                chargerArticles();
                afficherNotification('Article cache');
            })
            .catch(error => alert('Erreur: ' + error));
    });
}

function restaurerArticle(id) {
    fetch(API_URL + '/admin/articles/' + encodeURIComponent(id) + '/unhide', { method: 'POST' })
        .then(() => {
            chargerArticles();
            afficherNotification('Article restaure');
        })
        .catch(error => alert('Erreur: ' + error));
}

function supprimerArticle(id) {
    afficherConfirm('Supprimer definitivement cet article ?', function() {
        fetch(API_URL + '/admin/articles/' + encodeURIComponent(id), { method: 'DELETE' })
            .then(() => {
                chargerArticles();
                afficherNotification('Article supprime');
            })
            .catch(error => alert('Erreur: ' + error));
    });
}

// ============================================================
// 4. LOGS
// ============================================================

function chargerLogs() {
    const container = document.getElementById('logsContainer');
    container.innerHTML = '<p class="loading">Chargement...</p>';
    
    fetch(API_URL + '/admin/logs')
        .then(response => response.json())
        .then(data => {
            if (!data.logs || data.logs.length === 0) {
                container.innerHTML = '<p>Aucun log disponible.</p>';
                return;
            }
            
            let html = '';
            data.logs.forEach(log => {
                const classe = log.type === 'ERREUR' ? 'error' : 'info';
                html += `
                    <div class="log-entry">
                        <span class="timestamp">${log.timestamp}</span>
                        <span class="${classe}">[${log.type}]</span>
                        ${log.message}
                    </div>
                `;
            });
            container.innerHTML = html;
        })
        .catch(error => {
            console.error('Erreur logs:', error);
            container.innerHTML = '<p>Erreur de chargement</p>';
        });
}

// ============================================================
// 5. INITIALISATION
// ============================================================

function initialiserAdmin() {
    console.log('Page Admin chargee');
    afficherAdminInfoModal();
    chargerStats();
    chargerSources();
    chargerArticles();
    chargerLogs();
}

// Vérifier l'authentification au chargement
document.addEventListener('DOMContentLoaded', function() {
    // Par défaut, montrer la page de login
    document.getElementById('loginPage').style.display = 'flex';
    document.getElementById('adminPage').style.display = 'none';
    
    // Si l'utilisateur appuie sur Entrée dans le champ mot de passe
    document.getElementById('passwordInput').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            document.getElementById('loginForm').dispatchEvent(new Event('submit'));
        }
    });
});
