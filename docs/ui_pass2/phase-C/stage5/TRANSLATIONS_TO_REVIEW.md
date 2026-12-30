# Stage 5: texts for the translation review (M4)

40 new and 1 changed texts in `game/lang/`, and 64 messages of Ren'Py itself in `game/lang/engine_text.rpy`. English is the original.
German uses "Sie", French "vous", Spanish "tú", Portuguese "você". Gaps such as `{button}` are filled by the game. **A native speaker has not read them yet.**

## Controller: disconnected, choosing one, calibration

| Key | English | German | French | Spanish | Portuguese |
|---|---|---|---|---|---|
| `cp_lost` | Controller disconnected | Controller getrennt | Manette déconnectée | Mando desconectado | Controle desconectado |
| `cp_lost_body` | The game is waiting for you. Connect it again, or carry on with the mouse and keyboard. | Das Spiel wartet auf Sie. Verbinden Sie den Controller wieder oder spielen Sie mit Maus und Tastatur weiter. | Le jeu vous attend. Reconnectez la manette, ou continuez avec la souris et le clavier. | El juego te espera. Vuelve a conectar el mando o sigue con el ratón y el teclado. | O jogo está esperando por você. Reconecte o controle ou continue com o mouse e o teclado. |
| `cp_again` | Controller connected again | Controller wieder verbunden | Manette reconnectée | Mando conectado de nuevo | Controle reconectado |
| `cp_again_body` | You can carry on where you stopped. | Sie können weitermachen, wo Sie aufgehört haben. | Vous pouvez reprendre là où vous en étiez. | Puedes seguir donde lo dejaste. | Você pode continuar de onde parou. |
| `cp_choose` | Choose a controller | Controller auswählen | Choisir une manette | Elige un mando | Escolha um controle |
| `cp_choose_body` | Which one would you like to set up? | Welchen möchten Sie einrichten? | Laquelle voulez-vous configurer ? | ¿Cuál quieres configurar? | Qual deles você quer configurar? |
| `cp_none` | No controller found | Kein Controller gefunden | Aucune manette trouvée | No se encontró ningún mando | Nenhum controle encontrado |
| `cp_none_body` | Connect a controller, then choose Calibrate again. | Verbinden Sie einen Controller und wählen Sie dann erneut „Kalibrieren“. | Connectez une manette, puis choisissez de nouveau « Calibrer ». | Conecta un mando y vuelve a elegir «Calibrar». | Conecte um controle e escolha “Calibrar” de novo. |
| `cp_step` | {name} · Step {number} of {total} | {name} · Schritt {number} von {total} | {name} · Étape {number} sur {total} | {name} · Paso {number} de {total} | {name} · Etapa {number} de {total} |
| `cp_face` | One of the four buttons on the right. The game shows it as: {button}. | Eine der vier Tasten rechts. Das Spiel zeigt sie als: {button}. | L’un des quatre boutons de droite. Le jeu l’affiche ainsi : {button}. | Uno de los cuatro botones de la derecha. El juego lo muestra como: {button}. | Um dos quatro botões da direita. O jogo o mostra como: {button}. |
| `cp_missing` | If your controller doesn’t have it, choose Skip. | Wenn Ihr Controller das nicht hat, wählen Sie „Überspringen“. | Si votre manette n’en a pas, choisissez « Passer ». | Si tu mando no lo tiene, elige «Omitir». | Se o seu controle não tiver, escolha “Pular”. |
| `cp_low` | Press the lower button | Drücken Sie die untere Taste | Appuyez sur le bouton du bas | Pulsa el botón de abajo | Pressione o botão de baixo |
| `cp_right` | Press the right button | Drücken Sie die rechte Taste | Appuyez sur le bouton de droite | Pulsa el botón de la derecha | Pressione o botão da direita |
| `cp_left` | Press the left button | Drücken Sie die linke Taste | Appuyez sur le bouton de gauche | Pulsa el botón de la izquierda | Pressione o botão da esquerda |
| `cp_high` | Press the upper button | Drücken Sie die obere Taste | Appuyez sur le bouton du haut | Pulsa el botón de arriba | Pressione o botão de cima |
| `cp_press` | Press: {button} | Drücken Sie: {button} | Appuyez sur : {button} | Pulsa: {button} | Pressione: {button} |
| `cp_dpup` | Press up on the directional buttons | Drücken Sie das Steuerkreuz nach oben | Appuyez vers le haut sur la croix directionnelle | Pulsa arriba en la cruceta | Pressione para cima no direcional |
| `cp_dpdown` | Press down on the directional buttons | Drücken Sie das Steuerkreuz nach unten | Appuyez vers le bas sur la croix directionnelle | Pulsa abajo en la cruceta | Pressione para baixo no direcional |
| `cp_dpleft` | Press left on the directional buttons | Drücken Sie das Steuerkreuz nach links | Appuyez vers la gauche sur la croix directionnelle | Pulsa a la izquierda en la cruceta | Pressione para a esquerda no direcional |
| `cp_dpright` | Press right on the directional buttons | Drücken Sie das Steuerkreuz nach rechts | Appuyez vers la droite sur la croix directionnelle | Pulsa a la derecha en la cruceta | Pressione para a direita no direcional |
| `cp_leftstick` | Press the left stick in | Drücken Sie den linken Stick hinein | Enfoncez le stick gauche | Pulsa el stick izquierdo hacia dentro | Pressione o analógico esquerdo para dentro |
| `cp_rightstick` | Press the right stick in | Drücken Sie den rechten Stick hinein | Enfoncez le stick droit | Pulsa el stick derecho hacia dentro | Pressione o analógico direito para dentro |
| `cp_leftx` | Move the left stick left or right | Bewegen Sie den linken Stick nach links oder rechts | Déplacez le stick gauche vers la gauche ou la droite | Mueve el stick izquierdo a la izquierda o a la derecha | Mova o analógico esquerdo para a esquerda ou a direita |
| `cp_lefty` | Move the left stick up or down | Bewegen Sie den linken Stick nach oben oder unten | Déplacez le stick gauche vers le haut ou le bas | Mueve el stick izquierdo hacia arriba o hacia abajo | Mova o analógico esquerdo para cima ou para baixo |
| `cp_rightx` | Move the right stick left or right | Bewegen Sie den rechten Stick nach links oder rechts | Déplacez le stick droit vers la gauche ou la droite | Mueve el stick derecho a la izquierda o a la derecha | Mova o analógico direito para a esquerda ou a direita |
| `cp_righty` | Move the right stick up or down | Bewegen Sie den rechten Stick nach oben oder unten | Déplacez le stick droit vers le haut ou le bas | Mueve el stick derecho hacia arriba o hacia abajo | Mova o analógico direito para cima ou para baixo |
| `cp_keys` | On the controller: {skip} skips, {back} goes back, {cancel} cancels. | Am Controller: {skip} überspringt, {back} geht zurück, {cancel} bricht ab. | Sur la manette : {skip} passe, {back} revient, {cancel} annule. | En el mando: {skip} omite, {back} vuelve, {cancel} cancela. | No controle: {skip} pula, {back} volta, {cancel} cancela. |
| `cp_skip` | Skip | Überspringen | Passer | Omitir | Pular |
| `cp_not_saved` | The controller setup couldn’t be saved: the game’s folder can’t be written to. | Die Controller-Einrichtung konnte nicht gespeichert werden: In den Ordner des Spiels kann nicht geschrieben werden. | La configuration de la manette n’a pas pu être enregistrée : le dossier du jeu est protégé en écriture. | No se pudo guardar la configuración del mando: no se puede escribir en la carpeta del juego. | Não foi possível salvar a configuração do controle: a pasta do jogo não permite gravação. |

