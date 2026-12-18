LE CHEMIN DES ROIS - jalon 0.18

Contenu : un couloir, deux bases (Royaume joueur / Horde IA), un heros par camp (Paladin / Berserker),
4 types d'unites, 4 attitudes (Tenir, Avancer, Retraite, Suivre), 3 sorts de heros, IA adverse (3 difficultes).

Commandes : pouce gauche = deplacer le heros ; a droite = attaque et 3 sorts ;
en haut = produire une unite (appui long = 5) ; en bas = attitude de l'armee.

Fichiers
  main.py        interface Kivy (dessin par canvas, touchers captes au niveau de la fenetre)
  corridor.py    moteur de jeu (Python pur, sans Kivy)
  assets_data.py / sounds_data.py   images et sons integres (issus du RTS)
  tests/         simulations sans interface (sim_test.py, api_test.py, fake_kivy_test.py)

Compilation : deposer ces fichiers a la racine du depot GitHub -> onglet Actions -> "Build APK"
-> telecharger l'artefact "cheminrois-apk".

Tests (facultatif, sur PC) : python tests/sim_test.py 10
Journal d'erreurs : menu > Journal, ou pause > Journal d'erreurs (fichier crash.log dans le dossier de l'appli).

v0.1.1 : captation des touchers renforcee (deux voies) + ligne de diagnostic en bas a gauche (dernier toucher et bouton touche) + cercle jaune sous chaque doigt.

v0.1.2 : deplacement du heros en profondeur (manette 2D), sorts nommes + ecran Aide (menu et pause), rythme ralenti de 15 %,
difficulte revue (Facile = adversaire nettement plus faible, Difficile = plus dur).

v0.1.3 : le heros n'encaisse plus tout (les ennemis preferent une unite proche ; attitude Suivre : corps a corps devant le heros, archers derriere).

v0.2 : progression du heros. Experience (ennemis morts pres du heros), niveaux 1 a 10 (+1 point de competence, + vie et degats),
3 sorts a 3 niveaux a apprendre (bouton + dore), ultime au niveau 6 (Benediction royale / Fureur de Gorak),
niveau et barre d'experience dans la barre du haut, aide en deux pages. Le heros adverse progresse aussi (moins vite en Facile).

v0.2.1 : les unites contournent un allie immobile (fin du blocage de la cavalerie derriere les archers) ;
coups du heros plus efficaces (+80 %) avec chiffres de degats, cible marquee (triangle rouge) et effets places a la bonne profondeur ;
ecran allege (plus de diagnostic ni de version en jeu, attitudes plus discretes) ; difficulte Normal/Difficile reajustee.

v0.2.2 : le heros n'est plus bloque par les unites ou heros ennemis (il les traverse, ralenti au contact) ; seule une base ennemie est solide.
Un heros qui revient a la vie apparait derriere sa base et est invulnerable 2,5 s (anneau dore).

v0.2.3 : attitude Suivre - les catapultes (comme les archers) restent derriere le heros ; difficulte Normal et Difficile relevee.

v0.3 : camps neutres (3 camps sur le bord haut du terrain, combattus par les heros seulement, retour apres 150 s),
objets (potion, cor de guerre, bottes, anneau, amulette ; 3 emplacements), boutique pres de sa base, objets trouves dans les camps,
heros adverse qui explore les camps de son cote et qui achete des objets. Icones des objets : items_data.py.

v0.3.1 : les unites attaquent les creatures neutres eveillees (et celles-ci attaquent aussi les unites) ; les unites au corps a corps ne sont plus
bloquees par les archers/catapultes ; creatures moins resistantes (loups 140 PV, brutes 400 PV) ; les sorts du heros atteignent un camp
meme depuis la route (portee en profondeur elargie).

v0.4 : 3 heros par faction (Royaume : Paladin, Capitaine, Archimage ; Horde : Berserker, Chasseur, Chaman), choix du camp et du heros avant
chaque partie, 6 heros avec sorts nouveaux (tir precis, ligne de fleches, entrave, foudre en chaine, bouclier, salve/tempete),
heros adverse tire au hasard. Aide : 5 pages.

v0.5 : deux nouvelles factions, Elfes de la nuit (violet) et Morts-vivants (gris-vert), chacune avec 4 unites et 3 heros (6 heros de plus).
Images obtenues par recoloration des images existantes : factions_data.py, genere par tools/make_factions.py.
Le camp adverse est tire au hasard parmi les trois autres factions. Aide : une page de sorts par faction.

v0.6 : campagne didacticielle « Chronique de la Cartouche » : 4 chapitres (un par peuple) de 3 missions, histoire commune liee a l'histoire du jeu video
(1958 -> aujourd'hui), dialogues, objectifs a l'ecran, progression sauvegardee (progress.json). Donnees : campaign.py.
Moteur : compteurs de suivi, IA coupable, vagues scriptees, base ennemie protegee jusqu'a l'etape finale.

v0.7 : combats lisibles. Etincelles d'impact (couleur du camp attaquant, plus grosses pour heros, sorts et unites lourdes), recul des cibles,
arc de frappe des unites au corps a corps, recul des tireurs, projectiles orientes, mort animee (chute), secousse de camera sur les gros sorts,
petits chiffres de degats. Menu : bouton « Effets : complets / reduits ».

v0.8 : nouvelle campagne « La Couronne fêlée » (histoire a la Warcraft III, 4 actes, 12 missions). Le prince Aurèle prend la Couronne pour vaincre la Blême et
bascule ; Morwen (Morts-vivants), Gorak (Horde) et Ysalen (Elfes de la nuit) finissent par s'unir contre lui. Acte I Royaume (bases du jeu), acte II Morts-vivants
(sorts, niveaux, ultime), acte III Horde (profondeur, camps, boutique), acte IV Elfes de la nuit (défense, alliés, bataille finale). Mêmes mécaniques
enseignées qu'en 0.7 ; seuls les textes, les peuples et les adversaires changent. Données : campaign.py. Sauvegarde : progress.json (mêmes identifiants 1.1 à 4.3).

v0.9 : nouveau menu et sauvegardes. Menu : Partie PVP (contre l'ordinateur ; contre un joueur = bientôt), Nouvelle campagne (choix de la difficulté puis de l'emplacement),
Charger campagne (3 emplacements, suppression possible). Campagne linéaire : « Continuer » lance toujours la mission suivante, de la 1.1 à la 4.3, sans saut.
Sauvegarde automatique après chaque victoire (savegame.py, un fichier campagne_N.json par emplacement dans le dossier saves). L'ancien progress.json n'est plus lu :
l'histoire a changé, la campagne repart du début. Difficulté de campagne : acte I toujours en Facile (apprentissage) ; dès l'acte II, Normal = vagues +20 % et héros adverse plus fort,
Difficile = vagues +40 %, héros et économie adverses renforcés. Tests : tests/save_test.py (sauvegardes), tests/campaign_test.py [0|1|2] (pilote automatique par difficulté).

v0.10 : partie à deux téléphones (Partie PVP > Contre un joueur). Les deux téléphones doivent être sur le même réseau Wi-Fi, ou l'un en partage de connexion et l'autre connecté dessus.
Hôte : « Créer une partie », choix du peuple et du héros ; son adresse s'affiche. Invité : « Rejoindre une partie », choix du peuple et du héros ; la partie de l'hôte apparaît
toute seule (diffusion UDP sur le port 47808), sinon taper l'adresse de l'hôte sur le pavé numérique. La partie démarre dès que l'invité est connecté.
Principe (netplay.py) : l'hôte fait tourner la partie (camp de gauche) ; l'invité (camp de droite) envoie ses commandes et son déplacement et reçoit l'état ~20 fois par seconde, en prolongeant
la simulation localement entre deux états : pas de désynchronisation possible. Partie symétrique (aucune IA, même or, même héros, mêmes bases), pas de pause (la partie continue
boutique ou menu ouverts), « Quitter » prévient l'autre joueur. Les états reçus sont décodés avec un dépickler restreint aux classes du moteur.
Les deux téléphones doivent avoir la même version du jeu. Permissions Android ajoutées : ACCESS_WIFI_STATE, ACCESS_NETWORK_STATE (INTERNET existait déjà).
Tests : tests/netplay_test.py (liaison TCP réelle en local, sécurité, 16 duels de peuples), tests/fake_kivy_test.py (parcours complet hôte + invité).

v0.11 : mise en scène de l'histoire (sans nouvelle image ni son). Carte de titre à chaque début d'acte (emblème du peuple, titre, phrase d'ouverture, apparition progressive) ;
carte de fin d'acte avec épilogue et « À suivre », et carte de fin de campagne ; résumé « Précédemment » au chargement d'une sauvegarde ; dialogues qui s'écrivent mot à mot
(un appui affiche tout, un second passe à la ligne suivante), nom du personnage dans la couleur de son peuple, bouton « Passer » pour sauter un dialogue.
Textes : campaign.py (CHAPTERS : card, epilogue ; RECAPS ; SPEAKER_COLORS). Vitesse des dialogues : DLG_WORDS_PER_S dans main.py.

v0.12 : vue inversée pour l'invité d'une partie en réseau. Le terrain est dessiné en miroir (transformation de la toile Kivy autour du terrain seulement) : l'invité se voit à gauche et avance vers la droite, comme l'hôte.
Les textes du terrain (dégâts, étiquettes) sont retournés une seconde fois pour rester lisibles ; la manette est inversée (droite de l'écran = vers l'ennemi) ; la mini-barre du couloir est inversée aussi ;
les couleurs « mon camp / ennemi » suivent le camp du joueur. L'interface (cartes, héros, sorts, boutique) n'est jamais inversée. Le calcul de la partie ne change pas : seul l'affichage est en miroir.

v0.13 : équité du moteur et outils d'équilibrage. Correction : l'ordre d'action des unités, des héros et des bases est désormais tiré au hasard à chaque pas (corridor.py, _step). Avant, l'unité placée
la première dans la liste frappait avant l'autre et l'emportait : dans des duels de groupes identiques, l'issue dépendait du camp, et l'hôte (gauche) ne gagnait que 45 % des parties IA contre IA (1 470 parties).
Après correction : 48 % ± 4 sur 731 parties, sans écart significatif. Équilibre des peuples mesuré après correction (731 parties IA contre IA, camps symétriques) : Royaume 49 %, Horde 46 %, Elfes de la nuit 49 %,
Morts-vivants 55 %, tous dans la marge d'erreur (±6) ; deux héros ressortent hors de la marge d'erreur : le Pestilent des Morts-vivants (64 % ± 8, fort) et le Chasseur de la Horde (39 % ± 8, faible) ; les autres héros restent proches de 50 % (marge ±8 à ±10). Aucune statistique de peuple ou de héros n'a été modifiée dans cette version : ces deux écarts sont à confirmer par de vraies parties avant d'ajuster.
Outils : tools/balance.py <graine> <nombre> [secondes] (parties IA contre IA symétriques, résultats ajoutés à tools/balance_results.jsonl) et tools/balance_report.py (rapport : biais de côté, peuples, duels, héros).
Les chiffres des héros dépendent de l'usage des sorts par l'IA ; ils ne remplacent pas les retours de vraies parties à deux.

v0.14 : identité par peuple, réglages, réseau plus solide (aucune image ni aucun son fournis : tout est fabriqué par code).
Sons : tools/make_sounds.py synthétise (numpy, scipy, ffmpeg) et écrit sounds_faction_data.py : une musique de bataille par peuple (Royaume : marche en ré majeur, cuivres et caisse claire ;
Horde : tambours et cors graves en ré mineur pentatonique ; Elfes de la nuit : valse lente en la dorien, harpe et flûte ; Morts-vivants : marche funèbre en mi phrygien, chœur grave et cloches),
une musique d'histoire (cartes d'acte, résumé) et une de fin de campagne, 4 effets par peuple (coup, tir, sort, mort) et 3 effets communs (cor de guerre, niveau gagné, base détruite).
Le moteur indique de quel peuple vient chaque son ; l'interface choisit l'effet correspondant. Je n'ai pas pu écouter ces sons : seules leurs mesures (durée, niveau, boucle, timbre) sont vérifiées.
Visuels : lueur de la couleur du peuple sous chaque unité, anneau pulsé sous les héros, ambiance propre à chaque peuple (volutes vertes des Morts-vivants, étincelles lunaires des Elfes de la nuit, poussière de la Horde,
éclats dorés du Royaume) ; en campagne, teinte propre à chaque acte (marais verdâtre, terres rougeâtres, nuit bleutée) et brume aux actes II et IV. Les unités elles-mêmes sont toujours les mêmes images
(les Elfes de la nuit et les Morts-vivants restent des recolorations) : de vrais dessins restent à produire.
Réglages (menu, Réglages, fichier reglages.json) : volume de la musique et des effets, vitesse des dialogues (lent, normal, rapide), effets visuels complets ou réduits. Module prefs.py.
Aide : nouvelle page sur la campagne, le jeu à deux et les réglages.
Réseau : indicateur de qualité en jeu (ping de l'invité, silence), bandeau « Connexion instable » et message plus clair si le Wi-Fi coupe, bouton Revanche en fin de partie à deux (mêmes peuples et héros).
Tests : tests/prefs_test.py, tests/netplay_test.py (ping, qualité, revanche), tests/fake_kivy_test.py (réglages, sons par peuple, revanche).

v0.15 : ajustement du Pestilent (Morts-vivants) d'après les simulations : vie 740 -> 710 et dégâts 30 -> 29. Mesures (tools/balance_hero.py, parties IA contre IA symétriques contre des adversaires tirés au hasard) :
avant 63 % de victoires (± 5, 304 parties) ; avec le réglage retenu 55 % (± 6) sur les mêmes parties, puis 55 % (± 6, 276 parties) sur de nouvelles parties. Un réglage plus fort (vie 680, dégâts 28) donnait 47 %.
Le Chasseur de la Horde n'est pas modifié : une nouvelle mesure donne 48 % (± 6, 290 parties) ; le 39 % de la première mesure venait en grande partie du hasard. Les chiffres dépendent de l'usage des sorts par l'IA.
Nouvel outil : tools/balance_hero.py <peuple> <numéro_héros> <parties> [graine] [secondes].

v0.16 : pilote de la campagne étoffée : 4 missions à particularité, soit 16 missions au total. Trois nouvelles mécaniques (corridor.py, campaign.py) :
- Escorte : des villageois (Unit.civil) suivent le héros et ne combattent pas ; il faut en amener un nombre minimal à un drapeau doré ; trop de morts = mission perdue. Objectif 'escort'.
- Village à défendre (Village) : bâtiment que les ennemis attaquent comme une base, avec sa barre de vie ; s'il tombe, mission perdue. Objectif 'defend'.
- Zone à tenir (Game.zones) : le héros dedans, sans ennemi ; un ennemi dans la zone fait reculer la jauge. Objectif 'hold'.
Actions de mission ajoutées : convoy, shelter, mark, village, zone, clear, ambush (ennemis qui apparaissent à une position donnée).
Nouvelles missions : 1.3 Le convoi (Royaume, escorte, héros Capitaine), 2.3 Le cercle de pierres (Morts-vivants, zone à tenir, Nécromancien), 3.3 Le village du gué (Horde, défense, Chaman),
4.3 L'Arbre-mémoire (Elfes de la nuit, défense et zone à tenir en même temps, Gardien). Les anciennes missions X.3 sont devenues X.4 (Val-Clair, Fort-Aurore, Cor-d'Aube, Le Chemin des Rois).
Anciennes sauvegardes : migrées automatiquement (savegame.py, champ ver) ; une sauvegarde qui avait dépassé la mission 1.2 reprend à la nouvelle 1.3 et rejoue les missions suivantes, car elles sont liées par l'histoire.
Réglage de difficulté mesuré avec le pilote automatique (tests/campaign_test.py et tools/tune_missions.py) : les quatre missions sont gagnées en Facile, Normal et Difficile, avec une marge (village à 60-80 % de vie en fin de mission,
quelques villageois perdus) ; un joueur humain sera moins précis que le pilote. Un héros immobile perd les missions de défense.
Affichage : drapeau doré, cercle jaune qui se remplit (secondes tenues), village avec barre de vie, paysans pour le convoi. Aide et textes mis à jour (16 missions).

v0.17 : quatre missions de plus (20 au total) et rappel visuel des objectifs.
Nouvelles missions (X.4, les finales de chaque acte passent en X.5) : 1.4 Les deux hameaux (Royaume, Archimage : défendre deux villages à la fois), 2.4 Le cimetière (Morts-vivants, Pestilent : nécromancie, chaque ennemi
tué se relève dans l'armée), 3.4 La grande chasse (Horde, Chasseur : vaincre 3 camps en 60 s), 4.4 La procession (Elfes de la nuit, Prêtresse : escorte puis zone à tenir). Les 12 héros ont maintenant chacun leur mission.
Mécaniques ajoutées : plusieurs villages à défendre, règle « necro » (Game.necro), objectifs à durée limitée (champ limit : compte à rebours [n s] affiché, mission perdue à zéro), vagues périodiques à une position donnée
(every_at), enemis qui apparaissent à une position donnée (ambush), nombre et vitesse du convoi réglables.
Rappel des objectifs (main.py, draw_objectives) : bannière « OBJECTIF » à chaque nouvelle étape, lueur dorée et reflet qui balaie le premier objectif à faire toutes les 30 s, éclair vert quand la progression change,
flèches discrètes au bord de l'écran vers la cible (drapeau, cercle, village, base ennemie) avec la distance quand elle est hors de vue.
Sauvegardes : version 3 ; migration en chaîne des versions 1 et 2 (une sauvegarde reprend à la première mission nouvelle qu'elle n'a pas jouée).
Réglage mesuré au pilote automatique : 1.4 difficile (villages à 40 % de vie en fin de mission), 4.4 serrée en Difficile (4 anciens sur 5 arrivent) ; 2.4 et 3.4 sont plus faciles pour le pilote (missions de respiration) :
à durcir si elles paraissent trop simples (campaign.py, vagues et limites de temps ; outil tools/tune_missions.py).

v0.18 : scénettes en jeu (cinématiques légères). scenes.py (Python pur) décrit une scène comme une liste de commandes (caméra, mouvements du héros et de figurants, effets, sons, musique, fondus, teinte, éclair, secousse, bandes de cinéma, légende,
dialogues, décors : flammes, Couronne fêlée) et SceneRunner la déroule ; main.py la dessine (état « scene », bouton Passer, Échap pour sauter) sans interface de combat. Une mission annonce sa scène par le champ scene ;
la scène remplace alors le dialogue de conclusion. Scène pilote : « couronne » (fin de la mission 1.5 Val-Clair : Val-Clair brûle, nuit, tombeau des rois, Aurèle prend la Couronne fêlée, les morts se relèvent), environ 20 s hors lecture des dialogues.
Les unités n'ont qu'une image : pas d'animation de personnage, la scène repose sur la caméra, les déplacements, les effets, les sons et le texte. Rendu non vérifié à l'écran (tests : tests/scene_test.py, parcours complet dans tests/fake_kivy_test.py).
Pour ajouter une scène : une entrée dans SCENES (scenes.py) et scene='nom' dans la mission (campaign.py).
