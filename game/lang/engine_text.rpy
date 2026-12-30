# lang/engine_text.rpy
# Ren'Py's own messages in the game's five languages (UI Pass 2, Phase C, Stage 5).
#
# The interface takes its words from L(). Ren'Py has some of its own that players meet: the notice after a screenshot, what self-voicing adds
# to a control ("selected", "bar"), and the menus behind Shift+A and Shift+G. They were always English. Each row: Ren'Py's words, then
# German, French, Spanish and Brazilian Portuguese. The words on the left are Ren'Py's and have to stay exactly as they are.

init 5 python:
    EUI_ENGINE_LANGS = ("de_de", "fr_fr", "es_es", "pt_br")

    EUI_ENGINE_TEXT = (
        # After a screenshot.
        ("Saved screenshot as %s.", "Screenshot gespeichert: %s", "Capture d’écran enregistrée : %s", "Captura de pantalla guardada: %s", "Captura de tela salva: %s"),
        ("Failed to save screenshot as %s.", "Der Screenshot konnte nicht gespeichert werden: %s", "La capture d’écran n’a pas pu être enregistrée : %s", "No se pudo guardar la captura de pantalla: %s", "Não foi possível salvar a captura de tela: %s"),

        # Self-voicing: what it says by itself, and its sign at the top.
        ("Self-voicing disabled.", "Sprachausgabe ausgeschaltet.", "Synthèse vocale désactivée.", "Voz del sistema desactivada.", "Narração do sistema desligada."),
        ("Self-voicing enabled. ", "Sprachausgabe eingeschaltet. ", "Synthèse vocale activée. ", "Voz del sistema activada. ", "Narração do sistema ligada. "),
        ("Clipboard voicing enabled. ", "Ausgabe in die Zwischenablage eingeschaltet. ", "Copie dans le presse-papiers activée. ", "Copia al portapapeles activada. ", "Cópia para a área de transferência ligada. "),
        ("Self-voicing enabled. Press 'v' to disable.", "Sprachausgabe eingeschaltet. V schaltet sie aus.", "Synthèse vocale activée. V la désactive.", "Voz del sistema activada. Pulsa V para desactivarla.", "Narração do sistema ligada. Pressione V para desligar."),
        ("Clipboard voicing enabled. Press 'shift+C' to disable.", "Ausgabe in die Zwischenablage eingeschaltet. Umschalt+C schaltet sie aus.", "Copie dans le presse-papiers activée. Maj+C la désactive.", "Copia al portapapeles activada. Pulsa Mayús+C para desactivarla.", "Cópia para a área de transferência ligada. Pressione Shift+C para desligar."),
        ("Self-voicing would say \"[renpy.display.tts.last]\". Press 'alt+shift+V' to disable.", "Die Sprachausgabe würde „[renpy.display.tts.last]“ sagen. Alt+Umschalt+V schaltet das aus.", "La synthèse vocale dirait « [renpy.display.tts.last] ». Alt+Maj+V désactive ce mode.", "La voz del sistema diría «[renpy.display.tts.last]». Pulsa Alt+Mayús+V para desactivarlo.", "A narração diria “[renpy.display.tts.last]”. Pressione Alt+Shift+V para desligar."),
        ("bar", "Regler", "curseur", "control deslizante", "controle deslizante"),
        ("selected", "ausgewählt", "sélectionné", "seleccionado", "selecionado"),
        ("viewport", "Bereich zum Blättern", "zone de défilement", "zona de desplazamiento", "área de rolagem"),
        ("horizontal scroll", "waagerecht blättern", "défilement horizontal", "desplazamiento horizontal", "rolagem horizontal"),
        ("vertical scroll", "senkrecht blättern", "défilement vertical", "desplazamiento vertical", "rolagem vertical"),
        ("activate", "aktivieren", "activer", "activar", "ativar"),
        ("deactivate", "deaktivieren", "désactiver", "desactivar", "desativar"),
        ("increase", "erhöhen", "augmenter", "aumentar", "aumentar"),
        ("decrease", "verringern", "diminuer", "disminuir", "diminuir"),

        # The accessibility menu (Shift+A).
        ("Accessibility Menu. Use up and down arrows to navigate, and enter to activate buttons and bars.", "Menü für Barrierefreiheit. Mit den Pfeiltasten nach oben und unten bewegen Sie sich, mit der Eingabetaste wählen Sie Tasten und Regler.", "Menu d’accessibilité. Les flèches haut et bas permettent de se déplacer, Entrée active les boutons et les curseurs.", "Menú de accesibilidad. Usa las flechas arriba y abajo para moverte y Entrar para activar botones y controles.", "Menu de acessibilidade. Use as setas para cima e para baixo para se mover e Enter para ativar botões e controles."),
        ("Self-Voicing and Audio", "Sprachausgabe und Ton", "Synthèse vocale et son", "Voz del sistema y sonido", "Narração e som"),
        ("Text", "Text", "Texte", "Texto", "Texto"),
        ("Return", "Zurück", "Retour", "Volver", "Voltar"),
        ("Self-Voicing", "Sprachausgabe", "Synthèse vocale", "Voz del sistema", "Narração do sistema"),
        ("Self-voicing support is limited when using a touch screen.", "Mit einem Touchscreen geht die Sprachausgabe nur eingeschränkt.", "Avec un écran tactile, la synthèse vocale est limitée.", "Con una pantalla táctil, la voz del sistema es limitada.", "Com uma tela sensível ao toque, a narração é limitada."),
        ("Off", "Aus", "Désactivée", "Desactivada", "Desligada"),
        ("Text-to-speech", "Vorlesen", "Lecture à voix haute", "Lectura en voz alta", "Leitura em voz alta"),
        ("Clipboard", "Zwischenablage", "Presse-papiers", "Portapapeles", "Área de transferência"),
        ("Debug", "Fehlersuche", "Débogage", "Depuración", "Depuração"),
        ("Voice Volume", "Lautstärke der Stimme", "Volume de la voix", "Volumen de la voz", "Volume da voz"),
        ("Reset", "Zurücksetzen", "Réinitialiser", "Restablecer", "Restaurar"),
        ("Self-Voicing Volume Drop", "Andere Töne beim Vorlesen leiser", "Baisse du son pendant la lecture", "Bajar el sonido durante la lectura", "Baixar o som durante a leitura"),
        ("Mono Audio", "Mono-Ton", "Son mono", "Sonido mono", "Som mono"),
        ("Enable", "Einschalten", "Activer", "Activar", "Ligar"),
        ("Disable", "Ausschalten", "Désactiver", "Desactivar", "Desligar"),
        ("Font Override", "Andere Schriftart", "Autre police", "Otra fuente", "Outra fonte"),
        ("Default", "Standard", "Par défaut", "Predeterminado", "Padrão"),
        ("High Contrast Text", "Text mit hohem Kontrast", "Texte à contraste élevé", "Texto de alto contraste", "Texto de alto contraste"),
        ("Text Size Scaling", "Textgröße", "Taille du texte", "Tamaño del texto", "Tamanho do texto"),
        ("Line Spacing Scaling", "Zeilenabstand", "Interligne", "Interlineado", "Espaçamento entre linhas"),
        ("Kerning", "Zeichenabstand", "Espacement des lettres", "Espacio entre letras", "Espaçamento entre letras"),
        ("The options on this menu are intended to improve accessibility. They may not work with all games, and some combinations of options may render the game unplayable. This is not an issue with the game or engine. For the best results when changing fonts, try to keep the text size the same as it originally was.", "Die Einstellungen in diesem Menü sollen das Spiel zugänglicher machen. Manche Kombinationen können das Spiel unspielbar machen. Das ist kein Fehler des Spiels oder der Engine. Wenn Sie die Schriftart ändern, behalten Sie am besten die ursprüngliche Textgröße bei.", "Les options de ce menu servent à rendre le jeu plus accessible. Certaines combinaisons peuvent rendre le jeu injouable. Ce n’est pas un défaut du jeu ni du moteur. Si vous changez de police, gardez de préférence la taille d’origine du texte.", "Las opciones de este menú sirven para mejorar la accesibilidad. Algunas combinaciones pueden hacer que no se pueda jugar. No es un fallo del juego ni del motor. Si cambias la fuente, procura mantener el tamaño original del texto.", "As opções deste menu servem para melhorar a acessibilidade. Algumas combinações podem impedir que se jogue. Isso não é um defeito do jogo nem do motor. Se mudar a fonte, tente manter o tamanho original do texto."),

        # The graphics menu (Shift+G) and the warning about slow graphics.
        ("Renderer", "Grafikausgabe", "Moteur de rendu", "Motor gráfico", "Motor gráfico"),
        ("Automatically Choose", "Automatisch wählen", "Choix automatique", "Elegir automáticamente", "Escolher automaticamente"),
        ("Force GL2 Renderer", "Immer GL2", "Toujours GL2", "Siempre GL2", "Sempre GL2"),
        ("Force ANGLE2 Renderer", "Immer ANGLE2", "Toujours ANGLE2", "Siempre ANGLE2", "Sempre ANGLE2"),
        ("Force GLES2 Renderer", "Immer GLES2", "Toujours GLES2", "Siempre GLES2", "Sempre GLES2"),
        ("Gamepad", "Controller", "Manette", "Mando", "Controle"),
        ("Enable (No Blocklist)", "Einschalten (ohne Sperrliste)", "Activer (sans liste de blocage)", "Activar (sin lista de bloqueo)", "Ligar (sem lista de bloqueio)"),
        ("Calibrate", "Kalibrieren", "Calibrer", "Calibrar", "Calibrar"),
        ("Powersave", "Strom sparen", "Économie d’énergie", "Ahorro de energía", "Economia de energia"),
        ("Framerate", "Bilder pro Sekunde", "Images par seconde", "Imágenes por segundo", "Quadros por segundo"),
        ("Screen", "Wie der Bildschirm", "Comme l’écran", "Como la pantalla", "Como a tela"),
        ("Tearing", "Bildrisse zulassen", "Autoriser le déchirement", "Permitir cortes de imagen", "Permitir cortes na imagem"),
        ("Changes will take effect the next time this program is run.", "Die Änderungen gelten ab dem nächsten Start des Spiels.", "Les changements prendront effet au prochain démarrage du jeu.", "Los cambios se aplicarán la próxima vez que inicies el juego.", "As mudanças valem a partir da próxima vez que o jogo for iniciado."),
        ("Quit", "Beenden", "Quitter", "Salir", "Sair"),
        ("Performance Warning", "Das Spiel könnte langsam laufen", "Le jeu risque d’être lent", "El juego podría ir lento", "O jogo pode ficar lento"),
        ("This computer is using software rendering.", "Dieser Computer berechnet die Bilder ohne Grafikkarte.", "Cet ordinateur calcule les images sans carte graphique.", "Este ordenador calcula las imágenes sin tarjeta gráfica.", "Este computador calcula as imagens sem placa de vídeo."),
        ("This game requires use of GL2 that can't be initialised.", "Das Spiel braucht GL2. Es konnte nicht gestartet werden.", "Le jeu a besoin de GL2, qui n’a pas pu démarrer.", "El juego necesita GL2, que no se ha podido iniciar.", "O jogo precisa do GL2, que não pôde ser iniciado."),
        ("This computer has a problem displaying graphics: [problem].", "Dieser Computer hat ein Problem mit der Grafik: [problem].", "Cet ordinateur a un problème d’affichage : [problem].", "Este ordenador tiene un problema con los gráficos: [problem].", "Este computador tem um problema com os gráficos: [problem]."),
        ("Its graphics drivers may be out of date or not operating correctly. This can lead to slow or incorrect graphics display.", "Die Grafiktreiber sind vielleicht veraltet oder arbeiten nicht richtig. Bilder können dann langsam oder falsch erscheinen.", "Les pilotes graphiques sont peut-être anciens ou fonctionnent mal. L’affichage peut alors être lent ou incorrect.", "Es posible que los controladores gráficos estén anticuados o no funcionen bien. Las imágenes pueden verse lentas o mal.", "Os drivers de vídeo podem estar desatualizados ou não funcionar bem. As imagens podem aparecer com lentidão ou erros."),
        ("The {a=edit:1:log.txt}log.txt{/a} file may contain information to help you determine what is wrong with your computer.", "In der Datei {a=edit:1:log.txt}log.txt{/a} steht vielleicht, woran es liegt.", "Le fichier {a=edit:1:log.txt}log.txt{/a} peut indiquer d’où vient le problème.", "El archivo {a=edit:1:log.txt}log.txt{/a} puede indicar cuál es el problema.", "O arquivo {a=edit:1:log.txt}log.txt{/a} pode indicar qual é o problema."),
        ("More details on how to fix this can be found in the {a=[url]}documentation{/a}.", "Mehr dazu, wie Sie das beheben, steht in der {a=[url]}Dokumentation{/a}.", "La {a=[url]}documentation{/a} explique comment y remédier.", "En la {a=[url]}documentación{/a} se explica cómo solucionarlo.", "A {a=[url]}documentação{/a} explica como resolver isso."),
        ("Continue, Show this warning again", "Weiter und beim nächsten Mal wieder warnen", "Continuer et avertir de nouveau", "Continuar y volver a avisar", "Continuar e avisar de novo"),
        ("Continue, Don't show warning again", "Weiter und nicht mehr warnen", "Continuer et ne plus avertir", "Continuar y no volver a avisar", "Continuar e não avisar mais"),
        ("Change render options", "Grafikausgabe ändern", "Changer les options graphiques", "Cambiar las opciones gráficas", "Mudar as opções gráficas"),
    )

    def eui_engine_language():
        """Gives Ren'Py its own messages in the language chosen in Settings. It runs before every screen, and does something only when the
        language has changed."""
        lang = get_ui_lang()
        column = EUI_ENGINE_LANGS.index(lang) + 1 if lang in EUI_ENGINE_LANGS else 0
        words = renpy.game.script.translator.strings[None].translations
        if words.get("selected", "selected") == EUI_ENGINE_TEXT[EUI_ENGINE_MARK][column]:
            return
        for row in EUI_ENGINE_TEXT:
            if column:
                words[row[0]] = row[column]
            else:
                words.pop(row[0], None)

    # The row that shows which language is in use: "selected" is different in all five.
    EUI_ENGINE_MARK = [row[0] for row in EUI_ENGINE_TEXT].index("selected")

    config.start_callbacks.append(eui_engine_language)
    config.interact_callbacks.append(eui_engine_language)