## On-screen keyboard

| Key | English | German | French | Spanish | Portuguese |
|---|---|---|---|---|---|
| `kb_shift` | Shift | Groß | Maj | Mayús | Shift |
| `kb_space` | Space | Leer | Espace | Espacio | Espaço |
| `kb_delete` | Delete | Löschen | Effacer | Borrar | Apagar |
| `kb_done` | Done | Fertig | Terminé | Listo | Pronto |
| `kb_symbols` | Symbols | Zeichen | Symboles | Símbolos | Símbolos |
| `kb_letters` | Letters | Buchstaben | Lettres | Letras | Letras |
| `kb_left` | Move left in the text | Im Text nach links | Aller à gauche dans le texte | Ir a la izquierda en el texto | Ir para a esquerda no texto |
| `kb_right` | Move right in the text | Im Text nach rechts | Aller à droite dans le texte | Ir a la derecha en el texto | Ir para a direita no texto |

## Start

| Key | English | German | French | Spanish | Portuguese |
|---|---|---|---|---|---|
| `start_any` | Press any button to continue | Drücken Sie eine beliebige Taste | Appuyez sur n’importe quel bouton pour continuer | Pulsa cualquier botón para continuar | Pressione qualquer botão para continuar |

## Elsewhere

| Key | English | German | French | Spanish | Portuguese |
|---|---|---|---|---|---|
| `dl_not_owned` | You don’t own this DLC. | Dieser DLC gehört Ihnen nicht. | Vous ne possédez pas ce DLC. | No tienes este DLC. | Você não tem este DLC. |
| `qm_skipping` | Skipping | Wird übersprungen | Passage rapide | Saltando | Pulando |

