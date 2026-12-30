# Stage 4: texts for the translation review (M4)

173 new texts, in game/lang/. English is the original. German uses "Sie", French "vous", Spanish "tú", Portuguese "você". Gaps such as `{place}` are filled by the game.
A native speaker has not read them yet. Fish and rods keep the names the game gives them, and so do the words about each fish and what Tsuki says during Memory.

Changed: `tm_title`, the heading of the town map. It is now "Midgard — Town Map" wherever the map appears: "Midgard — Stadtkarte", "Midgard — Carte de la ville", "Midgard — Mapa del pueblo", "Midgard — Mapa da cidade". `hub_town` is gone; the Player Hub uses the same heading.

The `fs_l_` texts are the lesson of Mini Tsuki. They address the player ("Sie", "vous"), like the other instructions.

## The list of games, and shared buttons

| Key | English | German | French | Spanish | Portuguese |
|---|---|---|---|---|---|
| `mg_save` | Save | Speichern | Sauvegarder | Guardar | Salvar |
| `mg_play` | Play | Spielen | Jouer | Jugar | Jogar |
| `mg_memory` | Tsuki’s Memory Challenge | Tsukis Memory-Herausforderung | Le défi de mémoire de Tsuki | El reto de memoria de Tsuki | O desafio da memória da Tsuki |
| `mg_memory_body` | Match cards and beat your score. | Finden Sie Kartenpaare und schlagen Sie Ihre Bestleistung. | Associez les cartes et battez votre score. | Empareja las cartas y supera tu marca. | Combine as cartas e supere sua pontuação. |
| `mg_memory_state` | {count} of {total} challenges completed | {count} von {total} Stufen geschafft | {count} défis réussis sur {total} | {count} de {total} retos completados | {count} de {total} desafios concluídos |
| `mg_fishing` | Fishing | Angeln | Pêche | Pesca | Pesca |
| `mg_fishing_body` | Spend a quiet moment by the water. | Verbringen Sie einen ruhigen Moment am Wasser. | Passez un moment paisible au bord de l’eau. | Pasa un rato tranquilo junto al agua. | Passe um momento tranquilo à beira da água. |
| `mg_fishing_state` | {count} of {total} species discovered | {count} von {total} Arten entdeckt | {count} espèces découvertes sur {total} | {count} de {total} especies descubiertas | {count} de {total} espécies descobertas |

## Tsuki's Memory Challenge

