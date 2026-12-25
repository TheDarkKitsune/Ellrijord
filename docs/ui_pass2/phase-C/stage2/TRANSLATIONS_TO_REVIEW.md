# Stage 2: texts for the translation review (M4)

67 new texts, in game/lang/. English is the original. German uses "Sie", French "vous", Spanish "tú", Portuguese "você". Gaps such as `{count}` are filled by the game.
A native speaker has not read them yet. Story, quests, item names, fish and character texts were not touched.

`hub_tip_body` is spoken by Mini Tsuki to the player's character. It uses the familiar form ("du", "tu"), as between siblings. Please check that this suits the character.

## Frame, Overview and Quests

| Key | English | German | French | Spanish | Portuguese |
|---|---|---|---|---|---|
| `hub_title` | Player Hub | Spieler-Hub | Espace joueur | Centro del jugador | Central do jogador |
| `hub_back` | Return to story | Zurück zur Geschichte | Retour à l’histoire | Volver a la historia | Voltar à história |
| `hub_overview` | Overview | Übersicht | Aperçu | Resumen | Visão geral |
| `hub_quests` | Quests | Aufgaben | Quêtes | Misiones | Missões |
| `hub_inventory` | Inventory | Inventar | Inventaire | Inventario | Inventário |
| `hub_collectibles` | Collectibles | Sammelstücke | Trouvailles | Coleccionables | Colecionáveis |
| `hub_see_coll` | View collectibles | Sammelstücke ansehen | Voir les trouvailles | Ver los coleccionables | Ver colecionáveis |
| `hub_journey` | Your journey | Ihre Reise | Votre voyage | Tu viaje | Sua jornada |
| `hub_today` | Today’s objectives | Heutige Ziele | Objectifs du jour | Objetivos de hoy | Objetivos de hoje |
| `hub_log` | Quest log | Aufgabenbuch | Journal de quêtes | Registro de misiones | Diário de missões |
| `hub_no_quests` | No active quests | Keine aktiven Aufgaben | Aucune quête en cours | No hay misiones activas | Nenhuma missão ativa |
| `hub_no_quests_body` | New quests appear here as the story goes on. | Neue Aufgaben erscheinen hier im Lauf der Geschichte. | De nouvelles quêtes apparaissent ici au fil de l’histoire. | Las misiones nuevas aparecen aquí a medida que avanza la historia. | Novas missões aparecem aqui conforme a história avança. |
| `hub_tip` | Mini Tsuki’s tip | Mini-Tsukis Tipp | L’astuce de Mini Tsuki | El consejo de Mini Tsuki | A dica da Mini Tsuki |
| `hub_tip_body` | Your inventory, quests, collectibles and character notes are all in here. Come back when you’ve had a look! | Inventar, Aufgaben, Sammelstücke und Notizen zu den Figuren: Hier ist alles drin. Komm zurück, wenn du dich umgesehen hast! | Inventaire, quêtes, trouvailles et notes sur les personnages : tout est ici. Reviens quand tu auras jeté un œil ! | Tu inventario, tus misiones, tus coleccionables y las notas de los personajes están aquí. ¡Vuelve cuando hayas echado un vistazo! | Seu inventário, missões, colecionáveis e notas dos personagens estão todos aqui. Volte depois de dar uma olhada! |
| `hub_active` | Active ({count}) | Aktiv ({count}) | En cours ({count}) | Activas ({count}) | Ativas ({count}) |
| `hub_completed` | Completed ({count}) | Erledigt ({count}) | Terminées ({count}) | Completadas ({count}) | Concluídas ({count}) |
| `hub_main` | Main story ({count}) | Haupthandlung ({count}) | Histoire ({count}) | Historia ({count}) | História ({count}) |
| `hub_side` | Side quests ({count}) | Nebenaufgaben ({count}) | Annexes ({count}) | Secundarias ({count}) | Secundárias ({count}) |
| `hub_none_active` | No active quests | Keine aktiven Aufgaben | Aucune quête en cours | No hay misiones activas | Nenhuma missão ativa |
| `hub_none_completed` | No completed quests yet | Noch keine erledigten Aufgaben | Aucune quête terminée pour l’instant | Aún no hay misiones completadas | Nenhuma missão concluída ainda |
| `hub_none_main` | No main story quests yet | Noch keine Aufgaben der Haupthandlung | Aucune quête d’histoire pour l’instant | Aún no hay misiones de la historia | Nenhuma missão da história ainda |
| `hub_none_side` | No side quests yet | Noch keine Nebenaufgaben | Aucune quête annexe pour l’instant | Aún no hay misiones secundarias | Nenhuma missão secundária ainda |
| `hub_kind_story` | Main story | Haupthandlung | Histoire principale | Historia principal | História principal |
| `hub_kind_collection` | Collection quest | Sammelaufgabe | Quête de collection | Misión de colección | Missão de coleção |
| `hub_kind_side` | Side quest | Nebenaufgabe | Quête annexe | Misión secundaria | Missão secundária |
| `hub_objective` | Objective | Ziel | Objectif | Objetivo | Objetivo |
| `hub_giver` | Given by {name} | Von {name} | Confiée par {name} | Encargo de {name} | Dada por {name} |
| `hub_done` | Completed | Erledigt | Terminée | Completada | Concluída |
| `hub_progress` | {count} of {total} | {count} von {total} | {count} sur {total} | {count} de {total} | {count} de {total} |

## Inventory

