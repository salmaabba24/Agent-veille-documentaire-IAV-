// -*- coding: utf-8 -*-

// ============================================================
// 0. INFO MODAL - Affichage au chargement de la page
// ============================================================

function fermerInfoModal() {
    document.getElementById('infoModal').classList.remove('active');
}

// Afficher la modale d'information au chargement de la page
document.addEventListener('DOMContentLoaded', function() {
    setTimeout(function() {
        document.getElementById('infoModal').classList.add('active');
    }, 300);
});

// ===== CHARGEMENT DES ARTICLES =====
function chargerArticles() {
    console.log('Chargement des articles...');
    
    fetch('articles.json?t=' + new Date().getTime())
        .then(response => {
            if (!response.ok) throw new Error('Status: ' + response.status);
            return response.json();
        })
        .then(data => {
            console.log('JSON charge, ' + data.articles.length + ' articles');
            
            if (!data.articles || data.articles.length === 0) {
                afficherAucunArticle();
                return;
            }
            
            // Filtrer les articles cachés (pour plus tard)
            const articles = data.articles.filter(a => !a.cache);
            
            if (articles.length === 0) {
                afficherAucunArticle();
                return;
            }
            
            // Traiter les articles AVEC résumés IA, scores, badges
            const articlesTraites = articles.map((a, index) => ({
                titre: a.titre || 'Titre inconnu',
                date: a.date || 'Date inconnue',
                source: a.source || 'Source inconnue',
                resume: a.resume_ia || a.resume || 'Resume non disponible',
                score: a.score || 0,
                lien: a.lien || '#',
                recommande: index === 0,
                aLire: index === 1
            }));
            
            afficherDocuments(articlesTraites);
            
            document.getElementById('statsCount').textContent = articlesTraites.length + ' documents analyses';
            document.getElementById('statsDate').textContent = 'Derniere mise a jour : ' + new Date().toLocaleDateString('fr-FR');
            document.getElementById('statsMode').textContent = 'Mode : Agent';
        })
        .catch(error => {
            console.error('Erreur:', error);
            afficherAucunArticle();
        });
}

function afficherAucunArticle() {
    const container = document.getElementById('documentsContainer');
    container.innerHTML = `<div class="document-item">
        <div class="titre">Aucun article collecte. Lancez l'agent d'abord.</div>
        <p>Commande : py agent_veille.py</p>
    </div>`;
    document.getElementById('statsCount').textContent = '0 documents';
    document.getElementById('statsDate').textContent = 'Derniere mise a jour : ' + new Date().toLocaleDateString('fr-FR');
}

// ===== AFFICHAGE DES DOCUMENTS (UN SEUL MODE) =====
function afficherDocuments(articles) {
    const container = document.getElementById('documentsContainer');
    
    if (!articles || articles.length === 0) {
        afficherAucunArticle();
        return;
    }
    
    let html = '';
    articles.forEach(a => {
        // Badges
        let badge = '';
        if (a.recommande) badge = '<span class="badge-recommande">RECOMMANDE</span>';
        else if (a.aLire) badge = '<span class="badge-a-lire">A LIRE</span>';
        
        const dateDisplay = a.date ? 'Date : ' + a.date : '';
        const sourceDisplay = a.source ? 'Source : ' + a.source : '';
        const scoreDisplay = a.score > 0 ? '| Score : ' + a.score : '';
        
        // Nettoyer le résumé pour enlever "Title:" et "Summary:" si présents
        let resumeDisplay = a.resume && a.resume !== 'Resume non disponible' ? a.resume : '';
        if (resumeDisplay) {
            // Enlever les parties "Title: ... Summary:" pour garder uniquement le résumé
            resumeDisplay = resumeDisplay.replace(/Title:.*?Summary:/, '');
            resumeDisplay = resumeDisplay.trim();
        }
        
        const lienDisplay = a.lien && a.lien !== '#' ? `<a href="${a.lien}" target="_blank" class="lire-suite">Lire l'article original</a>` : '';
        
        html += `
        <div class="document-item">
            ${dateDisplay ? `<div class="date">${dateDisplay}</div>` : ''}
            <div class="titre">${a.titre} ${badge}</div>
            ${sourceDisplay ? `<div class="source">${sourceDisplay} ${scoreDisplay}</div>` : ''}
            ${resumeDisplay ? `<div class="resume"><span class="resume-label">Resume :</span> ${resumeDisplay}</div>` : ''}
            ${lienDisplay}
        </div>
        `;
    });
    
    container.innerHTML = html;
    document.getElementById('statsCount').textContent = articles.length + ' documents analyses';
    document.getElementById('statsMode').textContent = 'Mode : Agent';
}