| Key | English | German | French | Spanish | Portuguese |
|---|---|---|---|---|---|
| `mm_choose` | Choose your challenge | Wählen Sie eine Stufe | Choisissez votre défi | Elige tu reto | Escolha seu desafio |
| `mm_easy` | Easy | Leicht | Facile | Fácil | Fácil |
| `mm_normal` | Normal | Normal | Normal | Normal | Normal |
| `mm_hard` | Hard | Schwer | Difficile | Difícil | Difícil |
| `mm_expert` | Expert | Experte | Expert | Experto | Especialista |
| `mm_tsuki` | Tsuki’s Challenge | Tsukis Prüfung | Le défi de Tsuki | El reto de Tsuki | O desafio da Tsuki |
| `mm_pairs` | {count} pairs | {count} Paare | {count} paires | {count} parejas | {count} pares |
| `mm_more` | Bigger challenges will open when more plushies arrive. | Größere Stufen öffnen sich, wenn mehr Plüschtiere da sind. | De plus grands défis s’ouvriront quand d’autres peluches arriveront. | Se abrirán retos mayores cuando lleguen más peluches. | Desafios maiores vão abrir quando chegarem mais pelúcias. |
| `mm_deck` | Tsuki’s plushies | Tsukis Plüschtiere | Les peluches de Tsuki | Los peluches de Tsuki | As pelúcias da Tsuki |
| `mm_hint` | Find each pair. Keep an eye on your moves. Have fun! | Finden Sie jedes Paar. Achten Sie auf Ihre Züge. Viel Spaß! | Trouvez chaque paire. Surveillez vos coups. Amusez-vous ! | Encuentra cada pareja. Vigila tus jugadas. ¡Diviértete! | Encontre cada par. Fique de olho nas jogadas. Divirta-se! |
| `mm_restart` | Restart | Neu starten | Recommencer | Reiniciar | Reiniciar |
| `mm_leave` | Exit | Beenden | Quitter | Salir | Sair |
| `mm_help` | Instructions | Anleitung | Règles | Instrucciones | Instruções |
| `mm_moves` | Moves | Züge | Coups | Jugadas | Jogadas |
| `mm_time` | Time | Zeit | Temps | Tiempo | Tempo |
| `mm_matched` | Matched pairs | Gefundene Paare | Paires trouvées | Parejas encontradas | Pares encontrados |
| `mm_best` | Personal best | Bestleistung | Record personnel | Mejor marca | Melhor marca |
| `mm_best_value` | {moves} moves · {time} | {moves} Züge · {time} | {moves} coups · {time} | {moves} jugadas · {time} | {moves} jogadas · {time} |
| `mm_best_none` | Set your first best | Noch keine | À établir | Aún no hay | Ainda não há |
| `mm_line` | Find two matching plushies. Each pair of flips is one move. | Finden Sie zwei gleiche Plüschtiere. Zwei aufgedeckte Karten sind ein Zug. | Trouvez deux peluches identiques. Deux cartes retournées comptent pour un coup. | Encuentra dos peluches iguales. Dar la vuelta a dos cartas es una jugada. | Encontre duas pelúcias iguais. Virar duas cartas conta como uma jogada. |
| `mm_card_down` | Card {number}, face down | Karte {number}, verdeckt | Carte {number}, face cachée | Carta {number}, boca abajo | Carta {number}, virada para baixo |
| `mm_card_up` | Card {number}: {name} | Karte {number}: {name} | Carte {number} : {name} | Carta {number}: {name} | Carta {number}: {name} |
| `mm_card_matched` | Card {number}: {name}, pair found | Karte {number}: {name}, Paar gefunden | Carte {number} : {name}, paire trouvée | Carta {number}: {name}, pareja encontrada | Carta {number}: {name}, par encontrado |
| `mm_done` | Every plushie has found a friend! | Jedes Plüschtier hat seinen Freund gefunden! | Chaque peluche a retrouvé son amie ! | ¡Todos los peluches han encontrado a su amigo! | Todas as pelúcias encontraram uma amiga! |
| `mm_new_best` | New best | Neue Bestleistung | Nouveau record | Nueva mejor marca | Nova melhor marca |
| `mm_again` | Play again | Noch einmal | Rejouer | Jugar otra vez | Jogar de novo |
| `mm_finish` | Finish | Fertig | Terminer | Terminar | Concluir |
| `mm_rules` | How to play | So wird gespielt | Comment jouer | Cómo se juega | Como jogar |
| `mm_rules_body` | Find a friend for every plushie | Finden Sie für jedes Plüschtier seinen Freund | Trouvez une amie à chaque peluche | Encuentra un amigo para cada peluche | Encontre uma amiga para cada pelúcia |
| `mm_r_pair` | A pair | Ein Paar | Une paire | Una pareja | Um par |
| `mm_r_pair_body` | Turn over two cards. If they match, they stay face up. | Decken Sie zwei Karten auf. Passen sie zusammen, bleiben sie offen. | Retournez deux cartes. Si elles sont identiques, elles restent visibles. | Da la vuelta a dos cartas. Si son iguales, se quedan boca arriba. | Vire duas cartas. Se forem iguais, elas ficam viradas para cima. |
| `mm_r_miss` | Not a pair | Kein Paar | Pas une paire | No es pareja | Não é um par |
| `mm_r_miss_body` | If they don’t match, remember them before they turn back. | Passen sie nicht, merken Sie sie sich, bevor sie sich wieder umdrehen. | Sinon, mémorisez-les avant qu’elles ne se retournent. | Si no lo son, recuérdalas antes de que se den la vuelta. | Se não forem, memorize-as antes que virem de volta. |
| `mm_r_moves_body` | Each pair of flips counts as one move. Match every pair to finish. | Zwei aufgedeckte Karten zählen als ein Zug. Finden Sie alle Paare. | Deux cartes retournées comptent pour un coup. Trouvez toutes les paires pour finir. | Dar la vuelta a dos cartas es una jugada. Encuentra todas las parejas para terminar. | Virar duas cartas conta como uma jogada. Encontre todos os pares para terminar. |
| `mm_r_best_body` | Your personal best is the fewest moves; time breaks a tie. | Es zählen die wenigsten Züge, bei Gleichstand die Zeit. | Votre record est le plus petit nombre de coups ; le temps départage les égalités. | Tu mejor marca es la de menos jugadas; el tiempo desempata. | Sua melhor marca é a de menos jogadas; o tempo desempata. |
| `mm_r_time_body` | The timer pauses while instructions, save or pause menus are open. | Die Uhr steht, solange Anleitung, Speicher- oder Pausenmenü offen sind. | Le chrono s’arrête pendant les règles, la sauvegarde et le menu pause. | El reloj se detiene con las instrucciones, el guardado o el menú de pausa abiertos. | O relógio para enquanto as instruções, o salvamento ou o menu de pausa estão abertos. |
| `mm_r_save` | Saving | Speichern | Sauvegarde | Guardado | Salvamento |
| `mm_r_save_body` | You can save and resume your board later. | Sie können speichern und Ihr Spielfeld später fortsetzen. | Vous pouvez sauvegarder et reprendre votre plateau plus tard. | Puedes guardar y seguir con tu tablero más tarde. | Você pode salvar e continuar seu tabuleiro depois. |
| `mm_to_cards` | Back to the cards | Zurück zu den Karten | Retour aux cartes | Volver a las cartas | Voltar às cartas |
| `mm_new_title` | Start a new round? | Neue Runde beginnen? | Commencer une nouvelle partie ? | ¿Empezar otra ronda? | Começar uma nova rodada? |
| `mm_new_body` | Your current board will be shuffled and your counters reset. | Ihr Spielfeld wird neu gemischt, und die Zähler beginnen bei null. | Votre plateau sera mélangé et vos compteurs remis à zéro. | Se barajará tu tablero actual y los contadores volverán a cero. | Seu tabuleiro atual será embaralhado e os contadores voltarão a zero. |
| `mm_keep` | Keep playing | Weiterspielen | Continuer | Seguir jugando | Continuar jogando |
| `mm_card1` | Cat | Katze | Chat | Gato | Gato |
| `mm_card2` | Fox | Fuchs | Renard | Zorro | Raposa |
| `mm_card3` | Bunny | Hase | Lapin | Conejito | Coelhinho |
| `mm_card4` | Teddy | Teddy | Ourson | Osito | Ursinho |
| `mm_card5` | Panda | Panda | Panda | Panda | Panda |
| `mm_card6` | Red Panda | Roter Panda | Panda roux | Panda rojo | Panda-vermelho |
| `mm_card7` | Raccoon | Waschbär | Raton laveur | Mapache | Guaxinim |
| `mm_card8` | Penguin | Pinguin | Pingouin | Pingüino | Pinguim |
| `mm_card9` | Owl | Eule | Chouette | Búho | Coruja |
| `mm_card10` | Fawn | Rehkitz | Faon | Cervatillo | Cervinho |
| `mm_card11` | Duck | Ente | Canard | Pato | Pato |
| `mm_card12` | Shiba | Shiba | Shiba | Shiba | Shiba |
| `mm_card13` | Dragon | Drache | Dragon | Dragón | Dragão |
| `mm_card14` | Lamb | Lamm | Agneau | Cordero | Cordeiro |
| `mm_card15` | Koala | Koala | Koala | Koala | Coala |

