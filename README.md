\documentclass{RapportEnsias}

% include packages here
\usepackage{geometry}
\usepackage{lipsum}
\usepackage{minted}
\usepackage[french]{babel}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{hyperref}
\usepackage{enumitem}
\usepackage{graphicx}
\usepackage{float}
% \usepackage[inner=2.5cm,outer=2.5cm,top=2.5cm,bottom=2.5cm]{geometry}
\geometry{inner=2.5cm,outer=2.5cm,top=2.5cm,bottom=3.5cm}
\usepackage{soul}
\usepackage{parskip}
\usepackage{fancyhdr}


\definecolor{bg}{rgb}{0.95,0.95,0.95}

% Configuration
\setlength{\parindent}{0.5cm}
\setlist{leftmargin=*}
\setcounter{secnumdepth}{4}
\setcounter{tocdepth}{4}
\renewcommand{\theparagraph}{\thesubsubsection.\arabic{paragraph}}

% Informations du rapport (pour la page de garde ENSIAS)
\titre{Sécurité des systèmes embarqués : Attaque et protection d'un routeur}
\sujet{Projet Fédérateur}
\enseignante{Pr. OULIDI OUMALI Khaoula}
\eleves{ABBA Salma \\ OTMANE Abdallah}
\jury{Pr.Rahal ROMADI   -   Président du jury  \\ Pr.Fatima Zahra HARMOUCH - Examinateur\\ Pr.Khaoula OULIDI OUMALI  -  Encadrante}   % modifie avec les vrais noms
\annee{Année universitaire 2025-2026}
\justifying
\begin{document}

% ===================================================================
% PAGE DE GARDE (via classe RapportEnsias)
% ===================================================================
\fairemarges
\fairepagedegarde

% --- CONFIGURATION DES EN-TÊTES DYNAMIQUES ---
\pagestyle{fancy}
\fancyhf{} % Nettoie les styles par défaut
\fancyhead[R]{\textit{\leftmark}} % Affiche le nom de la section (chapitre) active à droite en italique
\fancyfoot[C]{\thepage} % Affiche le numéro de page au centre en bas
\renewcommand{\headrulewidth}{0.5pt} % Fine ligne de séparation de 0.5pt sous l'en-tête



% ===================================================================
% DÉDICACE
% ===================================================================
\newpage
\thispagestyle{empty}

\addcontentsline{toc}{section}{Dédicace}

\begin{center}
    \vspace*{2cm}
    {\Huge \textbf{Dédicace}}
    \vspace{1cm}
\end{center}

\textit{« Derrière chaque réussite, il y a des êtres silencieux}
\textit{qui ont cru, soutenu et prié, sans jamais rien demander en retour. »}

\vspace{0.5cm}

\begin{center}
    {\textit{\textbf{À nos chères familles…}}}
\end{center}

\vspace{0.2cm}

À nos \textbf{mères}, sources de tendresse et de dévouement sans limites, et à
nos \textbf{pères}, piliers de force et de sagesse. Aucun mot ne sera jamais à
la hauteur de ce que vous méritez. Vos prières ont été notre bouclier, votre
amour notre certitude. Ce travail est le fruit de vos sacrifices autant que
de nos nuits. Nous vous aimons.

\vspace{0.3cm}

\begin{center}
    {\textit{\textbf{À nos frères et sœurs…}}}
\end{center}

\vspace{0.2cm}

Nos premiers complices, pour votre présence chaleureuse, vos encouragements
sincères et la joie que vous apportez chaque jour dans nos vies. Vous êtes
notre refuge et notre force.

\vspace{0.3cm}

\begin{center}
    {\textit{\textbf{À nous-mêmes, Salma et Abdallah…}}}
\end{center}

\vspace{0.2cm}

Pour les longues heures de travail partagées, la patience mutuelle et la
complicité qui ont rendu cette aventure plus belle. Chaque doute surmonté,
chaque victoire célébrée ensemble restera gravée.

\vspace{0.3cm}



\begin{center}
    {\textit{\textbf{À toutes les personnes qui nous ont soutenus…}}}
\end{center}

\vspace{0.2cm}

Psychologiquement et moralement tout au long de ce projet, merci pour votre
présence et votre soutien indéfectible.

\vspace{0.3cm}

Cette aventure était chargée d'ambition, de doutes, de larmes et de joie.
Elle restera gravée dans nos cœurs pour toujours. Merci à vous tous d'en avoir
fait partie.

\vspace{0.5cm}

\textit{Nous vous dédions ce travail avec tout notre amour et notre gratitude.}

% ===================================================================
% REMERCIEMENTS
% ===================================================================
\newpage
\thispagestyle{empty}

% ===== AJOUTER DANS LA TABLE DES MATIÈRES =====
\addcontentsline{toc}{section}{Remerciements}

\begin{center}
    \vspace*{2cm}
    {\Huge \textbf{Remerciements}}
    \vspace{1cm}
\end{center}

Au terme de ce travail, il nous est agréable d'exprimer notre sincère gratitude
envers toutes les personnes qui ont contribué, de près ou de loin, à son
aboutissement.

\vspace{0.3cm}

Je remercie avant tout \textbf{Allah} pour la force, la patience et la
sérénité qu'Il nous a accordées tout au long de ce processus.

\vspace{0.3cm}

Nous tenons à remercier tout particulièrement \textbf{Madame Khaoula Oulidi
Oumali}, notre encadrante, pour sa disponibilité, ses conseils avisés, sa
rigueur et son accompagnement bienveillant tout au long de ce projet
fédérateur. Ses orientations ont été d'une aide précieuse.

\vspace{0.3cm}

Nous adressons également nos remerciements aux \textbf{membres du jury}, qui ont
accepté d'évaluer ce travail et de lui accorder leur attention. Leur présence
est un honneur.

\vspace{0.3cm}

Nous remercions aussi l'ensemble des \textbf{professeurs} qui nous ont accompagnés
durant notre formation. Chaque réponse, même brève, chaque conseil, même
succinct, a eu son importance et a contribué à notre progression.

\vspace{0.3cm}

Enfin, notre gratitude va à toutes les personnes qui ont cru en nous et qui nous
ont encouragés à aller jusqu'au bout. Ce travail est aussi le vôtre.

\vspace{0.3cm}

\textit{Merci infiniment.}

\newpage



% ===================================================================
% RÉSUMÉ
% ===================================================================

\include{liminaire/resume.tex}

% ===================================================================
% ABSTRACT
% ===================================================================
\include{liminaire/abstract.tex}

% ===================================================================
% TABLE DES MATIÈRES
% ===================================================================
\tabledematieres



% ===================================================================
% LISTE DES FIGURES
% ===================================================================
{
\renewcommand{\listfigurename}{}  % ← Vide le titre automatique
\begin{center}
    {\Huge \textbf{Table des figures}}
    \vspace{0.5cm}
\end{center}
\listoffigures
}
\newpage

% ===================================================================
% LISTE DES TABLES
% ===================================================================
{
\renewcommand{\listtablename}{}  % Vide le titre automatique
\begin{center}
    {\Huge \textbf{Liste des tables}}
    \vspace{0.5cm}
\end{center}
\listoftables
}
\newpage

% ===================================================================
% INTRODUCTION GÉNÉRALE
% ===================================================================

\include{liminaire/intro.tex}

% ===================================================================
% LISTE DES ABRÉVIATIONS
% ===================================================================
\begin{center}
    {\Huge \textbf{Liste des abréviations}}
    \vspace{0.5cm}
\end{center}
\addcontentsline{toc}{section}{Liste des abréviations}

\begin{itemize}
    \item \textbf{ASLR} : Address Space Layout Randomization
    \item \textbf{CFI} : Control Flow Integrity
    \item \textbf{CVE} : Common Vulnerabilities and Exposures
    \item \textbf{CWE} : Common Weakness Enumeration
    \item \textbf{DEP} : Data Execution Prevention
    \item \textbf{DoS} : Denial of Service (Déni de service)
    \item \textbf{ELF} : Executable and Linkable Format
    \item \textbf{EOL} : End of Life (Fin de vie)
    \item \textbf{GCC} : GNU Compiler Collection
    \item \textbf{httpd} : HTTP Daemon (serveur web)
    \item \textbf{IoT} : Internet of Things
    \item \textbf{MIPS} : Microprocessor without Interlocked Pipeline Stages
    \item \textbf{QEMU} : Quick EMUlator
    \item \textbf{ROP} : Return-Oriented Programming
\end{itemize}

\newpage





% ===================================================================
% CHAPITRE 2 - TITRE
% ===================================================================

\include{chapitres/chapitre2}

% ===================================================================
% CHAPITRE 3 - TITRE
% ===================================================================

\include{chapitres/chapitre3}

% ===================================================================
% CHAPITRE 4 - TITRE
% ===================================================================

\include{chapitres/chapitre4}

% ===================================================================
% CHAPITRE 4 - TITRE
% ===================================================================

\include{chapitres/chapitre5}

% ===================================================================
% SECTION 6 : CONCLUSION 
% ===================================================================
\newpage
\thispagestyle{empty}

\addcontentsline{toc}{section}{Conclusion}

\begin{center}
    \vspace*{2cm}
    {\Huge \textbf{Conclusion générale}}
    \vspace{1cm}
\end{center}

\noindent
Quand on nous a proposé ce sujet, on ne savait pas vraiment dans quoi on
s'embarquait. Un routeur, une CVE, des systèmes embarqués... Des mots
qu'on connaissait à peine. Aujourd'hui, en écrivant ces dernières lignes,
on réalise le chemin parcouru et on en est fiers.

\vspace{0.3cm}

\noindent
Notre point de départ était simple : comprendre et reproduire la vulnérabilité
\textbf{CVE-2022-30024} affectant le routeur \textbf{TP-Link TL-WR841N V11}.
Mais entre la théorie et la pratique, il y a souvent un gouffre. On l'a
vite compris.

\vspace{0.3cm}

\noindent
On a commencé par extraire le firmware avec \textbf{binwalk}, analyser le
binaire, et tenter d'émuler le tout
sous \textbf{QEMU}. Honnêtement, on pensait que ça irait vite. Mais
\texttt{httpd} refusait obstinément de tourner — trop de dépendances
matérielles, trop de contraintes propres au vrai équipement. On a bloqué
là pendant un moment. On a douté. Et puis on a pris une décision : acheter
un vrai routeur et attaquer pour de vrai.

\vspace{0.3cm}

\noindent
Ce jour-là, quelque chose a changé dans notre façon d'aborder le projet.
On n'était plus dans un exercice académique — on était face à un équipement
réel, utilisé par des millions de personnes à travers le monde. La
responsabilité était différente. La motivation aussi.

\vspace{0.3cm}

\noindent
Nouveau problème : l'interface web du routeur tronquait nos paramètres.
Impossible d'envoyer un payload suffisamment long via le navigateur. On a
cherché, on a fouillé, et on a trouvé : \textbf{curl}. Un simple outil en
ligne de commande qui a tout changé. On a envoyé notre requête, et quelques
secondes plus tard... le serveur web a planté. Le crash tant attendu.
\textbf{On avait réussi.}

\vspace{0.3cm}

\noindent
Ce moment restera gravé. Pas parce que c'était spectaculaire — techniquement,
ce n'est qu'un crash. Mais parce qu'il représentait des semaines de travail,
de lectures, d'essais et d'erreurs. Il nous a prouvé que la CVE-2022-30024
n'est pas qu'une entrée dans une base de données : c'est une vraie faille,
exploitable, sur un vrai appareil qu'on peut acheter pour quelques euros.

\vspace{0.3cm}

\noindent
On a ensuite travaillé sur les défenses. On a comparé \textbf{ASLR, NX Bit,
CFI, Fortify Source, Stack Canary et Shadow Stack}, en gardant en tête une
contrainte que les systèmes embarqués imposent toujours : les ressources
sont limitées. Notre recommandation — \textbf{Stack Canary + Shadow Stack}
— est le fruit de cette réflexion. Ce n'est pas la solution parfaite, mais
c'est la plus réaliste pour un équipement comme le nôtre.

\vspace{0.3cm}

\noindent
On ne va pas prétendre que tout s'est passé comme prévu. L'émulation a
échoué. Certaines pistes n'ont mené nulle part. On a passé des soirées à
chercher pourquoi ça ne marchait pas, à relire des documentations techniques
en anglais, à tester encore et encore. Mais c'est exactement ça qui nous
a le plus appris — pas les succès, mais les obstacles qu'on a dû surmonter
pour avancer.

\vspace{0.3cm}

\noindent
Ce projet nous laisse aussi des regrets, et on préfère être honnêtes là-dessus.
On aurait voulu implémenter les protections directement sur le routeur
physique. On aurait voulu aller plus loin dans l'exploitation. Le temps
nous a manqué. Mais ces perspectives ouvertes ne sont pas des échecs —
elles montrent qu'on a compris l'étendue du sujet, et qu'il y a encore
beaucoup à explorer.

\vspace{0.3cm}

\noindent
En définitive, ce projet nous a appris que la cybersécurité des objets
connectés est un domaine vaste, complexe, et profondément humain. Derrière
chaque vulnérabilité, il y a des ingénieurs qui n'ont pas eu le temps, les
moyens, ou l'information pour protéger leur produit. Et derrière chaque
patch, il y a des gens qui ont cherché, trouvé, et partagé. On espère,
modestement, faire partie de cette chaîne.

\vspace{0.5cm}

\noindent
\textit{Ce projet a été une aventure — difficile, parfois frustrante, mais
toujours passionnante. On remercie chaleureusement toutes les personnes
qui nous ont accompagnés, guidés, ou simplement encouragés en cours de route.
Ce travail, c'est aussi le leur.}

% ===================================================================
% BIBLIOGRAPHIE
% ===================================================================
\newpage
\thispagestyle{empty}

\addcontentsline{toc}{section}{Bibliographie}

\begin{center}
    \vspace*{2cm}
    {\Huge \textbf{Bibliographie}}
    \vspace{1cm}
\end{center}
\renewcommand{\refname}{} 

\noindent
\begin{thebibliography}{99}

\bibitem{catspower2021}
Cats Power Design, 
\textit{Système embarqué : qu'est-ce que c'est ?}, 
Disponible : \url{https://www.catspowerdesign.fr/actualites/systeme-embarque}.
Consulté le 22 juin 2026.

% \bibitem{agixis2019}
% Agixis, 
% \textit{L'électronique embarquée fait partie de notre quotidien. Focus !}, 
% Disponible : \url{https://www.agixis.com/focus-lelectronique-embarquee/}.
% Consulté le 22 juin 2026.

\bibitem{parlezvous2023}
ParlezVousTech, 
\textit{Embedded Systems Fundamentals: A Beginner's Guide}, 
Disponible : \url{https://www.parlezvoustech.com/en/systemes-embarques-guide-debutants/}.
Consulté le 22 juin 2026.

\bibitem{posterLPNHE2024}
Martin D., Meunier J.-L., Russo S., Crescioli F., Vallereau A., Dhellot M., 
Sepulveda E., Voisin V., Colley J.-M., Terront D., 
\textit{Groupe de travail DE systèmes embarqués}, 
Poster présenté à la Biennale du LPNHE, 
IN2P3, 2024. 
Disponible : \url{https://indico.in2p3.fr/event/32013/contributions/134302/attachments/84738/127207/posterEmbarque_biennale_diego.pdf}.
Consulté le 22 juin 2026.

\bibitem{formip2023}
Formip, 
\textit{Routeur : Les rôles et les composants}, 
Disponible : \url{https://www.formip.com/pages/blog/routeur-les-roles-et-les-composants}.
Consulté le 22 juin 2026.

\bibitem{qemu_shakti}
Blog Shakti, 
\textit{How to use QEMU for SHAKTI Processor?}, 
Disponible : \url{https://blogshakti.org.in/qemu-for-shakti/}.
Consulté le 22 juin 2026.
\end{thebibliography}

\bibitem{viettel2022}
Viettel Cyber Security, 
\textit{1day to 0day (CVE-2022-30024) on TP-Link TL-WR841N},
Disponible : \url{https://blog.viettelcybersecurity.com/1day-to-0day-on-tl-link-tl-wr841n/}.
Consulté le 24 juin 2026.

\end{document}