// ===== LANCER COLLECTE =====
function lancerCollecte() {
    const btn = document.getElementById('btnLancer');
    const indicator = document.getElementById('loadingIndicator');
    const container = document.getElementById('documentsContainer');
    
    btn.textContent = 'Collecte en cours...';
    btn.disabled = true;
    indicator.style.display = 'block';
    container.innerHTML = '';
    
    setTimeout(() => {
        indicator.style.display = 'none';
        container.innerHTML = `<div style="padding:20px;background:#fff3cd;border-radius:10px;border-left:4px solid #ffc107;">
            <h3>Lancez l'agent manuellement</h3>
            <p>Ouvrez un terminal :</p>
            <code style="background:#2c3e50;color:white;padding:10px;display:block;border-radius:5px;">cd src<br>py agent_veille.py</code>
            <p>Puis actualisez (F5).</p>
        </div>`;
        btn.textContent = 'Lancer la collecte';
        btn.disabled = false;
        document.getElementById('statsDate').textContent = 'Derniere mise a jour : Actualisez apres l\'agent';
    }, 3000);
}

// ===== CHATBOT =====
function ouvrirChatbotPopup() {
    const popup = document.getElementById('chatbotPopup');
    popup.classList.add('open');
    document.getElementById('chatbotInput').focus();
    
    const messages = document.getElementById('chatbotMessages');
    if (messages.children.length === 0) {
        const welcomeMsg = document.createElement('div');
        welcomeMsg.className = 'message assistant';
        welcomeMsg.textContent = 'Bonjour ! Je suis votre assistant de veille documentaire. Posez-moi une question sur les articles collectes.';
        messages.appendChild(welcomeMsg);
    }
}

function fermerChatbot() {
    document.getElementById('chatbotPopup').classList.remove('open');
}

function envoyerMessage() {
    const input = document.getElementById('chatbotInput');
    const message = input.value.trim();
    if (!message) return;
    
    const messagesContainer = document.getElementById('chatbotMessages');
    
    const userMsg = document.createElement('div');
    userMsg.className = 'message user';
    userMsg.textContent = message;
    messagesContainer.appendChild(userMsg);
    
    input.value = '';
    input.disabled = true;
    document.querySelector('.chatbot-input button').disabled = true;
    
    const loadingMsg = document.createElement('div');
    loadingMsg.className = 'message assistant';
    loadingMsg.textContent = 'Reflexion en cours...';
    loadingMsg.id = 'loadingMessage';
    messagesContainer.appendChild(loadingMsg);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
    
    fetch('http://localhost:5000/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: message })
    })
    .then(response => response.json())
    .then(data => {
        const loading = document.getElementById('loadingMessage');
        if (loading) loading.remove();
        
        const assistantMsg = document.createElement('div');
        assistantMsg.className = 'message assistant';
        assistantMsg.textContent = data.reponse || data.message || 'Desole, je n\'ai pas pu trouver de reponse.';
        messagesContainer.appendChild(assistantMsg);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    })
    .catch(error => {
        const loading = document.getElementById('loadingMessage');
        if (loading) loading.remove();
        
        const errorMsg = document.createElement('div');
        errorMsg.className = 'message assistant';
        errorMsg.textContent = 'Erreur de connexion. Verifie que l\'API est lancee : py agent_api.py';
        messagesContainer.appendChild(errorMsg);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
        console.error('Erreur chatbot:', error);
    })
    .finally(() => {
        input.disabled = false;
        document.querySelector('.chatbot-input button').disabled = false;
        input.focus();
    });
}

// ===== INITIALISATION =====
document.addEventListener('DOMContentLoaded', function() {
    console.log('Page chargee');
    chargerArticles();
});

document.addEventListener('visibilitychange', function() {
    if (!document.hidden) {
        chargerArticles();
    }
});

// Fermer la popup en cliquant a l'exterieur
document.addEventListener('click', function(event) {
    const popup = document.getElementById('chatbotPopup');
    const openBtn = document.querySelector('.chat-floating-btn');
    
    if (popup.classList.contains('open') && 
        !popup.contains(event.target) && 
        !openBtn.contains(event.target)) {
        fermerChatbot();
    }
});