## Fishing

| Key | English | German | French | Spanish | Portuguese |
|---|---|---|---|---|---|
| `fs_intro` | Beneath the waterfall, a quieter kind of adventure. | Unter dem Wasserfall wartet ein ruhigeres Abenteuer. | Sous la cascade, une aventure plus paisible. | Bajo la cascada, una aventura más tranquila. | Sob a cachoeira, uma aventura mais tranquila. |
| `fs_day` | Day | Tag | Jour | Día | Dia |
| `fs_twilight` | Twilight | Dämmerung | Crépuscule | Atardecer | Crepúsculo |
| `fs_night` | Night | Nacht | Nuit | Noche | Noite |
| `fs_special` | Special | Besondere Umstände | Occasion spéciale | Ocasión especial | Ocasião especial |
| `fs_at_day` | Day at the lake | Tag am See | Il fait jour au lac | Es de día en el lago | É dia no lago |
| `fs_at_twilight` | Twilight at the lake | Dämmerung am See | Crépuscule au lac | Atardece en el lago | Crepúsculo no lago |
| `fs_at_night` | Night at the lake | Nacht am See | Il fait nuit au lac | Es de noche en el lago | É noite no lago |
| `fs_goal` | {fish} fish, {bait} bait lives, up to ×5 score | {fish} Fische, {bait} Köderleben, bis zu ×5 Punkte | {fish} poissons, {bait} appâts, score jusqu’à ×5 | {fish} peces, {bait} cebos, puntuación hasta ×5 | {fish} peixes, {bait} iscas, pontuação até ×5 |
| `fs_best` | Personal best: {score} | Bestleistung: {score} | Record personnel : {score} | Mejor marca: {score} | Melhor marca: {score} |
| `fs_species` | Species discovered: {count} / {total} | Entdeckte Arten: {count} / {total} | Espèces découvertes : {count} / {total} | Especies descubiertas: {count} / {total} | Espécies descobertas: {count} / {total} |
| `fs_bag` | Catches go to your inventory. If it fills up, the lake keeps the rest safe until you collect them here. | Ihr Fang kommt ins Inventar. Ist es voll, bewahrt der See den Rest auf, bis Sie ihn hier abholen. | Vos prises vont dans l’inventaire. S’il est plein, le lac garde le reste jusqu’à ce que vous veniez le chercher ici. | Las capturas van a tu inventario. Si se llena, el lago guarda el resto hasta que lo recojas aquí. | Os peixes vão para o seu inventário. Se ele encher, o lago guarda o resto até você buscar aqui. |
| `fs_collect` | Collect stored fish ({count}) | Aufbewahrte Fische abholen ({count}) | Récupérer les poissons gardés ({count}) | Recoger los peces guardados ({count}) | Buscar os peixes guardados ({count}) |
| `fs_collected` | Added to your inventory: {count}. | Ins Inventar gelegt: {count}. | Ajoutés à l’inventaire : {count}. | Añadidos a tu inventario: {count}. | Adicionados ao inventário: {count}. |
| `fs_full` | Your inventory is full. Still safe at the lake: {count}. | Ihr Inventar ist voll. Noch sicher am See: {count}. | Votre inventaire est plein. Toujours gardés au lac : {count}. | Tu inventario está lleno. A salvo en el lago: {count}. | Seu inventário está cheio. Ainda guardados no lago: {count}. |
| `fs_rods` | Choose your rod | Wählen Sie eine Angel | Choisissez votre canne | Elige tu caña | Escolha sua vara |
| `fs_rod_later` | Not available yet | Noch nicht verfügbar | Pas encore disponible | Aún no disponible | Ainda não disponível |
| `fs_rod_wooden` | A simple, trusty companion. | Einfach und zuverlässig. | Simple et fidèle. | Sencilla y fiable. | Simples e confiável. |
| `fs_rod_reinforced` | 35% chance to resist a harmful collision. | 35 % Chance, einen schädlichen Zusammenstoß abzuwehren. | 35 % de chances de résister à un choc. | 35 % de probabilidad de resistir un choque. | 35% de chance de resistir a uma colisão. |
| `fs_rod_silverstream` | Moves the hook 25% faster. | Bewegt den Haken 25 % schneller. | Déplace l’hameçon 25 % plus vite. | Mueve el anzuelo un 25 % más rápido. | Move o anzol 25% mais rápido. |
| `fs_rod_moonlight` | Doubles rare fish weights at night. | Seltene Fische kommen nachts doppelt so oft. | La nuit, les poissons rares viennent deux fois plus. | De noche, los peces raros aparecen el doble. | À noite, peixes raros aparecem em dobro. |
| `fs_rod_foxfire` | Doubles magical fish weights. | Magische Fische kommen doppelt so oft. | Les poissons magiques viennent deux fois plus. | Los peces mágicos aparecen el doble. | Peixes mágicos aparecem em dobro. |
| `fs_rod_yggdrasil` | An ancient gift: speed, protection and rarer waters. | Ein uraltes Geschenk: Tempo, Schutz und seltenere Fische. | Un don ancien : vitesse, protection et poissons plus rares. | Un regalo ancestral: rapidez, protección y peces más raros. | Um presente antigo: rapidez, proteção e peixes mais raros. |
| `fs_cast` | Cast a line | Angel auswerfen | Lancer la ligne | Lanzar el sedal | Lançar a linha |
| `fs_journal` | Lakekeeper’s Journal | Tagebuch der Seehüter | Carnet du gardien du lac | Diario del guardián del lago | Diário do guardião do lago |
| `fs_return` | Return | Zurück | Retour | Volver | Voltar |
| `fs_lesson` | Mini Tsuki’s lakeside lesson | Mini-Tsukis Stunde am See | La leçon de Mini Tsuki au bord du lac | La lección de Mini Tsuki junto al lago | A lição da Mini Tsuki à beira do lago |
| `fs_lesson_body` | A little patience. A little wonder. | Ein wenig Geduld. Ein wenig Staunen. | Un peu de patience. Un peu d’émerveillement. | Un poco de paciencia. Un poco de asombro. | Um pouco de paciência. Um pouco de encanto. |
| `fs_l_hook` | Move the hook | Den Haken bewegen | Déplacer l’hameçon | Mover el anzuelo | Mover o anzol |
| `fs_l_hook_body` | Down lowers the hook, up reels it in. Use the mouse, the Up and Down keys, or the left stick or directional buttons of a controller. | Nach unten senkt den Haken, nach oben holt ihn ein: mit der Maus, den Tasten Hoch und Runter oder am Controller mit dem linken Stick oder den Richtungstasten. | Vers le bas, l’hameçon descend ; vers le haut, il remonte. Avec la souris, les touches Haut et Bas, ou le stick gauche ou les touches directionnelles de la manette. | Hacia abajo baja el anzuelo, hacia arriba lo recoge. Usa el ratón, las teclas Arriba y Abajo, o el stick izquierdo o la cruceta del mando. | Para baixo desce o anzol, para cima recolhe. Use o mouse, as teclas Cima e Baixo, ou o analógico esquerdo ou o direcional do controle. |
| `fs_l_land` | Land a fish | Einen Fisch an Land holen | Ramener un poisson | Sacar un pez | Pegar um peixe |
| `fs_l_land_body` | Meet a fish with the bait, then lift it above the waterline. You can carry one fish at a time. Landing a fish keeps your bait! | Berühren Sie einen Fisch mit dem Köder und heben Sie ihn über die Wasserlinie. Es passt immer nur ein Fisch an den Haken. Der Köder bleibt Ihnen dabei erhalten! | Touchez un poisson avec l’appât, puis sortez-le de l’eau. Un seul poisson à la fois. Vous gardez alors votre appât ! | Toca un pez con el cebo y súbelo por encima del agua. Solo puedes llevar uno a la vez. ¡Al sacarlo conservas el cebo! | Encoste a isca em um peixe e levante-o acima da água. Só dá para levar um por vez. Ao pegá-lo, você mantém a isca! |
| `fs_l_goal` | Bait and score | Köder und Punkte | Appâts et score | Cebo y puntuación | Isca e pontuação |
| `fs_l_goal_body` | Start with three bait lives. Catch 30 fish, build a streak for up to ×5 score, and scoop up spare bait. | Sie beginnen mit drei Köderleben. Fangen Sie 30 Fische, bauen Sie eine Serie für bis zu ×5 Punkte auf und sammeln Sie Ersatzköder ein. | Vous commencez avec trois appâts. Attrapez 30 poissons, enchaînez une série jusqu’à ×5 et ramassez les appâts qui passent. | Empiezas con tres cebos. Pesca 30 peces, encadena una racha de hasta ×5 y recoge el cebo de repuesto. | Você começa com três iscas. Pegue 30 peixes, faça uma sequência de até ×5 e recolha iscas extras. |
| `fs_l_hazards` | Hazards | Gefahren | Dangers | Peligros | Perigos |
| `fs_l_hazards_body` | They arrive gradually. Boots and pike steal your catch. Crabs and eels cost bait. Branches and weeds slow the line. At night, wisps can reverse your controls. | Sie kommen nach und nach. Stiefel und Hechte stehlen Ihren Fang. Krabben und Aale kosten Köder. Äste und Pflanzen bremsen die Schnur. Nachts können Irrlichter die Steuerung umkehren. | Ils arrivent peu à peu. Bottes et brochets volent votre prise. Crabes et anguilles coûtent un appât. Branches et algues ralentissent la ligne. La nuit, les feux follets peuvent inverser les commandes. | Llegan poco a poco. Botas y lucios te quitan la captura. Cangrejos y anguilas cuestan cebo. Ramas y algas frenan el sedal. De noche, los fuegos fatuos pueden invertir los controles. | Eles chegam aos poucos. Botas e lúcios roubam o peixe. Caranguejos e enguias custam isca. Galhos e algas freiam a linha. À noite, fogos-fátuos podem inverter os controles. |
| `fs_l_secret` | A secret of the night | Ein Geheimnis der Nacht | Un secret de la nuit | Un secreto de la noche | Um segredo da noite |
| `fs_l_secret_body` | If the deep stirs, keep a Moonfin on your hook and offer it below. Ordinary bait will not tempt the guardian. | Wenn sich die Tiefe regt, behalten Sie einen Moonfin am Haken und bieten Sie ihn unten an. Gewöhnlicher Köder lockt den Wächter nicht. | Si les profondeurs s’agitent, gardez un Moonfin à l’hameçon et offrez-le en bas. Un appât ordinaire ne tentera pas le gardien. | Si las profundidades se agitan, mantén un Moonfin en el anzuelo y ofrécelo abajo. El cebo normal no tienta al guardián. | Se as profundezas se agitarem, mantenha um Moonfin no anzol e ofereça-o lá embaixo. Isca comum não atrai o guardião. |
| `fs_l_pause` | Taking a break | Eine Pause machen | Faire une pause | Hacer una pausa | Fazer uma pausa |
| `fs_l_pause_body` | Esc, Space or a controller’s Start button pauses. Fish you landed are kept when you return early; starting again discards this session. | Esc, Leertaste oder die Start-Taste am Controller pausiert. An Land geholte Fische bleiben, wenn Sie früher gehen; ein Neubeginn verwirft diese Runde. | Échap, Espace ou la touche Start de la manette met en pause. Les poissons ramenés sont gardés si vous partez plus tôt ; recommencer efface cette partie. | Esc, Espacio o el botón Start del mando pausan. Si vuelves antes conservas los peces que sacaste; empezar de nuevo descarta esta sesión. | Esc, Espaço ou o botão Start do controle pausa. Se você voltar mais cedo, os peixes que pegou são seus; recomeçar descarta esta sessão. |
| `fs_l_go` | Let’s cast! | Los geht’s! | On y va ! | ¡A pescar! | Vamos pescar! |
| `fs_catch` | Catch | Fang | Prises | Capturas | Peixes |
| `fs_bait` | Bait | Köder | Appâts | Cebo | Iscas |
| `fs_score` | Score | Punkte | Score | Puntos | Pontos |
| `fs_streak` | Streak | Serie | Série | Racha | Sequência |
| `fs_pause` | Pause | Pause | Pause | Pausa | Pausa |
| `fs_help` | Help | Hilfe | Aide | Ayuda | Ajuda |
| `fs_hint` | Move down to lower the hook. Lift your catch above the water. | Nach unten senkt den Haken. Heben Sie Ihren Fang über das Wasser. | Descendez pour baisser l’hameçon. Sortez votre prise de l’eau. | Baja para hundir el anzuelo. Saca tu captura por encima del agua. | Desça para baixar o anzol. Levante o peixe acima da água. |
| `fs_listening` | The deep is listening · {count} s | Die Tiefe lauscht · {count} s | Les profondeurs écoutent · {count} s | Las profundidades escuchan · {count} s | As profundezas escutam · {count} s |
| `fs_reversed` | Reversed | Umgekehrt | Inversé | Invertido | Invertido |
| `fs_snagged` | Snagged | Verhakt | Accroché | Enganchado | Preso |
| `fs_slowed` | Slowed | Gebremst | Ralenti | Frenado | Lento |
| `fs_n_firm` | Your rod held firm! | Ihre Angel hat gehalten! | Votre canne a tenu bon ! | ¡Tu caña ha aguantado! | Sua vara aguentou firme! |
| `fs_n_bait` | {name}! One bait lost. | {name}! Ein Köder verloren. | {name} ! Un appât perdu. | ¡{name}! Pierdes un cebo. | {name}! Uma isca perdida. |
| `fs_n_fish` | {name}! Your fish slipped away. | {name}! Ihr Fisch ist entwischt. | {name} ! Votre poisson s’est échappé. | ¡{name}! Se te ha escapado el pez. | {name}! Seu peixe escapou. |
| `fs_n_snag` | The branch snagged your line! | Der Ast hat Ihre Schnur erwischt! | La branche a accroché votre ligne ! | ¡La rama ha enganchado tu sedal! | O galho prendeu sua linha! |
| `fs_n_weeds` | Tangled in weeds. Keep reeling! | In Pflanzen verheddert. Weiterkurbeln! | Pris dans les algues. Continuez ! | Enredado en algas. ¡Sigue recogiendo! | Preso nas algas. Continue puxando! |
| `fs_n_void` | Void magic! Controls reversed for four seconds. | Magie der Leere! Vier Sekunden lang ist die Steuerung umgekehrt. | Magie du Néant ! Commandes inversées pendant quatre secondes. | ¡Magia del Vacío! Controles invertidos durante cuatro segundos. | Magia do Vazio! Controles invertidos por quatro segundos. |
| `fs_n_stirs` | The deep water stirs… Keep a Moonfin on your hook. | Das tiefe Wasser regt sich … Behalten Sie einen Moonfin am Haken. | Les eaux profondes s’agitent… Gardez un Moonfin à l’hameçon. | Las aguas profundas se agitan… Mantén un Moonfin en el anzuelo. | As águas profundas se agitam… Mantenha um Moonfin no anzol. |
| `fs_n_offer` | Offer a hooked Moonfin to the guardian of the deep. | Bieten Sie dem Wächter der Tiefe einen Moonfin am Haken an. | Offrez un Moonfin au gardien des profondeurs. | Ofrece un Moonfin al guardián de las profundidades. | Ofereça um Moonfin ao guardião das profundezas. |
| `fs_n_gone` | The guardian slips back into the deep. | Der Wächter gleitet zurück in die Tiefe. | Le gardien retourne dans les profondeurs. | El guardián vuelve a las profundidades. | O guardião volta às profundezas. |
| `fs_n_took` | The Leviathan took the Moonfin! Reel it above the water! | Der Leviathan hat den Moonfin genommen! Heben Sie ihn über das Wasser! | Le Léviathan a pris le Moonfin ! Sortez-le de l’eau ! | ¡El Leviatán ha mordido el Moonfin! ¡Súbelo por encima del agua! | O Leviatã pegou o Moonfin! Puxe-o acima da água! |
| `fs_n_tempt` | Ordinary bait cannot tempt the guardian. Find a Moonfin. | Gewöhnlicher Köder lockt den Wächter nicht. Suchen Sie einen Moonfin. | Un appât ordinaire ne tente pas le gardien. Trouvez un Moonfin. | El cebo normal no tienta al guardián. Busca un Moonfin. | Isca comum não atrai o guardião. Encontre um Moonfin. |
| `fs_n_hooked` | {name} hooked! Raise it above the water. | {name} am Haken! Heben Sie ihn über das Wasser. | {name} a mordu ! Sortez-le de l’eau. | ¡{name} ha picado! Súbelo por encima del agua. | {name} fisgado! Levante-o acima da água. |
| `fs_n_fresh` | Fresh bait! | Frischer Köder! | Un appât de plus ! | ¡Cebo fresco! | Isca nova! |
| `fs_h_boot` | Old boot | Alter Stiefel | Vieille botte | Bota vieja | Bota velha |
| `fs_h_pike` | Predatory pike | Raubhecht | Brochet vorace | Lucio voraz | Lúcio voraz |
| `fs_h_crab` | Crab | Krabbe | Crabe | Cangrejo | Caranguejo |
| `fs_h_eel` | Electric eel | Zitteraal | Anguille électrique | Anguila eléctrica | Enguia elétrica |
| `fs_paused` | A moment by the lake | Ein Moment am See | Un moment au bord du lac | Un momento junto al lago | Um momento à beira do lago |
| `fs_paused_body` | The water, the fish and all effects are resting. | Wasser, Fische und alle Effekte ruhen. | L’eau, les poissons et tous les effets se reposent. | El agua, los peces y todos los efectos descansan. | A água, os peixes e todos os efeitos descansam. |
| `fs_resume` | Resume fishing | Weiterangeln | Reprendre la pêche | Seguir pescando | Continuar pescando |
| `fs_start_again` | Start again | Neu beginnen | Recommencer | Empezar de nuevo | Recomeçar |
| `fs_to_shore` | Return to shore | Zurück ans Ufer | Revenir à la rive | Volver a la orilla | Voltar à margem |
| `fs_again_title` | A fresh cast? | Neu auswerfen? | Relancer la ligne ? | ¿Un nuevo lance? | Um novo arremesso? |
| `fs_again_body` | Restart with three bait lives. This session’s score and catches will be discarded. | Sie beginnen wieder mit drei Köderleben. Punkte und Fang dieser Runde werden verworfen. | Recommencez avec trois appâts. Le score et les prises de cette partie seront perdus. | Empiezas otra vez con tres cebos. Se descartarán los puntos y las capturas de esta sesión. | Recomece com três iscas. A pontuação e os peixes desta sessão serão descartados. |
| `fs_again_yes` | Restart session | Runde neu beginnen | Recommencer la partie | Reiniciar la sesión | Reiniciar a sessão |
| `fs_leave_title` | Return to shore? | Zurück ans Ufer? | Revenir à la rive ? | ¿Volver a la orilla? | Voltar à margem? |
| `fs_leave_body` | Keep the fish already landed and finish this session. A fish still on the hook will swim free. | Sie behalten die Fische an Land und beenden die Runde. Ein Fisch am Haken schwimmt davon. | Gardez les poissons déjà ramenés et terminez la partie. Un poisson encore à l’hameçon repartira. | Conservas los peces que ya sacaste y terminas la sesión. El pez que siga en el anzuelo se irá nadando. | Você fica com os peixes que já pegou e termina a sessão. Um peixe ainda no anzol vai nadar livre. |
| `fs_leave_yes` | Finish and keep catches | Beenden, Fang behalten | Terminer et garder les prises | Terminar y conservar los peces | Terminar e guardar os peixes |
| `fs_result` | A basket of stories | Ein Korb voller Geschichten | Un panier d’histoires | Una cesta de historias | Uma cesta de histórias |
| `fs_end_target` | Target reached! | Ziel erreicht! | Objectif atteint ! | ¡Objetivo cumplido! | Meta alcançada! |
| `fs_end_bait` | Out of bait. The lake will be here tomorrow. | Keine Köder mehr. Der See ist auch morgen noch da. | Plus d’appâts. Le lac sera encore là demain. | Te has quedado sin cebo. El lago seguirá aquí mañana. | Acabaram as iscas. O lago estará aqui amanhã. |
| `fs_end_shore` | Back on the shore. Your landed catches are safe. | Zurück am Ufer. Ihr Fang ist in Sicherheit. | De retour sur la rive. Vos prises sont à l’abri. | De vuelta en la orilla. Tus capturas están a salvo. | De volta à margem. Seus peixes estão a salvo. |
| `fs_points` | points | Punkte | points | puntos | pontos |
| `fs_landed` | Fish landed | Gefangene Fische | Poissons ramenés | Peces capturados | Peixes pegos |
| `fs_longest` | Longest streak | Längste Serie | Plus longue série | Racha más larga | Maior sequência |
| `fs_rare` | Rare, epic or legendary | Selten, episch oder legendär | Rares, épiques ou légendaires | Raros, épicos o legendarios | Raros, épicos ou lendários |
| `fs_added` | Added to inventory | Ins Inventar gelegt | Ajoutés à l’inventaire | Añadidos al inventario | Adicionados ao inventário |
| `fs_earlier` | Collected from earlier visits | Von früheren Besuchen abgeholt | Récupérés de visites passées | Recogidos de visitas anteriores | Buscados de visitas anteriores |
| `fs_stored` | Kept safe at the lake | Sicher am See verwahrt | Gardés au lac | A salvo en el lago | Guardados no lago |
| `fs_basket` | Your catch | Ihr Fang | Vos prises | Tus capturas | Seus peixes |
| `fs_new` | New | Neu | Nouveau | Nuevo | Novo |
| `fs_empty` | Every angler starts with a quiet cast. Try meeting a fish a little deeper next time. | Alle fangen einmal mit einem stillen Wurf an. Versuchen Sie es beim nächsten Mal etwas tiefer. | Toute pêche commence par un lancer tranquille. La prochaine fois, essayez un peu plus profond. | Toda pesca empieza con un lance tranquilo. La próxima vez, prueba un poco más hondo. | Toda pescaria começa com um arremesso tranquilo. Na próxima vez, tente um pouco mais fundo. |
| `fs_common` | Common | Gewöhnlich | Commun | Común | Comum |
| `fs_uncommon` | Uncommon | Ungewöhnlich | Peu commun | Poco común | Incomum |
| `fs_rare_one` | Rare | Selten | Rare | Raro | Raro |
| `fs_epic` | Epic | Episch | Épique | Épico | Épico |
| `fs_legendary` | Legendary | Legendär | Légendaire | Legendario | Lendário |
| `fs_j_title` | The Lakekeeper’s Journal | Das Tagebuch der Seehüter | Le carnet du gardien du lac | El diario del guardián del lago | O diário do guardião do lago |
| `fs_j_close` | Close journal | Tagebuch schließen | Fermer le carnet | Cerrar el diario | Fechar o diário |
| `fs_j_species` | Species of the lake | Arten des Sees | Espèces du lac | Especies del lago | Espécies do lago |
| `fs_j_none` | An unwritten page | Eine leere Seite | Une page blanche | Una página en blanco | Uma página em branco |
| `fs_j_none_body` | Land this fish to reveal its name, habits and story. | Fangen Sie diesen Fisch, um seinen Namen, seine Gewohnheiten und seine Geschichte zu erfahren. | Attrapez ce poisson pour découvrir son nom, ses habitudes et son histoire. | Captura este pez para descubrir su nombre, sus costumbres y su historia. | Pegue este peixe para descobrir seu nome, seus hábitos e sua história. |
| `fs_j_caught` | Total caught | Insgesamt gefangen | Total attrapé | Total capturado | Total de pegos |
| `fs_j_waters` | Waters | Gewässer | Eaux | Aguas | Águas |
| `fs_j_when` | Availability | Zeiten | Disponibilité | Disponibilidad | Disponibilidade |
| `fs_j_first` | First discovery | Zuerst entdeckt | Première découverte | Primer hallazgo | Primeira descoberta |