| Key | English | German | French | Spanish | Portuguese |
|---|---|---|---|---|---|
| `hub_items` | Items carried | Getragene Dinge | Objets portés | Objetos que llevas | Itens carregados |
| `hub_bag` | Belongings | Ihre Sachen | Vos affaires | Tus pertenencias | Seus pertences |
| `hub_clothes` | Clothing | Kleidung | Vêtements | Ropa | Roupas |
| `hub_fish` | Fish | Fische | Poissons | Peces | Peixes |
| `hub_other` | Other | Anderes | Divers | Otros | Outros |
| `hub_empty` | Empty | Leer | Vide | Vacío | Vazio |
| `hub_none_items` | Nothing here yet | Noch nichts da | Rien pour l’instant | Aún no hay nada | Nada aqui ainda |
| `hub_none_items_body` | Things you pick up in the story appear here. | Was Sie in der Geschichte mitnehmen, erscheint hier. | Ce que vous ramassez dans l’histoire apparaît ici. | Aquí aparece lo que recoges en la historia. | O que você pega na história aparece aqui. |
| `hub_quantity` | Quantity: {count} | Anzahl: {count} | Quantité : {count} | Cantidad: {count} | Quantidade: {count} |
| `hub_slots` | Open slots | Freigeschaltete Fächer | Emplacements ouverts | Espacios disponibles | Espaços liberados |
| `hub_stack` | Most per slot | Höchstens pro Fach | Maximum par emplacement | Máximo por espacio | Máximo por espaço |

## Map

| Key | English | German | French | Spanish | Portuguese |
|---|---|---|---|---|---|
| `hub_map` | Map | Karte | Carte | Mapa | Mapa |
| `hub_open_map` | Open map | Karte öffnen | Ouvrir la carte | Abrir el mapa | Abrir o mapa |
| `hub_view_map` | View map | Karte ansehen | Voir la carte | Ver el mapa | Ver o mapa |
| `hub_house` | Kuzunoha house | Haus Kuzunoha | Maison Kuzunoha | Casa Kuzunoha | Casa Kuzunoha |
| `hub_town` | Midgard | Midgard | Midgard | Midgard | Midgard |
| `hub_rooms` | Rooms | Zimmer | Pièces | Habitaciones | Cômodos |
| `hub_places` | Places | Orte | Lieux | Lugares | Lugares |
| `hub_home` | Home | Zuhause | Maison | Casa | Casa |
| `hub_school` | School | Schule | École | Escuela | Escola |
| `hub_here` | Current location | Sie sind hier | Vous êtes ici | Estás aquí | Você está aqui |
| `hub_open` | Open | Geöffnet | Ouvert | Abierto | Aberto |
| `hub_closed` | Closed now | Gerade geschlossen | Fermé pour l’instant | Cerrado ahora | Fechado agora |
| `hub_locked` | Not unlocked yet | Noch nicht freigeschaltet | Pas encore accessible | Aún no disponible | Ainda não liberado |
| `hub_minutes` | Open, {count} min away | Geöffnet, {count} Min. entfernt | Ouvert, à {count} min | Abierto, a {count} min | Aberto, a {count} min |
| `hub_day1` | From Day 2 on, you choose where to go. | Ab Tag 2 entscheiden Sie selbst, wohin Sie gehen. | À partir du jour 2, vous choisissez où aller. | Desde el día 2, tú eliges adónde ir. | A partir do dia 2, você escolhe aonde ir. |

## Collectibles and Characters

| Key | English | German | French | Spanish | Portuguese |
|---|---|---|---|---|---|
| `coll_line_plushies` | Hidden plushies scattered through the story. | Versteckte Plüschtiere, überall in der Geschichte. | Des peluches cachées tout au long de l’histoire. | Peluches escondidos a lo largo de la historia. | Pelúcias escondidas ao longo da história. |
| `coll_line_picture_frames` | Secret picture frames tied to exploration. | Geheime Bilderrahmen, die man beim Erkunden findet. | Des cadres secrets à découvrir en explorant. | Marcos secretos que se encuentran al explorar. | Porta-retratos secretos encontrados ao explorar. |
| `coll_line_foxfire_paw_prints` | These appear at night. | Sie erscheinen nachts. | Elles apparaissent la nuit. | Aparecen de noche. | Aparecem à noite. |
| `coll_line_dream_fragments` | Pieces of lost dreams from Ellrijord scattered around Midgard. | Splitter verlorener Träume aus Ellrijord, verstreut in Midgard. | Des éclats de rêves perdus d’Ellrijord, dispersés dans Midgard. | Trozos de sueños perdidos de Ellrijord, repartidos por Midgard. | Pedaços de sonhos perdidos de Ellrijord espalhados por Midgard. |
| `ch_lore` | Lore | Hintergrund | Univers | Trasfondo | Contexto |
| `ch_relationships` | Relationships | Beziehungen | Relations | Relaciones | Relações |
| `ch_routine` | Routine | Tagesablauf | Habitudes | Rutina | Rotina |
| `ch_story` | Storyline | Handlung | Intrigue | Trama | Enredo |
| `ch_spots` | Favourite spots | Lieblingsorte | Lieux préférés | Lugares favoritos | Lugares favoritos |
| `ch_notes` | Route notes | Notizen zur Route | Notes sur la route | Notas de la ruta | Notas da rota |
| `ch_affinity` | Affinity: {name} | Affinität: {name} | Affinité : {name} | Afinidad: {name} | Afinidade: {name} |
| `ch_you` | You | Ihre Figur | Vous | Tú | Você |