## Changed

| Key | English | German | French | Spanish | Portuguese |
|---|---|---|---|---|---|
| `st_key_roam_inventory` | Open the Player Hub | Spieler-Hub öffnen | Ouvrir l’Espace joueur | Abrir el Centro del jugador | Abrir a Central do jogador |

## Ren'Py's own messages

The notice after a screenshot, what self-voicing says by itself, and the menus behind Shift+A and Shift+G. Before, they were English in every language.

| English | German | French | Spanish | Portuguese |
|---|---|---|---|---|
| Saved screenshot as %s. | Screenshot gespeichert: %s | Capture d’écran enregistrée : %s | Captura de pantalla guardada: %s | Captura de tela salva: %s |
| Failed to save screenshot as %s. | Der Screenshot konnte nicht gespeichert werden: %s | La capture d’écran n’a pas pu être enregistrée : %s | No se pudo guardar la captura de pantalla: %s | Não foi possível salvar a captura de tela: %s |
| Self-voicing disabled. | Sprachausgabe ausgeschaltet. | Synthèse vocale désactivée. | Voz del sistema desactivada. | Narração do sistema desligada. |
| Self-voicing enabled.  | Sprachausgabe eingeschaltet.  | Synthèse vocale activée.  | Voz del sistema activada.  | Narração do sistema ligada.  |
| Clipboard voicing enabled.  | Ausgabe in die Zwischenablage eingeschaltet.  | Copie dans le presse-papiers activée.  | Copia al portapapeles activada.  | Cópia para a área de transferência ligada.  |
| Self-voicing enabled. Press 'v' to disable. | Sprachausgabe eingeschaltet. V schaltet sie aus. | Synthèse vocale activée. V la désactive. | Voz del sistema activada. Pulsa V para desactivarla. | Narração do sistema ligada. Pressione V para desligar. |
| Clipboard voicing enabled. Press 'shift+C' to disable. | Ausgabe in die Zwischenablage eingeschaltet. Umschalt+C schaltet sie aus. | Copie dans le presse-papiers activée. Maj+C la désactive. | Copia al portapapeles activada. Pulsa Mayús+C para desactivarla. | Cópia para a área de transferência ligada. Pressione Shift+C para desligar. |
| Self-voicing would say "[renpy.display.tts.last]". Press 'alt+shift+V' to disable. | Die Sprachausgabe würde „[renpy.display.tts.last]“ sagen. Alt+Umschalt+V schaltet das aus. | La synthèse vocale dirait « [renpy.display.tts.last] ». Alt+Maj+V désactive ce mode. | La voz del sistema diría «[renpy.display.tts.last]». Pulsa Alt+Mayús+V para desactivarlo. | A narração diria “[renpy.display.tts.last]”. Pressione Alt+Shift+V para desligar. |
| bar | Regler | curseur | control deslizante | controle deslizante |
| selected | ausgewählt | sélectionné | seleccionado | selecionado |
| viewport | Bereich zum Blättern | zone de défilement | zona de desplazamiento | área de rolagem |
| horizontal scroll | waagerecht blättern | défilement horizontal | desplazamiento horizontal | rolagem horizontal |
| vertical scroll | senkrecht blättern | défilement vertical | desplazamiento vertical | rolagem vertical |
| activate | aktivieren | activer | activar | ativar |
| deactivate | deaktivieren | désactiver | desactivar | desativar |
| increase | erhöhen | augmenter | aumentar | aumentar |
| decrease | verringern | diminuer | disminuir | diminuir |
| Accessibility Menu. Use up and down arrows to navigate, and enter to activate buttons and bars. | Menü für Barrierefreiheit. Mit den Pfeiltasten nach oben und unten bewegen Sie sich, mit der Eingabetaste wählen Sie Tasten und Regler. | Menu d’accessibilité. Les flèches haut et bas permettent de se déplacer, Entrée active les boutons et les curseurs. | Menú de accesibilidad. Usa las flechas arriba y abajo para moverte y Entrar para activar botones y controles. | Menu de acessibilidade. Use as setas para cima e para baixo para se mover e Enter para ativar botões e controles. |
| Self-Voicing and Audio | Sprachausgabe und Ton | Synthèse vocale et son | Voz del sistema y sonido | Narração e som |
| Text | Text | Texte | Texto | Texto |
| Return | Zurück | Retour | Volver | Voltar |
| Self-Voicing | Sprachausgabe | Synthèse vocale | Voz del sistema | Narração do sistema |
| Self-voicing support is limited when using a touch screen. | Mit einem Touchscreen geht die Sprachausgabe nur eingeschränkt. | Avec un écran tactile, la synthèse vocale est limitée. | Con una pantalla táctil, la voz del sistema es limitada. | Com uma tela sensível ao toque, a narração é limitada. |
| Off | Aus | Désactivée | Desactivada | Desligada |
| Text-to-speech | Vorlesen | Lecture à voix haute | Lectura en voz alta | Leitura em voz alta |
| Clipboard | Zwischenablage | Presse-papiers | Portapapeles | Área de transferência |
| Debug | Fehlersuche | Débogage | Depuración | Depuração |
| Voice Volume | Lautstärke der Stimme | Volume de la voix | Volumen de la voz | Volume da voz |
| Reset | Zurücksetzen | Réinitialiser | Restablecer | Restaurar |
| Self-Voicing Volume Drop | Andere Töne beim Vorlesen leiser | Baisse du son pendant la lecture | Bajar el sonido durante la lectura | Baixar o som durante a leitura |
| Mono Audio | Mono-Ton | Son mono | Sonido mono | Som mono |
| Enable | Einschalten | Activer | Activar | Ligar |
| Disable | Ausschalten | Désactiver | Desactivar | Desligar |
| Font Override | Andere Schriftart | Autre police | Otra fuente | Outra fonte |
| Default | Standard | Par défaut | Predeterminado | Padrão |
| High Contrast Text | Text mit hohem Kontrast | Texte à contraste élevé | Texto de alto contraste | Texto de alto contraste |
| Text Size Scaling | Textgröße | Taille du texte | Tamaño del texto | Tamanho do texto |
| Line Spacing Scaling | Zeilenabstand | Interligne | Interlineado | Espaçamento entre linhas |
| Kerning | Zeichenabstand | Espacement des lettres | Espacio entre letras | Espaçamento entre letras |
| The options on this menu are intended to improve accessibility. They may not work with all games, and some combinations of options may render the game unplayable. This is not an issue with the game or engine. For the best results when changing fonts, try to keep the text size the same as it originally was. | Die Einstellungen in diesem Menü sollen das Spiel zugänglicher machen. Manche Kombinationen können das Spiel unspielbar machen. Das ist kein Fehler des Spiels oder der Engine. Wenn Sie die Schriftart ändern, behalten Sie am besten die ursprüngliche Textgröße bei. | Les options de ce menu servent à rendre le jeu plus accessible. Certaines combinaisons peuvent rendre le jeu injouable. Ce n’est pas un défaut du jeu ni du moteur. Si vous changez de police, gardez de préférence la taille d’origine du texte. | Las opciones de este menú sirven para mejorar la accesibilidad. Algunas combinaciones pueden hacer que no se pueda jugar. No es un fallo del juego ni del motor. Si cambias la fuente, procura mantener el tamaño original del texto. | As opções deste menu servem para melhorar a acessibilidade. Algumas combinações podem impedir que se jogue. Isso não é um defeito do jogo nem do motor. Se mudar a fonte, tente manter o tamanho original do texto. |
| Renderer | Grafikausgabe | Moteur de rendu | Motor gráfico | Motor gráfico |
| Automatically Choose | Automatisch wählen | Choix automatique | Elegir automáticamente | Escolher automaticamente |
| Force GL2 Renderer | Immer GL2 | Toujours GL2 | Siempre GL2 | Sempre GL2 |
| Force ANGLE2 Renderer | Immer ANGLE2 | Toujours ANGLE2 | Siempre ANGLE2 | Sempre ANGLE2 |
| Force GLES2 Renderer | Immer GLES2 | Toujours GLES2 | Siempre GLES2 | Sempre GLES2 |
| Gamepad | Controller | Manette | Mando | Controle |
| Enable (No Blocklist) | Einschalten (ohne Sperrliste) | Activer (sans liste de blocage) | Activar (sin lista de bloqueo) | Ligar (sem lista de bloqueio) |
| Calibrate | Kalibrieren | Calibrer | Calibrar | Calibrar |
| Powersave | Strom sparen | Économie d’énergie | Ahorro de energía | Economia de energia |
| Framerate | Bilder pro Sekunde | Images par seconde | Imágenes por segundo | Quadros por segundo |
| Screen | Wie der Bildschirm | Comme l’écran | Como la pantalla | Como a tela |
| Tearing | Bildrisse zulassen | Autoriser le déchirement | Permitir cortes de imagen | Permitir cortes na imagem |
| Changes will take effect the next time this program is run. | Die Änderungen gelten ab dem nächsten Start des Spiels. | Les changements prendront effet au prochain démarrage du jeu. | Los cambios se aplicarán la próxima vez que inicies el juego. | As mudanças valem a partir da próxima vez que o jogo for iniciado. |
| Quit | Beenden | Quitter | Salir | Sair |
| Performance Warning | Das Spiel könnte langsam laufen | Le jeu risque d’être lent | El juego podría ir lento | O jogo pode ficar lento |
| This computer is using software rendering. | Dieser Computer berechnet die Bilder ohne Grafikkarte. | Cet ordinateur calcule les images sans carte graphique. | Este ordenador calcula las imágenes sin tarjeta gráfica. | Este computador calcula as imagens sem placa de vídeo. |
| This game requires use of GL2 that can't be initialised. | Das Spiel braucht GL2. Es konnte nicht gestartet werden. | Le jeu a besoin de GL2, qui n’a pas pu démarrer. | El juego necesita GL2, que no se ha podido iniciar. | O jogo precisa do GL2, que não pôde ser iniciado. |
| This computer has a problem displaying graphics: [problem]. | Dieser Computer hat ein Problem mit der Grafik: [problem]. | Cet ordinateur a un problème d’affichage : [problem]. | Este ordenador tiene un problema con los gráficos: [problem]. | Este computador tem um problema com os gráficos: [problem]. |
| Its graphics drivers may be out of date or not operating correctly. This can lead to slow or incorrect graphics display. | Die Grafiktreiber sind vielleicht veraltet oder arbeiten nicht richtig. Bilder können dann langsam oder falsch erscheinen. | Les pilotes graphiques sont peut-être anciens ou fonctionnent mal. L’affichage peut alors être lent ou incorrect. | Es posible que los controladores gráficos estén anticuados o no funcionen bien. Las imágenes pueden verse lentas o mal. | Os drivers de vídeo podem estar desatualizados ou não funcionar bem. As imagens podem aparecer com lentidão ou erros. |
| The {a=edit:1:log.txt}log.txt{/a} file may contain information to help you determine what is wrong with your computer. | In der Datei {a=edit:1:log.txt}log.txt{/a} steht vielleicht, woran es liegt. | Le fichier {a=edit:1:log.txt}log.txt{/a} peut indiquer d’où vient le problème. | El archivo {a=edit:1:log.txt}log.txt{/a} puede indicar cuál es el problema. | O arquivo {a=edit:1:log.txt}log.txt{/a} pode indicar qual é o problema. |
| More details on how to fix this can be found in the {a=[url]}documentation{/a}. | Mehr dazu, wie Sie das beheben, steht in der {a=[url]}Dokumentation{/a}. | La {a=[url]}documentation{/a} explique comment y remédier. | En la {a=[url]}documentación{/a} se explica cómo solucionarlo. | A {a=[url]}documentação{/a} explica como resolver isso. |
| Continue, Show this warning again | Weiter und beim nächsten Mal wieder warnen | Continuer et avertir de nouveau | Continuar y volver a avisar | Continuar e avisar de novo |
| Continue, Don't show warning again | Weiter und nicht mehr warnen | Continuer et ne plus avertir | Continuar y no volver a avisar | Continuar e não avisar mais |
| Change render options | Grafikausgabe ändern | Changer les options graphiques | Cambiar las opciones gráficas | Mudar as opções gráficas |
