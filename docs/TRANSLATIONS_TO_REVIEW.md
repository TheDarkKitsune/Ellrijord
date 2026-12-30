# Texts for a native speaker to review (M4)

752 texts in German, French, Spanish and Brazilian Portuguese, as they are in the game now. **A native speaker has not read them yet.** They were only checked for fit and missing letters.

- Keep everything in `{braces}`. The game fills it in.
- German uses "Sie", French "vous", Spanish "tú", Portuguese "você". Texts spoken by Mini Tsuki to the player's character (`hub_tip_body` and the `wt_` texts) use the familiar form, as between siblings; please check that this suits the character. The sample story lines in Settings also use "du" and "tu".
- The texts are in `game/lang/`, one file per language.

## Settings

| Key | English | German | French | Spanish | Portuguese |
|---|---|---|---|---|---|
| `st_back_main_menu` | Back to main menu | Zurück zum Hauptmenü | Retour au menu principal | Volver al menú principal | Voltar ao menu principal |
| `st_footer_note` | Changes are saved automatically. | Änderungen werden automatisch gespeichert. | Les changements sont enregistrés automatiquement. | Los cambios se guardan automáticamente. | As mudanças são salvas automaticamente. |
| `st_reset_title` | Reset settings to defaults? | Einstellungen auf Standard zurücksetzen? | Rétablir les paramètres par défaut ? | ¿Restablecer los ajustes predeterminados? | Restaurar as configurações padrão? |
| `st_reset_body` | Display, Audio, Story & text, Gameplay, Controls (controller buttons too) and Accessibility return to their defaults. | Anzeige, Audio, Geschichte & Text, Spiel, Steuerung (auch Controller-Tasten) und Barrierefreiheit kehren zu ihren Standardwerten zurück. | Affichage, Audio, Histoire et texte, Jeu, Commandes (boutons de la manette compris) et Accessibilité reprennent leurs valeurs par défaut. | Pantalla, Audio, Historia y texto, Juego, Controles (también los botones del mando) y Accesibilidad vuelven a sus valores predeterminados. | Tela, Áudio, História e texto, Jogo, Controles (inclusive os botões do controle) e Acessibilidade voltam aos valores padrão. |
| `st_reset_buttons_body` | Every controller button you changed goes back to its default. No other setting changes. | Jede geänderte Controller-Taste erhält wieder ihre Standardbelegung. Andere Einstellungen bleiben unverändert. | Chaque bouton de manette modifié reprend son attribution par défaut. Aucun autre paramètre ne change. | Cada botón del mando que hayas cambiado vuelve a su asignación predeterminada. Ningún otro ajuste cambia. | Cada botão do controle que você mudou volta à atribuição padrão. Nenhuma outra configuração muda. |
| `st_reset_setup_body` | Button icons go back to Generic and Hold to skip is turned off. Your controller buttons stay as they are. | Die Tastensymbole wechseln zu Generisch und „Zum Überspringen halten“ wird ausgeschaltet. Ihre Controller-Tasten bleiben unverändert. | Les icônes des boutons repassent sur Générique et « Maintenir pour passer » est désactivé. Les boutons de votre manette ne changent pas. | Los iconos de los botones vuelven a Genérico y «Mantener para saltar» se desactiva. Los botones de tu mando no cambian. | Os ícones dos botões voltam para Genérico e “Segurar para pular” é desativado. Os botões do seu controle não mudam. |
| `st_scene_transitions_desc` | Fades between scenes and when the dialogue window appears. For menu animations, use Reduce motion in Accessibility. | Überblendungen zwischen Szenen und beim Einblenden des Dialogfensters. Menüanimationen: „Bewegung reduzieren“ unter Barrierefreiheit. | Fondus entre les scènes et à l’apparition de la fenêtre de dialogue. Pour les animations des menus : « Réduire les animations » dans Accessibilité. | Fundidos entre escenas y al aparecer la ventana de diálogo. Para las animaciones de los menús, usa «Reducir el movimiento» en Accesibilidad. | Esmaecimentos entre cenas e quando a janela de diálogo aparece. Para as animações dos menus, use “Reduzir movimento” em Acessibilidade. |
| `st_mixer_note` | Master controls all game audio. Ambience is also affected by Effects. | Gesamt regelt den ganzen Spielton. Effekte wirkt sich auch auf Atmosphäre aus. | Général règle tout le son du jeu. Effets agit aussi sur Ambiance. | General regula todo el audio del juego. Efectos también afecta a Ambiente. | Geral regula todo o áudio do jogo. Efeitos também afeta Ambiente. |
| `st_mute_background_desc` | Pauses while another window is in front or the game is minimised, then carries on from the same place. | Pausiert, solange ein anderes Fenster vorne oder das Spiel minimiert ist, und läuft dann an derselben Stelle weiter. | Pause quand une autre fenêtre est au premier plan ou que le jeu est réduit, puis reprise au même endroit. | Se pausa mientras otra ventana está delante o el juego está minimizado, y luego sigue en el mismo punto. | Pausa enquanto outra janela está na frente ou o jogo está minimizado e depois continua do mesmo ponto. |
| `st_test_body` | A short chime at your Master and Effects volume. | Ein kurzer Klang mit Ihrer Gesamt- und Effektlautstärke. | Un court carillon au volume général et au volume des effets. | Un breve tintineo con tu volumen general y de efectos. | Um sino curto no seu volume geral e de efeitos. |
| `st_afm_seconds` | ~{n} s | ~{n} s | ~{n} s | ~{n} s | ~{n} s |
| `st_preview_line` | Wait, did you hear that? A quiet melody drifts through the old trees, and then, just as softly, it’s gone. | Warte, hast du das gehört? Eine leise Melodie weht durch die alten Bäume und ist, ebenso sanft, wieder fort. | Attends, tu as entendu ? Une douce mélodie flotte entre les vieux arbres, puis, tout aussi doucement, s’éteint. | Espera, ¿has oído eso? Una suave melodía flota entre los viejos árboles y, con la misma calma, se desvanece. | Espere, você ouviu isso? Uma melodia suave passa entre as velhas árvores e, com a mesma calma, some. |
| `st_skip_all` | All text, also unread | Allen Text, auch ungelesenen | Tout le texte, même non lu | Todo el texto, también sin leer | Todo o texto, mesmo não lido |
| `st_reduce_motion_desc` | Stops menu animations, sliding notifications and the dialogue window’s fade. Fades between scenes are under Scene transitions in Display. | Stoppt Menüanimationen, gleitende Hinweise und das Einblenden des Dialogfensters. Überblendungen zwischen Szenen: „Szenenübergänge“ unter Anzeige. | Arrête les animations des menus, les notifications qui glissent et le fondu de la fenêtre de dialogue. Fondus entre les scènes : « Transitions entre les scènes » dans Affichage. | Detiene las animaciones de los menús, las notificaciones que se deslizan y el fundido de la ventana de diálogo. Los fundidos entre escenas están en «Transiciones de escena», en Pantalla. | Para as animações dos menus, as notificações deslizantes e o esmaecimento da janela de diálogo. Os esmaecimentos entre cenas ficam em “Transições de cena”, em Tela. |
| `st_high_contrast_desc` | Dark outlines, stronger text and ticks on what is chosen, in menus, dialogue and story choices. | Dunkle Umrisse, kräftigerer Text und Häkchen bei der Auswahl, in Menüs, Dialogen und Entscheidungen. | Contours foncés, texte plus marqué et coches sur les choix actifs, dans les menus, les dialogues et les choix de l’histoire. | Contornos oscuros, texto más marcado y marcas en lo elegido, en menús, diálogos y decisiones de la historia. | Contornos escuros, texto mais forte e marcas no que foi escolhido, em menus, diálogos e escolhas da história. |
| `st_access_text_title` | Text size, spacing and fonts | Textgröße, Zeilenabstand und Schriften | Taille du texte, interligne et polices | Tamaño del texto, interlineado y fuentes | Tamanho do texto, espaçamento e fontes |
| `st_access_text_body` | In Story & text, next to a live preview. OpenDyslexic is there too. | Unter Geschichte & Text, neben einer Live-Vorschau. Auch OpenDyslexic finden Sie dort. | Dans Histoire et texte, à côté d’un aperçu en direct. OpenDyslexic s’y trouve aussi. | En Historia y texto, junto a una vista previa en directo. Ahí también está OpenDyslexic. | Em História e texto, ao lado de uma prévia ao vivo. OpenDyslexic também fica lá. |
| `st_access_text_open` | Open text settings | Texteinstellungen öffnen | Ouvrir les réglages du texte | Abrir ajustes de texto | Abrir configurações de texto |
| `st_voicing_drop_desc` | How loud music and effects stay while text is read. Voice in Audio sets the reading voice. | Wie laut Musik und Effekte beim Vorlesen bleiben. Die Vorlesestimme regeln Sie mit Stimme unter Audio. | Le volume que gardent la musique et les effets pendant la lecture. Voix, dans Audio, règle la voix de lecture. | El volumen que conservan la música y los efectos mientras se lee. Voz, en Audio, regula la voz de lectura. | O volume que a música e os efeitos mantêm durante a leitura. Voz, em Áudio, regula a voz da leitura. |
| `st_keys_note` | Fixed shortcuts. Only controller buttons can be changed, under Controller buttons. | Feste Tastenkürzel. Nur Controller-Tasten lassen sich ändern, unter Controller-Tasten. | Raccourcis fixes. Seuls les boutons de la manette se modifient, dans Boutons de la manette. | Atajos fijos. Solo se pueden cambiar los botones del mando, en Botones del mando. | Atalhos fixos. Só os botões do controle podem ser mudados, em Botões do controle. |
| `st_ctl_empty` | Not assigned | Nicht belegt | Non attribué | Sin asignar | Não atribuído |
| `st_ctl_no_pad` | Connect a controller to choose a new button. | Schließen Sie einen Controller an, um eine neue Taste zu wählen. | Branchez une manette pour choisir un nouveau bouton. | Conecta un mando para elegir un botón nuevo. | Conecte um controle para escolher um novo botão. |
| `st_ctl_change_hint` | Pick a slot, then choose Change button. You can check the new button before it’s used. | Wählen Sie einen Tastenplatz und dann „Taste ändern“. Sie können die neue Taste prüfen, bevor sie gilt. | Choisissez un emplacement, puis « Changer le bouton ». Vous pourrez vérifier le nouveau bouton avant de l’utiliser. | Elige un hueco y luego «Cambiar botón». Podrás comprobar el botón nuevo antes de usarlo. | Escolha um espaço e depois “Trocar botão”. Você pode conferir o novo botão antes de usá-lo. |
| `st_ctl_missing` | No button yet: {actions}. Until there is one, your last working layout stays in use. | Noch ohne Taste: {actions}. Bis dahin gilt Ihre letzte funktionierende Belegung. | Sans bouton pour l’instant : {actions}. En attendant, votre dernière configuration valide reste active. | Aún sin botón: {actions}. Hasta entonces se usa tu última configuración válida. | Ainda sem botão: {actions}. Até lá, sua última configuração válida continua em uso. |
| `st_remap_moved` | Taken off: {action}. | Entfernt von: {action}. | Retiré de : {action}. | Quitado de: {action}. | Retirado de: {action}. |
| `st_group_prompts` | Button icons | Tastensymbole | Icônes des boutons | Iconos de botones | Ícones dos botões |
| `st_prompt_style` | Button icon style | Stil der Tastensymbole | Style des icônes de boutons | Estilo de iconos de botones | Estilo dos ícones de botões |
| `st_prompt_style_desc` | Changes the button pictures the game shows, not what the buttons do. | Ändert die angezeigten Tastensymbole, nicht die Tastenbelegung. | Change les images de boutons affichées, pas ce que font les boutons. | Cambia las imágenes de botones que muestra el juego, no lo que hacen. | Muda as imagens de botões que o jogo mostra, não o que os botões fazem. |
| `st_input_test_body` | Press a key, mouse button or controller button to see what it does. Screenshots, full screen and hiding the interface are off here. | Drücken Sie eine Taste, Maustaste oder Controller-Taste, um ihre Wirkung zu sehen. Screenshots, Vollbild und Ausblenden der Oberfläche sind hier aus. | Appuyez sur une touche, un bouton de la souris ou de la manette pour voir son effet. Ici, les captures d’écran, le plein écran et le masquage de l’interface sont désactivés. | Pulsa una tecla, un botón del ratón o del mando para ver qué hace. Aquí no funcionan las capturas, la pantalla completa ni ocultar la interfaz. | Aperte uma tecla, um botão do mouse ou do controle para ver o que faz. Aqui, capturas, tela cheia e ocultar a interface ficam desativados. |
| `eui_on` | On | Ein | Activé | Activado | Ativado |
| `eui_off` | Off | Aus | Désactivé | Desactivado | Desativado |
| `st_opacity_builtin` | Built-in | Fest | Intégrée | Integrada | Integrada |
| `st_opacity_fixed_note` | {style} uses its built-in opacity. Select Ellrijord or KOMIC to adjust transparency. | {style} hat eine feste Deckkraft. Wählen Sie Ellrijord oder KOMIC, um die Transparenz anzupassen. | {style} utilise son opacité intégrée. Choisissez Ellrijord ou KOMIC pour régler la transparence. | {style} usa su opacidad integrada. Elige Ellrijord o KOMIC para ajustar la transparencia. | {style} usa a opacidade integrada. Escolha Ellrijord ou KOMIC para ajustar a transparência. |
| `st_menu_scene_note` | Changes the artwork behind the main menu. | Ändert das Bild hinter dem Hauptmenü. | Change l’illustration derrière le menu principal. | Cambia la ilustración de fondo del menú principal. | Muda a ilustração atrás do menu principal. |
| `st_mixer_note_voice` | Voice also sets how loud reading aloud is. | Stimme regelt auch die Lautstärke beim Vorlesen. | Voix règle aussi le volume de la lecture à voix haute. | Voz también regula el volumen de la lectura en voz alta. | Voz também regula o volume da leitura em voz alta. |
| `st_muted_note` | Game audio muted. Your volume levels are kept. | Spielton stummgeschaltet. Ihre Lautstärken bleiben erhalten. | Son du jeu coupé. Vos niveaux de volume sont conservés. | Audio del juego silenciado. Tus niveles de volumen se conservan. | Áudio do jogo silenciado. Seus níveis de volume são mantidos. |
| `st_muted_some` | Muted: {names}. Turn Mute game audio on and off again to hear everything. | Stummgeschaltet: {names}. Schalten Sie „Spielton stummschalten“ ein und wieder aus, um alles zu hören. | Son coupé : {names}. Activez puis désactivez « Couper le son du jeu » pour tout entendre. | Silenciado: {names}. Activa y desactiva «Silenciar el audio del juego» para oírlo todo. | Silenciado: {names}. Ative e desative “Silenciar o áudio do jogo” para ouvir tudo. |
| `st_mute_all_desc` | Mutes music, ambience, effects and voice. Your volume levels are kept, and reading aloud can still be heard. | Schaltet Musik, Atmosphäre, Effekte und Stimme stumm. Ihre Lautstärken bleiben erhalten, und das Vorlesen ist weiterhin zu hören. | Coupe la musique, l’ambiance, les effets et la voix. Vos niveaux de volume sont conservés et la lecture à voix haute reste audible. | Silencia la música, el ambiente, los efectos y la voz. Tus niveles de volumen se conservan y la lectura en voz alta se sigue oyendo. | Silencia a música, a ambientação, os efeitos e a voz. Seus níveis de volume são mantidos e a leitura em voz alta continua audível. |
| `st_pause_minimised_desc` | Pauses only while the game is minimised, then carries on from the same place. | Pausiert nur, solange das Spiel minimiert ist, und läuft dann an derselben Stelle weiter. | Pause seulement quand le jeu est réduit, puis reprise au même endroit. | Se pausa solo mientras el juego está minimizado y luego sigue en el mismo punto. | Pausa só enquanto o jogo está minimizado e depois continua do mesmo ponto. |
| `st_pause_minimised_covered` | Already covered by the setting above while that is on. | Durch die Einstellung darüber bereits abgedeckt, solange sie eingeschaltet ist. | Déjà pris en compte par le réglage ci-dessus tant qu’il est activé. | Ya lo cubre el ajuste de arriba mientras está activado. | Já é coberto pela opção acima enquanto ela está ativada. |
| `st_test_muted` | Off while game audio is muted. | Aus, solange der Spielton stummgeschaltet ist. | Indisponible tant que le son du jeu est coupé. | No disponible con el audio del juego silenciado. | Indisponível com o áudio do jogo silenciado. |
| `st_test_zero` | Raise Master and Effects above zero to hear it. | Stellen Sie Gesamt und Effekte über null, um ihn zu hören. | Montez Général et Effets au-dessus de zéro pour l’entendre. | Sube General y Efectos por encima de cero para oírlo. | Aumente Geral e Efeitos acima de zero para ouvir. |
| `st_afm_delay_desc` | Approximate, for a line of 60 characters. Longer lines wait longer. | Ungefähr, für eine Zeile mit 60 Zeichen. Längere Zeilen warten länger. | Approximatif, pour une ligne de 60 caractères. Les lignes plus longues attendent plus longtemps. | Aproximado, para una línea de 60 caracteres. Las líneas más largas esperan más. | Aproximado, para uma linha de 60 caracteres. Linhas mais longas esperam mais. |
| `st_language_note` | Menus, prompts and notifications change straight away. The story itself is in English. | Menüs, Abfragen und Hinweise wechseln sofort. Die Geschichte selbst ist auf Englisch. | Les menus, les questions et les notifications changent tout de suite. L’histoire elle-même est en anglais. | Los menús, avisos y notificaciones cambian al momento. La historia en sí está en inglés. | Menus, avisos e notificações mudam na hora. A história em si está em inglês. |
| `st_skip_seen_desc` | Skipping stops at story text you haven’t read yet. | Das Überspringen endet bei Text, den Sie noch nicht gelesen haben. | Le passage s’arrête au texte que vous n’avez pas encore lu. | El salto se detiene en el texto que aún no has leído. | O pulo para no texto que você ainda não leu. |
| `st_skip_all_desc` | Skipping also passes story text you haven’t read yet, so you may miss scenes. | Auch noch ungelesener Text wird übersprungen, Sie können also Szenen verpassen. | Le passage saute aussi le texte que vous n’avez pas encore lu : vous pouvez manquer des scènes. | También se salta el texto que aún no has leído, así que puedes perderte escenas. | O pulo também passa pelo texto que você ainda não leu, então você pode perder cenas. |
| `st_skip_after_on` | Skipping carries on after you make a choice. | Das Überspringen läuft nach einer Entscheidung weiter. | Le passage continue après un choix. | El salto continúa después de una decisión. | O pulo continua depois de uma escolha. |
| `st_skip_after_off` | Skipping stops when you make a choice. | Das Überspringen endet bei einer Entscheidung. | Le passage s’arrête quand vous faites un choix. | El salto se detiene cuando tomas una decisión. | O pulo para quando você faz uma escolha. |
| `st_remember_on` | Settings opens on the page you used last. | Die Einstellungen öffnen mit der zuletzt benutzten Seite. | Les paramètres s’ouvrent sur la dernière page utilisée. | Ajustes se abre en la última página que usaste. | As configurações abrem na última página usada. |
| `st_remember_off` | Settings always opens on Display. | Die Einstellungen öffnen immer mit Anzeige. | Les paramètres s’ouvrent toujours sur Affichage. | Ajustes siempre se abre en Pantalla. | As configurações sempre abrem em Tela. |
| `st_end_silent` | Silent | Stumm | Muet | En silencio | Em silêncio |
| `st_end_unchanged` | Unchanged | Unverändert | Inchangé | Sin cambios | Sem mudança |
| `st_key_settings_move` | Move between controls | Zwischen Elementen wechseln | Passer d’un réglage à l’autre | Moverse entre los controles | Mover entre os controles |
| `st_key_settings_choose` | Choose, or start and stop moving a slider | Auswählen oder Regler greifen und loslassen | Choisir, ou saisir et lâcher un curseur | Elegir, o tomar y soltar un deslizador | Escolher, ou pegar e soltar um controle deslizante |
| `st_key_settings_back` | Leave Settings | Einstellungen verlassen | Quitter les paramètres | Salir de Ajustes | Sair das configurações |
| `st_kn_arrows` | Arrow keys | Pfeiltasten | Flèches | Flechas | Setas |
| `st_ctl_slots_note` | Up to three buttons can do the same thing. | Bis zu drei Tasten können dasselbe tun. | Jusqu’à trois boutons peuvent faire la même chose. | Hasta tres botones pueden hacer lo mismo. | Até três botões podem fazer a mesma coisa. |
| `st_ctl_need_one` | This action always needs a button, so its last one can’t be cleared. | Diese Aktion braucht immer eine Taste, daher lässt sich die letzte nicht leeren. | Cette action a toujours besoin d’un bouton : le dernier ne peut pas être effacé. | Esta acción siempre necesita un botón, así que el último no se puede quitar. | Esta ação sempre precisa de um botão, então o último não pode ser limpo. |
| `st_remap_done` | {button} is now set for: {action}. | {button} ist jetzt belegt mit: {action}. | {button} est maintenant attribué à : {action}. | {button} ahora está asignado a: {action}. | {button} agora está atribuído a: {action}. |
| `st_remap_dropped` | Your unfinished button changes weren’t kept. No button was set for: {actions}. | Ihre unvollständigen Tastenänderungen wurden nicht übernommen. Ohne Taste: {actions}. | Vos changements de boutons incomplets n’ont pas été conservés. Sans bouton : {actions}. | Tus cambios de botones incompletos no se han guardado. Sin botón: {actions}. | Suas mudanças incompletas de botões não foram mantidas. Sem botão: {actions}. |
| `st_layout_generic` | Generic | Generisch | Générique | Genérico | Genérico |
| `st_calibrate_none` | Connect a controller to calibrate it. | Schließen Sie einen Controller an, um ihn zu kalibrieren. | Branchez une manette pour la calibrer. | Conecta un mando para calibrarlo. | Conecte um controle para calibrá-lo. |
| `st_listen_target` | {action} • {slot} | {action} • {slot} | {action} • {slot} | {action} • {slot} | {action} • {slot} |
| `st_listen_got` | Pressed: {button} | Gedrückt: {button} | Bouton choisi : {button} | Botón pulsado: {button} | Botão apertado: {button} |
| `st_listen_same` | This action already uses {button} ({slot}). | Diese Aktion nutzt bereits {button} ({slot}). | Cette action utilise déjà {button} ({slot}). | Esta acción ya usa {button} ({slot}). | Esta ação já usa {button} ({slot}). |
| `st_listen_taken` | Using it here takes it off: {actions}. | Wenn Sie es hier verwenden, wird es entfernt von: {actions}. | L’utiliser ici le retire de : {actions}. | Si lo usas aquí, se quita de: {actions}. | Usá-lo aqui o retira de: {actions}. |
| `st_listen_needed` | That leaves no button for: {actions}. Until you set one, your last working layout stays in use. | Dann fehlt eine Taste für: {actions}. Bis Sie eine festlegen, gilt Ihre letzte funktionierende Belegung. | Il ne reste alors aucun bouton pour : {actions}. En attendant, votre dernière configuration valide reste active. | Entonces queda sin botón: {actions}. Hasta que asignes uno, se usa tu última configuración válida. | Assim fica sem botão: {actions}. Até você definir um, sua última configuração válida continua em uso. |
| `st_listen_fixed` | {button} can’t be used here. Menus always need it for: {actions}. | {button} ist hier nicht möglich. Menüs brauchen sie immer für: {actions}. | {button} ne peut pas servir ici. Les menus en ont toujours besoin pour : {actions}. | {button} no se puede usar aquí. Los menús siempre lo necesitan para: {actions}. | {button} não pode ser usado aqui. Os menus sempre precisam dele para: {actions}. |
| `st_listen_use` | Confirm binding | Belegung bestätigen | Confirmer l’attribution | Confirmar asignación | Confirmar atribuição |
| `st_listen_again` | Choose another | Andere wählen | En choisir un autre | Elegir otro | Escolher outro |
| `st_listen_timeout` | No button was pressed. Nothing changed. | Keine Taste gedrückt. Nichts wurde geändert. | Aucun bouton pressé. Rien n’a changé. | No se ha pulsado ningún botón. Nada ha cambiado. | Nenhum botão foi apertado. Nada mudou. |
| `st_listen_unplugged` | The controller was disconnected. Nothing changed. | Der Controller wurde getrennt. Nichts wurde geändert. | La manette a été débranchée. Rien n’a changé. | El mando se ha desconectado. Nada ha cambiado. | O controle foi desconectado. Nada mudou. |
| `st_act_page_left` | Previous page | Vorherige Seite | Page précédente | Página anterior | Página anterior |
| `st_act_page_right` | Next page | Nächste Seite | Page suivante | Página siguiente | Próxima página |
| `st_act_accessibility` | Accessibility menu | Menü für Barrierefreiheit | Menu d’accessibilité | Menú de accesibilidad | Menu de acessibilidade |
| `st_pad_button` | {name} button | {name}-Taste | Bouton {name} | Botón {name} | Botão {name} |
| `st_pad_cross` | Cross button | Kreuz-Taste | Bouton Croix | Botón Cruz | Botão Xis |
| `st_pad_circle` | Circle button | Kreis-Taste | Bouton Cercle | Botón Círculo | Botão Círculo |
| `st_pad_square` | Square button | Quadrat-Taste | Bouton Carré | Botón Cuadrado | Botão Quadrado |
| `st_pad_triangle` | Triangle button | Dreieck-Taste | Bouton Triangle | Botón Triángulo | Botão Triângulo |
| `st_pad_plus` | Plus button | Plus-Taste | Bouton Plus | Botón Más | Botão Mais |
| `st_pad_minus` | Minus button | Minus-Taste | Bouton Moins | Botón Menos | Botão Menos |
| `st_pad_left_bumper` | Left bumper | Linke Schultertaste | Gâchette haute gauche | Botón superior izquierdo | Botão superior esquerdo |
| `st_pad_right_bumper` | Right bumper | Rechte Schultertaste | Gâchette haute droite | Botón superior derecho | Botão superior direito |
| `st_pad_left_trigger` | Left trigger | Linker Trigger | Gâchette gauche | Gatillo izquierdo | Gatilho esquerdo |
| `st_pad_right_trigger` | Right trigger | Rechter Trigger | Gâchette droite | Gatillo derecho | Gatilho direito |
| `st_pad_left_stick` | Left stick (pressed in) | Linker Stick (gedrückt) | Stick gauche (enfoncé) | Stick izquierdo (pulsado) | Analógico esquerdo (pressionado) |
| `st_pad_right_stick` | Right stick (pressed in) | Rechter Stick (gedrückt) | Stick droit (enfoncé) | Stick derecho (pulsado) | Analógico direito (pressionado) |
| `st_pad_stick_left` | Left stick | Linker Stick | Stick gauche | Stick izquierdo | Analógico esquerdo |
| `st_pad_stick_right` | Right stick | Rechter Stick | Stick droit | Stick derecho | Analógico direito |
| `st_pad_left` | Left | Links | Gauche | Izquierda | Esquerda |
| `st_pad_right` | Right | Rechts | Droite | Derecha | Direita |
| `st_pad_up` | Up | Oben | Haut | Arriba | Cima |
| `st_pad_down` | Down | Unten | Bas | Abajo | Baixo |
| `st_listen_hint` | Nothing changes until you confirm. This closes by itself after 10 seconds; Esc or Cancel closes it now. | Nichts ändert sich, bevor Sie bestätigen. Schließt sich nach 10 Sekunden von selbst, mit Esc oder Abbrechen sofort. | Rien ne change avant votre confirmation. Se ferme seul après 10 secondes, ou tout de suite avec Échap ou Annuler. | Nada cambia hasta que confirmes. Se cierra solo a los 10 segundos; Esc o Cancelar lo cierran ya. | Nada muda até você confirmar. Fecha sozinho após 10 segundos; Esc ou Cancelar fecham agora. |

## Dialogue

| Key | English | German | French | Spanish | Portuguese |
|---|---|---|---|---|---|
| `st_mute_all` | Mute game audio | Spielton stummschalten | Couper le son du jeu | Silenciar el audio del juego | Silenciar o áudio do jogo |
| `say_more` | More below | Weiter unten steht mehr | La suite est plus bas | Hay más abajo | Há mais abaixo |
| `qm_back` | Back | Zurück | Retour | Atrás | Voltar |
| `qm_auto` | Auto-forward | Automatisch weiterlesen | Avance automatique | Avance automático | Avanço automático |
| `qm_skip` | Skip | Überspringen | Passer | Saltar | Pular |
| `qm_save` | Save | Speichern | Sauvegarder | Guardar | Salvar |
| `qm_load` | Load | Laden | Charger | Cargar | Carregar |
| `qm_quick_save` | Quick save | Schnellspeichern | Sauvegarde rapide | Guardado rápido | Salvamento rápido |
| `qm_quick_load` | Quick load | Schnellladen | Chargement rapide | Carga rápida | Carregamento rápido |
| `qm_menu` | Menu | Menü | Menu | Menú | Menu |
| `qm_settings` | Settings | Einstellungen | Paramètres | Ajustes | Configurações |

## History, name, credits, saves

| Key | English | German | French | Spanish | Portuguese |
|---|---|---|---|---|---|
| `save_empty_slot` | Empty slot | Leerer Speicherplatz | Emplacement vide | Espacio vacío | Espaço vazio |
| `save_time_label` | Saved on | Gespeichert am | Sauvegardée le | Guardada el | Salvo em |
| `play_time_label` | Play time | Spielzeit | Temps de jeu | Tiempo jugado | Tempo de jogo |
| `st_window_ellrijord` | Ellrijord | Ellrijord | Ellrijord | Ellrijord | Ellrijord |
| `qm_history` | History | Verlauf | Historique | Historial | Histórico |
| `hist_now` | You are here | Sie sind hier | Vous êtes ici | Estás aquí | Você está aqui |
| `hist_empty` | Nothing to look back on yet | Noch nichts zum Nachlesen | Rien à relire pour l'instant | Aún no hay nada que releer | Ainda não há nada para reler |
| `hist_empty_body` | Dialogue you have read appears here. | Gelesene Dialoge erscheinen hier. | Les dialogues que vous avez lus apparaissent ici. | Los diálogos que hayas leído aparecerán aquí. | Os diálogos que você já leu aparecem aqui. |
| `name_title` | Choose your name | Wählen Sie Ihren Namen | Choisissez votre nom | Elige tu nombre | Escolha seu nome |
| `name_subtitle` | Select your protagonist | Wählen Sie Ihre Hauptfigur | Choisissez votre personnage | Elige a tu protagonista | Escolha seu protagonista |
| `name_first` | First name | Vorname | Prénom | Nombre | Nome |
| `name_family` | Family name | Nachname | Nom de famille | Apellido | Sobrenome |
| `name_she` | She / Her | Sie / Ihr | Elle | Ella | Ela / Dela |
| `name_he` | He / Him | Er / Ihm | Il | Él | Ele / Dele |
| `name_chosen` | Chosen | Gewählt | Choisi | Elegido | Escolhido |
| `name_empty` | Leave it empty to be called {name}. | Leer lassen, um {name} zu heißen. | Laissez vide pour vous appeler {name}. | Déjalo vacío para llamarte {name}. | Deixe vazio para se chamar {name}. |
| `name_hint` | Up to {count} letters. | Bis zu {count} Zeichen. | {count} caractères au maximum. | Hasta {count} caracteres. | Até {count} caracteres. |
| `name_need_letter` | Use at least one letter or number. | Mindestens ein Buchstabe oder eine Zahl ist nötig. | Utilisez au moins une lettre ou un chiffre. | Usa al menos una letra o un número. | Use pelo menos uma letra ou um número. |
| `name_cant_show` | The story can't show: {letters} | Die Geschichte kann das nicht anzeigen: {letters} | L'histoire ne peut pas afficher : {letters} | La historia no puede mostrar: {letters} | A história não pode mostrar: {letters} |
| `name_confirm` | Confirm | Bestätigen | Confirmer | Confirmar | Confirmar |
| `name_keyboard` | On-screen keyboard | Bildschirmtastatur | Clavier à l'écran | Teclado en pantalla | Teclado na tela |
| `cr_created_by` | Created by {name} | Entwickelt von {name} | Créé par {name} | Creado por {name} | Criado por {name} |
| `cr_music` | Music | Musik | Musique | Música | Música |
| `cr_made_with` | Engine and third-party tools | Engine und Werkzeuge anderer | Moteur et outils tiers | Motor y herramientas de terceros | Motor e ferramentas de terceiros |
| `cr_fonts` | Fonts | Schriftarten | Polices | Fuentes | Fontes |
| `cr_back_extras` | Back to extras | Zurück zu den Extras | Retour aux bonus | Volver a extras | Voltar aos extras |
| `save_manual` | Manual saves | Eigene Spielstände | Sauvegardes manuelles | Guardados manuales | Salvamentos manuais |
| `save_quick` | Quick saves | Schnellspeicherungen | Sauvegardes rapides | Guardados rápidos | Salvamentos rápidos |
| `save_auto` | Autosaves | Automatische Spielstände | Sauvegardes auto | Autoguardados | Salvamentos automáticos |
| `save_n` | Save {n} | Spielstand {n} | Sauvegarde {n} | Partida {n} | Jogo salvo {n} |
| `save_quick_n` | Quick save {n} | Schnellspeicherung {n} | Sauvegarde rapide {n} | Guardado rápido {n} | Salvamento rápido {n} |
| `save_auto_n` | Autosave {n} | Automatisch {n} | Sauvegarde auto {n} | Autoguardado {n} | Salvamento automático {n} |
| `save_day` | Day {day} | Tag {day} | Jour {day} | Día {day} | Dia {day} |
| `save_time_morning` | Morning | Morgen | Matin | Mañana | Manhã |
| `save_time_midday` | Midday | Mittag | Midi | Mediodía | Meio-dia |
| `save_time_afternoon` | Afternoon | Nachmittag | Après-midi | Tarde | Tarde |
| `save_time_evening` | Evening | Abend | Soir | Atardecer | Anoitecer |
| `save_time_night` | Night | Nacht | Nuit | Noche | Noite |
| `save_newest` | Newest | Neuester | Dernière | Más reciente | Mais recente |
| `save_chosen` | Chosen | Ausgewählt | Choisie | Elegida | Escolhido |
| `save_broken` | Can't be read | Nicht lesbar | Illisible | No se puede leer | Não pode ser lido |
| `save_broken_body` | This file is damaged. It can't be loaded, but you can delete it. | Datei beschädigt. Sie kann nur gelöscht werden. | Fichier endommagé. Vous pouvez seulement le supprimer. | Archivo dañado. Solo se puede borrar. | Arquivo danificado. Só é possível apagá-lo. |
| `save_empty_body` | Nothing is saved here yet. | Hier ist noch nichts gespeichert. | Rien n'est encore sauvegardé ici. | Aún no hay nada guardado aquí. | Ainda não há nada salvo aqui. |
| `save_empty_load` | There is nothing here to load. | Hier gibt es nichts zu laden. | Il n'y a rien à charger ici. | Aquí no hay nada que cargar. | Não há nada para carregar aqui. |
| `save_others_note` | Quick saves and autosaves are made for you. Find them under Load game. | Schnellspeicherungen und automatische Spielstände finden Sie unter „Spiel laden“. | Retrouvez les sauvegardes rapides et automatiques dans « Charger une partie ». | Los guardados rápidos y automáticos están en «Cargar partida». | Os salvamentos rápidos e automáticos ficam em “Carregar jogo”. |
| `save_now` | Save here | Hier speichern | Sauvegarder ici | Guardar aquí | Salvar aqui |
| `save_done` | Saved: {slot} | Gespeichert: {slot} | Sauvegardé : {slot} | Guardado: {slot} | Salvo: {slot} |
| `save_action_delete_short` | Delete | Löschen | Supprimer | Borrar | Apagar |
| `save_where` | Story | Geschichte | Histoire | Historia | História |
| `save_who` | Playing as | Gespielt als | Vous jouez | Juegas como | Jogando como |
| `save_page` | Page {page} of {pages} | Seite {page} von {pages} | Page {page} sur {pages} | Página {page} de {pages} | Página {page} de {pages} |
| `save_prev` | Previous | Zurück | Précédent | Anterior | Anterior |
| `save_next` | Next | Weiter | Suivant | Siguiente | Próxima |
| `save_none` | No saves here yet | Noch keine Spielstände | Aucune sauvegarde ici | Aún no hay partidas | Nenhum jogo salvo ainda |
| `save_none_quick` | Quick save in the story, and the last ten are kept here. | Speichern Sie schnell in der Geschichte. Die letzten zehn bleiben hier. | Utilisez la sauvegarde rapide : les dix dernières sont gardées ici. | Usa el guardado rápido en la historia; aquí se conservan los diez últimos. | Use o salvamento rápido na história; os dez últimos ficam aqui. |
| `save_none_auto` | The game saves by itself at choices and when you leave. The last ten are kept here. | Das Spiel speichert bei Entscheidungen und beim Verlassen. Die letzten zehn bleiben hier. | Le jeu sauvegarde seul lors des choix et quand vous quittez. Les dix dernières sont gardées ici. | El juego guarda solo en las decisiones y al salir. Aquí se conservan los diez últimos. | O jogo salva sozinho nas escolhas e ao sair. Os dez últimos ficam aqui. |
| `place_bedroom` | Your bedroom | Ihr Zimmer | Votre chambre | Tu habitación | Seu quarto |
| `place_hallway` | Home hallway | Flur zu Hause | Couloir de la maison | Pasillo de casa | Corredor de casa |
| `place_kitchen` | Kitchen | Küche | Cuisine | Cocina | Cozinha |
| `place_school_gate` | School gates | Schultor | Portail de l'école | Puerta de la escuela | Portão da escola |
| `place_school_corridor` | School corridor | Schulflur | Couloir de l'école | Pasillo de la escuela | Corredor da escola |
| `place_classroom` | Your classroom | Ihr Klassenzimmer | Votre salle de classe | Tu aula | Sua sala de aula |
| `place_courtyard` | School courtyard | Schulhof | Cour de l'école | Patio de la escuela | Pátio da escola |
| `place_library` | School library | Schulbibliothek | Bibliothèque de l'école | Biblioteca de la escuela | Biblioteca da escola |
| `place_town_centre` | Town centre | Stadtzentrum | Centre-ville | Centro del pueblo | Centro da cidade |
| `place_park` | Riverside park | Park am Fluss | Parc au bord de l'eau | Parque junto al río | Parque à beira-rio |
| `place_forest` | Forest path | Waldweg | Sentier forestier | Sendero del bosque | Trilha da floresta |
| `place_forest_lake` | Forest Lake | Waldsee | Lac de la forêt | Lago del bosque | Lago da floresta |

## History, name, credits, saves (later changes)

| Key | English | German | French | Spanish | Portuguese |
|---|---|---|---|---|---|
| `save_place` | Location | Ort | Lieu | Lugar | Local |
| `save_state` | State | Zustand | État | Estado | Estado |
| `save_state_ok` | Ready to load | Kann geladen werden | Peut être chargée | Se puede cargar | Pode ser carregado |
| `save_state_newest` | Newest save | Neuester Spielstand | Sauvegarde la plus récente | Partida más reciente | Jogo salvo mais recente |
| `save_unknown` | Not recorded | Nicht vermerkt | Non enregistré | Sin registrar | Não registrado |
| `save_overwrite` | Overwrite save | Spielstand überschreiben | Écraser la sauvegarde | Sobrescribir partida | Substituir jogo salvo |
| `save_cant_load` | Load unavailable | Laden nicht möglich | Chargement impossible | No se puede cargar | Não é possível carregar |
| `save_failed` | {slot} couldn't be saved. What was there before is unchanged. | {slot} konnte nicht gespeichert werden. Was vorher da war, ist unverändert. | {slot} n'a pas pu être enregistrée. Ce qui s'y trouvait n'a pas changé. | No se pudo guardar: {slot}. Lo que había antes no ha cambiado. | Não foi possível salvar: {slot}. O que havia antes não mudou. |
| `save_delete_failed` | {slot} couldn't be deleted. | {slot} konnte nicht gelöscht werden. | {slot} n'a pas pu être supprimée. | No se pudo borrar: {slot}. | Não foi possível excluir: {slot}. |
| `hist_latest` | Back to latest | Zum Neuesten | Retour au plus récent | Volver a lo último | Voltar ao mais recente |
| `cr_dev` | Game development | Spielentwicklung | Développement du jeu | Desarrollo del juego | Desenvolvimento do jogo |
| `cr_art` | Artwork | Grafik | Illustrations | Arte | Arte |
| `cr_more` | More contributors | Weitere Mitwirkende | Autres contributions | Más colaboradores | Mais colaboradores |

## Unlocks and DLC

| Key | English | German | French | Spanish | Portuguese |
|---|---|---|---|---|---|
| `unlock_lost_title` | Your unlocks and settings couldn't be read | Freischaltungen und Einstellungen konnten nicht gelesen werden | Impossible de lire les contenus débloqués et les paramètres | No se pudieron leer los desbloqueos ni los ajustes | Não foi possível ler os desbloqueios e as configurações |
| `unlock_lost_body` | The file is damaged or comes from another computer, so the game started without them. Your saves are not affected. A copy was kept in the folder with your saves: {name} | Die Datei ist beschädigt oder stammt von einem anderen Computer. Das Spiel wurde deshalb ohne sie gestartet. Deine Spielstände sind nicht betroffen. Eine Kopie liegt im Ordner mit deinen Spielständen: {name} | Le fichier est endommagé ou vient d'un autre ordinateur : le jeu a donc démarré sans eux. Vos sauvegardes ne sont pas touchées. Une copie a été gardée dans le dossier de vos sauvegardes : {name} | El archivo está dañado o viene de otro ordenador, así que el juego ha empezado sin ellos. Tus partidas guardadas no se ven afectadas. Se ha guardado una copia en la carpeta de tus partidas: {name} | O arquivo está danificado ou veio de outro computador, por isso o jogo começou sem eles. Seus jogos salvos não foram afetados. Uma cópia foi guardada na pasta dos seus jogos salvos: {name} |
| `unlock_lost_no_copy_body` | The file is damaged or comes from another computer, so the game started without them. Your saves are not affected. No copy could be made, so unlocks and settings won't be saved until you start the game again. | Die Datei ist beschädigt oder stammt von einem anderen Computer. Das Spiel wurde deshalb ohne sie gestartet. Deine Spielstände sind nicht betroffen. Es konnte keine Kopie angelegt werden, daher werden Freischaltungen und Einstellungen bis zum nächsten Start nicht gespeichert. | Le fichier est endommagé ou vient d'un autre ordinateur : le jeu a donc démarré sans eux. Vos sauvegardes ne sont pas touchées. Aucune copie n'a pu être faite : les contenus débloqués et les paramètres ne seront pas enregistrés avant le prochain démarrage. | El archivo está dañado o viene de otro ordenador, así que el juego ha empezado sin ellos. Tus partidas guardadas no se ven afectadas. No se pudo hacer una copia, así que los desbloqueos y los ajustes no se guardarán hasta que vuelvas a iniciar el juego. | O arquivo está danificado ou veio de outro computador, por isso o jogo começou sem eles. Seus jogos salvos não foram afetados. Não foi possível fazer uma cópia, por isso os desbloqueios e as configurações não serão salvos até você iniciar o jogo de novo. |
| `unlock_part_title` | Some unlocks couldn't be read | Einige Freischaltungen konnten nicht gelesen werden | Certains contenus débloqués n'ont pas pu être lus | No se pudieron leer algunos desbloqueos | Não foi possível ler alguns desbloqueios |
| `unlock_part_body` | Nothing was erased, but they may be missing from the gallery, the music room or the inventory. | Es wurde nichts gelöscht, aber sie fehlen vielleicht in der Galerie, im Musikzimmer oder im Inventar. | Rien n'a été effacé, mais ils peuvent manquer dans la galerie, la salle de musique ou l'inventaire. | No se ha borrado nada, pero puede que falten en la galería, la sala de música o el inventario. | Nada foi apagado, mas eles podem faltar na galeria, na sala de música ou no inventário. |
| `dlc_coming_soon` | Coming soon | Demnächst | Bientôt disponible | Próximamente | Em breve |

## Prompts, pause menu, saves

| Key | English | German | French | Spanish | Portuguese |
|---|---|---|---|---|---|
| `pause_group_story` | Story | Geschichte | Histoire | Historia | História |
| `pause_group_game` | Game | Spiel | Jeu | Juego | Jogo |
| `confirm_quit_yes` | Quit game | Spiel beenden | Quitter le jeu | Salir del juego | Sair do jogo |
| `confirm_quit_no` | Keep playing | Weiterspielen | Continuer à jouer | Seguir jugando | Continuar jogando |
| `confirm_quit_body` | Unsaved progress will be lost. You can return to the game to save first. | Nicht gespeicherter Fortschritt geht verloren. Sie können zum Spiel zurückkehren und vorher speichern. | Toute progression non sauvegardée sera perdue. Vous pouvez revenir au jeu pour sauvegarder d’abord. | Se perderá el progreso que no hayas guardado. Puedes volver al juego y guardar antes. | Todo o progresso não salvo será perdido. Você pode voltar ao jogo e salvar antes. |
| `toast_added` | Item added | Gegenstand erhalten | Objet ajouté | Objeto añadido | Item adicionado |
| `toast_removed` | Item removed | Gegenstand entfernt | Objet retiré | Objeto retirado | Item removido |
| `st_reset_keep` | Your saves, unlocks, achievements, collectibles, DLC progress and interface language stay as they are. | Spielstände, Freischaltungen, Erfolge, Sammelobjekte, DLC-Fortschritt und die Sprache der Oberfläche bleiben unverändert. | Vos sauvegardes, éléments débloqués, succès, objets à collectionner, votre progression dans les DLC et la langue de l’interface ne changent pas. | Tus partidas guardadas, desbloqueos, logros, coleccionables, el progreso de los DLC y el idioma de la interfaz no cambian. | Seus jogos salvos, desbloqueios, conquistas, colecionáveis, o progresso das DLCs e o idioma da interface continuam como estão. |
| `st_reset_yes` | Reset settings | Zurücksetzen | Réinitialiser | Restablecer | Restaurar |
| `st_group_window_preview` | Live window preview | Live-Fenstervorschau | Aperçu de la fenêtre en direct | Vista previa de la ventana en directo | Prévia da janela ao vivo |
| `st_window_preview_line` | Good morning, sleepyhead. | Guten Morgen, Schlafmütze. | Bonjour, la marmotte. | Buenos días. ¿Has dormido bien? | Bom dia. Dormiu bem? |
| `st_high_contrast_on` | High-contrast interface is on | Hoher Kontrast ist eingeschaltet | Le contraste élevé est activé | El alto contraste está activado | O alto contraste está ativado |
| `st_listen_confirm` | Confirm new binding | Neue Belegung bestätigen | Confirmer la nouvelle attribution | Confirmar la nueva asignación | Confirmar a nova atribuição |
| `st_listen_current` | Current | Aktuell | Actuel | Actual | Atual |
| `st_listen_new` | New | Neu | Nouveau | Nuevo | Novo |
| `st_listen_others` | Other actions and bindings stay unchanged. | Andere Aktionen und Belegungen bleiben unverändert. | Les autres actions et attributions ne changent pas. | Las demás acciones y asignaciones no cambian. | As outras ações e atribuições não mudam. |
| `st_listen_press` | Press the button you want to assign. Nothing changes until you confirm the new binding. | Drücken Sie die Taste, die Sie zuweisen möchten. Nichts ändert sich, bevor Sie die neue Belegung bestätigen. | Appuyez sur le bouton à attribuer. Rien ne change avant que vous confirmiez la nouvelle attribution. | Pulsa el botón que quieras asignar. Nada cambia hasta que confirmes la nueva asignación. | Aperte o botão que você quer atribuir. Nada muda até você confirmar a nova atribuição. |
| `st_listen_waiting` | Waiting for input... | Warte auf Eingabe ... | En attente... | Esperando... | Aguardando... |
| `st_listen_left` | {n} seconds left | Noch {n} Sekunden | {n} secondes restantes | Quedan {n} segundos | {n} segundos restantes |
| `st_listen_left_one` | 1 second left | Noch 1 Sekunde | 1 seconde restante | Queda 1 segundo | 1 segundo restante |
| `name_panel` | Your name | Ihr Name | Votre nom | Tu nombre | Seu nome |
| `hist_title` | Dialogue backlog | Bisherige Dialoge | Dialogues précédents | Diálogos anteriores | Diálogos anteriores |
| `hist_below` | Latest entry below | Neuester Eintrag unten | Le plus récent en bas | Lo más reciente, abajo | Mais recente abaixo |
| `hist_hint` | Scroll to read previous lines. | Scrollen Sie, um frühere Zeilen zu lesen. | Faites défiler pour lire les répliques précédentes. | Desplázate para leer las líneas anteriores. | Role para ler as falas anteriores. |
| `hist_narration` | Narration | Erzählung | Narration | Narración | Narração |
| `pause_inventory` | Player Hub | Spieler-Hub | Espace joueur | Centro del jugador | Central do jogador |

## News and Extras

| Key | English | German | French | Spanish | Portuguese |
|---|---|---|---|---|---|
| `nw_latest` | Latest news | Neueste Beiträge | Dernières actualités | Últimas noticias | Últimas novidades |
| `nw_unread` | {count} unread | {count} ungelesen | Non lues : {count} | {count} sin leer | Não lidas: {count} |
| `nw_unread_word` | Unread | Ungelesen | Non lue | Sin leer | Não lida |
| `nw_new` | New | Neu | Nouveau | Nuevo | Novo |
| `nw_all` | All | Alle | Tout | Todo | Tudo |
| `nw_cat_update` | Updates | Updates | Mises à jour | Actualizaciones | Atualizações |
| `nw_cat_dev` | Dev notes | Entwicklung | Développement | Desarrollo | Desenvolvimento |
| `nw_cat_dlc` | DLC | DLC | DLC | DLC | DLC |
| `nw_mark_all` | Mark all as read | Alle als gelesen markieren | Tout marquer comme lu | Marcar todo como leído | Marcar tudo como lido |
| `nw_none` | No news yet | Noch keine Neuigkeiten | Pas encore d’actualités | Aún no hay noticias | Ainda não há novidades |
| `nw_none_body` | News will appear here when there is something to tell. | Sobald es etwas zu berichten gibt, steht es hier. | Les actualités apparaîtront ici dès qu’il y aura quelque chose à annoncer. | Las noticias aparecerán aquí cuando haya algo que contar. | As novidades aparecerão aqui quando houver algo para contar. |
| `nw_roadmap` | Roadmap | Fahrplan | Feuille de route | Hoja de ruta | Plano de lançamentos |
| `nw_roadmap_line` | The plan for the three chapters | Der Plan für die drei Kapitel | Le plan des trois chapitres | El plan de los tres capítulos | O plano dos três capítulos |
| `nw_roadmap_open` | View the roadmap | Fahrplan ansehen | Voir la feuille de route | Ver la hoja de ruta | Ver o plano |
| `nw_back` | Back to news | Zurück zu Neuigkeiten | Retour aux actualités | Volver a noticias | Voltar às novidades |
| `ex_open` | Open | Öffnen | Ouvrir | Abrir | Abrir |
| `ex_gallery` | Gallery | Galerie | Galerie | Galería | Galeria |
| `ex_gallery_line` | Pictures you have discovered in the story | Bilder, die Sie in der Geschichte entdeckt haben | Les images découvertes dans l’histoire | Imágenes que has descubierto en la historia | Imagens que você descobriu na história |
| `ex_gallery_open` | View gallery | Galerie ansehen | Voir la galerie | Ver galería | Ver galeria |
| `ex_dlc` | DLC library | DLC-Bibliothek | Bibliothèque de DLC | Biblioteca de DLC | Biblioteca de DLC |
| `ex_dlc_line` | More stories from Ellrijord | Weitere Geschichten aus Ellrijord | D’autres histoires d’Ellrijord | Más historias de Ellrijord | Mais histórias de Ellrijord |
| `ex_dlc_open` | Explore stories | Geschichten entdecken | Explorer les histoires | Explorar historias | Explorar histórias |
| `ex_vault` | Secrets Vault | Geheimnistresor | Coffre aux secrets | Bóveda de secretos | Cofre de segredos |
| `ex_vault_line` | Secret codes and what they unlocked | Geheimcodes und was sie freigeschaltet haben | Les codes secrets et ce qu’ils ont débloqué | Códigos secretos y lo que han desbloqueado | Códigos secretos e o que eles desbloquearam |
| `ex_vault_open` | Enter a code | Code eingeben | Saisir un code | Introducir un código | Digitar um código |
| `ex_ach` | Achievements | Erfolge | Succès | Logros | Conquistas |
| `ex_ach_line` | Milestones of your journey | Meilensteine Ihrer Reise | Les étapes de votre voyage | Los hitos de tu viaje | Os marcos da sua jornada |
| `ex_coll` | Collections | Sammlungen | Collections | Colecciones | Coleções |
| `ex_coll_line` | Treasures you have found | Schätze, die Sie gefunden haben | Les trésors que vous avez trouvés | Tesoros que has encontrado | Tesouros que você encontrou |
| `ex_char` | Characters | Charaktere | Personnages | Personajes | Personagens |
| `ex_char_line` | The people of Ellrijord | Die Menschen von Ellrijord | Les habitants d’Ellrijord | La gente de Ellrijord | As pessoas de Ellrijord |
| `ex_music` | Music room | Musikzimmer | Salle de musique | Sala de música | Sala de música |
| `ex_music_line` | Listen to the music of the game | Hören Sie die Musik des Spiels | Écoutez la musique du jeu | Escucha la música del juego | Ouça a música do jogo |
| `ex_credits` | Credits | Mitwirkende | Crédits | Créditos | Créditos |
| `ex_credits_line` | Everyone who made the game | Alle, die am Spiel mitgewirkt haben | Toutes les personnes qui ont créé le jeu | Todas las personas que hicieron el juego | Todas as pessoas que fizeram o jogo |
| `coll_title` | Treasures | Schätze | Trésors | Tesoros | Tesouros |
| `coll_found` | Found so far: {count} | Bisher gefunden: {count} | Trouvés jusqu’ici : {count} | Encontrados hasta ahora: {count} | Encontrados até agora: {count} |
| `coll_of` | {count} of {total} found | {count} von {total} gefunden | {count} sur {total} trouvés | {count} de {total} encontrados | {count} de {total} encontrados |
| `coll_one` | Treasure | Schatz | Trésor | Tesoro | Tesouro |
| `coll_missing` | Not found yet | Noch nicht gefunden | Pas encore trouvé | Aún no encontrado | Ainda não encontrado |
| `coll_later` | Coming later | Kommt später | Plus tard | Más adelante | Mais adiante |
| `coll_later_body` | There is nothing to find in this collection yet. | In dieser Sammlung gibt es noch nichts zu finden. | Il n’y a encore rien à trouver dans cette collection. | Aún no hay nada que encontrar en esta colección. | Ainda não há nada para encontrar nesta coleção. |
| `coll_plushies` | Tsuki's Plushies | Tsukis Plüschtiere | Les peluches de Tsuki | Los peluches de Tsuki | As pelúcias da Tsuki |
| `coll_picture_frames` | Picture Frames | Bilderrahmen | Cadres photo | Marcos de fotos | Porta-retratos |
| `coll_foxfire_paw_prints` | Foxfire Paw Prints | Fuchsfeuer-Pfotenabdrücke | Empreintes de feu follet | Huellas de fuego de zorro | Pegadas de fogo de raposa |
| `coll_dream_fragments` | Dream Fragments | Traumfragmente | Fragments de rêve | Fragmentos de sueños | Fragmentos de sonhos |
| `coll_mystic_relics` | Mystic Relics | Mystische Relikte | Reliques mystiques | Reliquias místicas | Relíquias místicas |
| `ch_year` | Year {year} | Jahrgang {year} | {year}e année | Año {year} | {year}º ano |
| `ch_traits` | Traits | Eigenschaften | Traits de caractère | Rasgos | Traços |
| `gl_kind` | Category | Kategorie | Catégorie | Categoría | Categoria |
| `gl_all` | All pictures | Alle Bilder | Toutes les images | Todas las imágenes | Todas as imagens |
| `gl_characters` | Characters | Charaktere | Personnages | Personajes | Personagens |
| `gl_gameplay` | Gameplay | Spielszenen | Scènes de jeu | Escenas del juego | Cenas do jogo |
| `gl_secret` | Secrets | Geheimnisse | Secrets | Secretos | Segredos |
| `gl_extra` | Extra | Extra | Extra | Extra | Extra |
| `gl_one_character` | Character picture | Charakterbild | Image de personnage | Imagen de personaje | Imagem de personagem |
| `gl_one_gameplay` | Gameplay picture | Bild aus dem Spiel | Image du jeu | Imagen del juego | Imagem do jogo |
| `gl_one_secret` | Secret picture | Geheimes Bild | Image secrète | Imagen secreta | Imagem secreta |
| `gl_one_extra` | Extra picture | Extrabild | Image supplémentaire | Imagen extra | Imagem extra |
| `gl_show_all` | All | Alle | Tout | Todo | Tudo |
| `gl_show_unlocked` | Unlocked | Freigeschaltet | Débloqué | Desbloqueado | Desbloqueado |
| `gl_show_locked` | Locked | Gesperrt | Verrouillé | Bloqueado | Bloqueado |
| `gl_count` | {count} of {total} unlocked | {count} von {total} freigeschaltet | {count} sur {total} débloquées | {count} de {total} desbloqueadas | {count} de {total} desbloqueadas |
| `gl_undiscovered` | Undiscovered | Unentdeckt | Non découverte | Sin descubrir | Não descoberta |
| `gl_locked_body` | You haven't found this picture yet. | Sie haben dieses Bild noch nicht gefunden. | Vous n’avez pas encore trouvé cette image. | Aún no has encontrado esta imagen. | Você ainda não encontrou esta imagem. |
| `gl_none` | No pictures yet | Noch keine Bilder | Pas encore d’images | Aún no hay imágenes | Ainda não há imagens |
| `gl_none_body` | The game has no pictures in this category yet. | In dieser Kategorie hat das Spiel noch keine Bilder. | Le jeu n’a pas encore d’images dans cette catégorie. | El juego aún no tiene imágenes en esta categoría. | O jogo ainda não tem imagens nesta categoria. |
| `gl_none_unlocked` | Nothing unlocked here yet | Hier ist noch nichts freigeschaltet | Rien n’est encore débloqué ici | Aún no hay nada desbloqueado aquí | Nada desbloqueado aqui ainda |
| `gl_none_locked` | Everything here is unlocked | Hier ist alles freigeschaltet | Tout est débloqué ici | Aquí todo está desbloqueado | Tudo aqui está desbloqueado |
| `gl_open` | View full screen | Im Vollbild ansehen | Voir en plein écran | Ver a pantalla completa | Ver em tela cheia |
| `gl_close` | Close | Schließen | Fermer | Cerrar | Fechar |
| `gl_of` | {number} of {total} | {number} von {total} | {number} sur {total} | {number} de {total} | {number} de {total} |
| `gl_missing` | This picture can't be shown. | Dieses Bild kann nicht angezeigt werden. | Cette image ne peut pas être affichée. | No se puede mostrar esta imagen. | Não é possível mostrar esta imagem. |
| `ach_title` | Hall of milestones | Halle der Meilensteine | Galerie des étapes | Salón de los hitos | Salão dos marcos |
| `ach_count` | {count} of {total} achievements unlocked | {count} von {total} Erfolgen freigeschaltet | {count} succès débloqués sur {total} | {count} de {total} logros desbloqueados | {count} de {total} conquistas desbloqueadas |
| `ach_unlocked` | Unlocked | Freigeschaltet | Débloqué | Desbloqueado | Desbloqueada |
| `ach_locked` | Locked | Gesperrt | Verrouillé | Bloqueado | Bloqueada |
| `ach_date` | Unlocked on {date} | Freigeschaltet am {date} | Débloqué le {date} | Desbloqueado el {date} | Desbloqueada em {date} |
| `ach_hidden` | Hidden achievement | Verborgener Erfolg | Succès caché | Logro oculto | Conquista oculta |
| `ach_hidden_body` | Its name and what it takes stay secret until you unlock it. | Name und Bedingung bleiben geheim, bis Sie ihn freischalten. | Son nom et sa condition restent secrets jusqu’à ce que vous le débloquiez. | Su nombre y lo que requiere son secretos hasta que lo desbloquees. | O nome e o que é preciso ficam em segredo até você desbloqueá-la. |
| `ach_later_body` | What this one takes hasn't been decided yet. It can't be earned at the moment. | Was dafür nötig ist, steht noch nicht fest. Dieser Erfolg ist derzeit nicht erreichbar. | Ses conditions ne sont pas encore fixées. Il ne peut pas être obtenu pour l’instant. | Aún no se ha decidido qué requiere. Por ahora no se puede conseguir. | Ainda não foi decidido o que é preciso. No momento, não é possível obtê-la. |
| `ach_none_unlocked` | No achievements unlocked yet | Noch keine Erfolge freigeschaltet | Aucun succès débloqué pour l’instant | Aún no has desbloqueado logros | Nenhuma conquista desbloqueada ainda |
| `ach_none_locked` | You have unlocked every achievement | Sie haben alle Erfolge freigeschaltet | Vous avez débloqué tous les succès | Has desbloqueado todos los logros | Você desbloqueou todas as conquistas |
| `ach_popup` | Achievement unlocked | Erfolg freigeschaltet | Succès débloqué | Logro desbloqueado | Conquista desbloqueada |
| `mu_kind_menu` | Menu | Menü | Menu | Menú | Menu |
| `mu_kind_story` | Story | Geschichte | Histoire | Historia | História |
| `mu_kind_dlc` | DLC | DLC | DLC | DLC | DLC |
| `mu_soundtrack` | Soundtrack | Soundtrack | Bande originale | Banda sonora | Trilha sonora |
| `mu_count` | {count} of {total} unlocked | {count} von {total} freigeschaltet | {count} sur {total} débloqués | {count} de {total} desbloqueadas | {count} de {total} desbloqueadas |
| `mu_nothing` | Nothing is playing | Es läuft nichts | Aucune lecture en cours | No suena nada | Nada está tocando |
| `mu_nothing_body` | Choose a track. | Wählen Sie ein Stück. | Choisissez un morceau. | Elige una pista. | Escolha uma faixa. |
| `mu_play` | Play | Abspielen | Lecture | Reproducir | Tocar |
| `mu_pause` | Pause | Pause | Pause | Pausar | Pausar |
| `mu_now` | Playing | Läuft | En lecture | Sonando | Tocando |
| `mu_paused` | Paused | Pausiert | En pause | En pausa | Pausada |
| `mu_shuffle_on` | Shuffle: on | Zufall: an | Aléatoire : activé | Aleatorio: activado | Aleatório: ligado |
| `mu_shuffle_off` | Shuffle: off | Zufall: aus | Aléatoire : désactivé | Aleatorio: desactivado | Aleatório: desligado |
| `mu_repeat_off` | Repeat: off | Wiederholen: aus | Répétition : désactivée | Repetir: desactivado | Repetir: desligado |
| `mu_repeat_all` | Repeat: all | Wiederholen: alle | Répétition : tout | Repetir: todas | Repetir: todas |
| `mu_repeat_one` | Repeat: this track | Wiederholen: dieses | Répétition : ce morceau | Repetir: esta pista | Repetir: esta faixa |
| `mu_volume` | Music volume | Musiklautstärke | Volume de la musique | Volumen de la música | Volume da música |
| `mu_seek` | Position in the track | Position im Stück | Position dans le morceau | Posición en la pista | Posição na faixa |
| `mu_locked` | Locked track | Gesperrtes Stück | Morceau verrouillé | Pista bloqueada | Faixa bloqueada |
| `mu_none` | There are no tracks here yet. | Hier gibt es noch keine Stücke. | Il n’y a pas encore de morceaux ici. | Aún no hay pistas aquí. | Ainda não há faixas aqui. |
| `mu_hint` | You will hear it in the story. | Sie hören es in der Geschichte. | Vous l’entendrez dans l’histoire. | La oirás en la historia. | Você a ouvirá na história. |
| `mu_hint_light` | Main menu in light mode | Hauptmenü im hellen Modus | Menu principal en mode clair | Menú principal en modo claro | Menu principal no modo claro |
| `mu_hint_dark` | Main menu in dark mode | Hauptmenü im dunklen Modus | Menu principal en mode sombre | Menú principal en modo oscuro | Menu principal no modo escuro |
| `mu_hint_twilight` | Main menu in twilight mode | Hauptmenü im Dämmerungsmodus | Menu principal en mode crépuscule | Menú principal en modo crepúsculo | Menu principal no modo crepúsculo |
| `dl_free` | Free DLC | Kostenlose DLCs | DLC gratuits | DLC gratuitos | DLC gratuitas |
| `dl_paid` | Paid DLC | Kaufbare DLCs | DLC payants | DLC de pago | DLC pagas |
| `dl_supporter` | Supporter DLC | Unterstützer-DLCs | DLC de soutien | DLC para mecenas | DLC de apoiadores |
| `dl_available` | Available | Verfügbar | Disponible | Disponible | Disponível |
| `dl_owned` | Owned | Im Besitz | Possédé | En tu poder | Adquirida |
| `dl_play` | Play | Spielen | Jouer | Jugar | Jogar |
| `dl_ask` | Play {name} now? | {name} jetzt spielen? | Jouer à {name} maintenant ? | ¿Jugar a {name} ahora? | Jogar {name} agora? |
| `dl_none` | There is nothing here yet | Hier gibt es noch nichts | Il n’y a encore rien ici | Aún no hay nada aquí | Ainda não há nada aqui |
| `sv_enter` | Enter a secret code | Geheimcode eingeben | Saisir un code secret | Introduce un código secreto | Digite um código secreto |
| `sv_line` | Unlock hidden content in Ellrijord. | Schalten Sie verborgene Inhalte in Ellrijord frei. | Débloquez du contenu caché d’Ellrijord. | Desbloquea contenido oculto de Ellrijord. | Desbloqueie conteúdo oculto de Ellrijord. |
| `sv_field` | Secret code | Geheimcode | Code secret | Código secreto | Código secreto |
| `sv_hint` | Enter your code… | Code eingeben … | Saisissez votre code… | Escribe tu código… | Digite seu código… |
| `sv_submit` | Submit code | Code einlösen | Valider le code | Canjear código | Resgatar código |
| `sv_known` | Known codes | Bekannte Codes | Codes connus | Códigos conocidos | Códigos conhecidos |
| `sv_known_line` | Discovered codes and their rewards. | Entdeckte Codes und ihre Belohnungen. | Codes découverts et leurs récompenses. | Códigos descubiertos y sus recompensas. | Códigos descobertos e suas recompensas. |
| `sv_unknown` | Not discovered yet | Noch nicht entdeckt | Pas encore découvert | Aún no descubierto | Ainda não descoberto |
| `sv_unknown_line` | Redeem the code to see it here. | Lösen Sie den Code ein, um ihn hier zu sehen. | Validez le code pour le voir ici. | Canjea el código para verlo aquí. | Resgate o código para vê-lo aqui. |
| `sv_redeemed` | Redeemed | Eingelöst | Validé | Canjeado | Resgatado |
| `sv_not_redeemed` | Not redeemed | Nicht eingelöst | Non validé | Sin canjear | Não resgatado |
| `sv_star_reward` | Secret gallery pictures | Geheime Galeriebilder | Images secrètes de la galerie | Imágenes secretas de la galería | Imagens secretas da galeria |
| `sv_music_reward` | All music tracks | Alle Musikstücke | Tous les morceaux de musique | Todas las pistas de música | Todas as faixas de música |
| `sv_star_done` | {count} secret pictures are unlocked. You can see them in the Gallery. | {count} geheime Bilder sind freigeschaltet. Sie finden sie in der Galerie. | {count} images secrètes sont débloquées. Vous pouvez les voir dans la galerie. | {count} imágenes secretas desbloqueadas. Puedes verlas en la galería. | {count} imagens secretas desbloqueadas. Você pode vê-las na galeria. |
| `sv_music_done` | All music tracks are unlocked. You can hear them in the Music room. | Alle Musikstücke sind freigeschaltet. Sie können sie im Musikzimmer hören. | Tous les morceaux sont débloqués. Vous pouvez les écouter dans la salle de musique. | Todas las pistas están desbloqueadas. Puedes oírlas en la sala de música. | Todas as faixas estão desbloqueadas. Você pode ouvi-las na sala de música. |
| `sv_wrong` | That code isn't valid. Check the spelling and try again. | Dieser Code ist ungültig. Prüfen Sie die Schreibweise und versuchen Sie es erneut. | Ce code n’est pas valide. Vérifiez l’orthographe et réessayez. | Ese código no es válido. Revisa cómo está escrito e inténtalo de nuevo. | Esse código não é válido. Confira a grafia e tente de novo. |
| `sv_empty` | Enter a code first. | Geben Sie zuerst einen Code ein. | Saisissez d’abord un code. | Primero escribe un código. | Digite um código primeiro. |
| `st_kn_left` | Left | Links | Gauche | Izquierda | Esquerda |
| `st_kn_right` | Right | Rechts | Droite | Derecha | Direita |

## Player Hub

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
| `hub_map` | Map | Karte | Carte | Mapa | Mapa |
| `hub_open_map` | Open map | Karte öffnen | Ouvrir la carte | Abrir el mapa | Abrir o mapa |
| `hub_view_map` | View map | Karte ansehen | Voir la carte | Ver el mapa | Ver o mapa |
| `hub_house` | Kuzunoha house | Haus Kuzunoha | Maison Kuzunoha | Casa Kuzunoha | Casa Kuzunoha |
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

## Free roam, map, Day 1, PC

| Key | English | German | French | Spanish | Portuguese |
|---|---|---|---|---|---|
| `wr_back` | Back | Zurück | Retour | Volver | Voltar |
| `wr_map` | Map | Karte | Carte | Mapa | Mapa |
| `wr_wait` | Wait | Warten | Attendre | Esperar | Esperar |
| `wr_help` | Help | Hilfe | Aide | Ayuda | Ajuda |
| `wr_menu` | Menu | Menü | Menu | Menú | Menu |
| `wr_around` | Around you | Um Sie herum | Autour de vous | A tu alrededor | Ao seu redor |
| `wr_whos_here` | Who’s here | Wer ist hier | Qui est là | Quién está aquí | Quem está aqui |
| `wr_quiet` | A quiet moment. | Ein ruhiger Moment. | Un moment de calme. | Un momento de calma. | Um momento de calma. |
| `wr_talk` | Talk to {name} | Mit {name} sprechen | Parler à {name} | Hablar con {name} | Falar com {name} |
| `wr_talk_time` | A new conversation takes 10 minutes. | Ein neues Gespräch dauert 10 Minuten. | Une nouvelle conversation prend 10 minutes. | Una conversación nueva lleva 10 minutos. | Uma nova conversa leva 10 minutos. |
| `wr_pc` | PC | PC | PC | PC | PC |
| `wr_use_pc` | Use your PC | PC benutzen | Utiliser votre PC | Usar tu PC | Usar o PC |
| `wr_dresser` | Dresser | Kommode | Commode | Cómoda | Cômoda |
| `wr_rest` | Bed / Rest | Bett / Ausruhen | Lit / Repos | Cama / Descansar | Cama / Descansar |
| `wr_bed` | Bed | Bett | Lit | Cama | Cama |
| `wr_desk` | Desk | Schreibtisch | Bureau | Escritorio | Escrivaninha |
| `wr_door` | Door | Tür | Porte | Puerta | Porta |
| `wr_room_door` | Bedroom door | Zimmertür | Porte de la chambre | Puerta de la habitación | Porta do quarto |
| `wr_look` | Look around | Umsehen | Regarder autour | Mirar alrededor | Olhar ao redor |
| `wr_look_frame` | Look at the small frame | Den kleinen Rahmen ansehen | Regarder le petit cadre | Mirar el marco pequeño | Olhar a pequena moldura |
| `wr_look_wardrobe` | Something beside the wardrobe | Etwas neben dem Schrank | Quelque chose près de l’armoire | Algo junto al armario | Algo ao lado do guarda-roupa |
| `wr_breakfast` | Breakfast · 15 min | Frühstück · 15 Min. | Petit-déjeuner · 15 min | Desayuno · 15 min | Café da manhã · 15 min |
| `wr_class_morning` | Attend morning classes | Am Vormittagsunterricht teilnehmen | Suivre les cours du matin | Asistir a las clases de la mañana | Assistir às aulas da manhã |
| `wr_class_afternoon` | Attend afternoon classes | Am Nachmittagsunterricht teilnehmen | Suivre les cours de l’après-midi | Asistir a las clases de la tarde | Assistir às aulas da tarde |
| `wr_fish` | Cast a line | Angel auswerfen | Lancer la ligne | Lanzar el sedal | Lançar a linha |
| `wr_fish_journal` | Fishing journal | Angeltagebuch | Carnet de pêche | Diario de pesca | Diário de pesca |
| `wr_locked` | Locked | Gesperrt | Verrouillé | Bloqueado | Bloqueado |
| `wr_why_bulletin` | Check the school bulletin on your PC to unlock this place. | Lesen Sie den Schulaushang auf Ihrem PC, um diesen Ort freizuschalten. | Consultez le bulletin de l’école sur votre PC pour débloquer ce lieu. | Consulta el boletín escolar en tu PC para desbloquear este lugar. | Confira o boletim escolar no seu PC para desbloquear este lugar. |
| `wr_why_forest` | The forest path is closed. | Der Waldweg ist gesperrt. | Le sentier forestier est fermé. | El sendero del bosque está cerrado. | A trilha da floresta está fechada. |
| `wr_why_hours` | Open from {opens} to {closes}. | Geöffnet von {opens} bis {closes} Uhr. | Ouvert de {opens} à {closes}. | Abierto de {opens} a {closes}. | Aberto das {opens} às {closes}. |
| `wt_guide` | Mini Tsuki | Mini-Tsuki | Mini Tsuki | Mini Tsuki | Mini Tsuki |
| `wt_step` | Step {count} of {total} | Schritt {count} von {total} | Étape {count} sur {total} | Paso {count} de {total} | Passo {count} de {total} |
| `wt_skip` | Skip tutorial | Tutorial überspringen | Passer le tutoriel | Omitir el tutorial | Pular o tutorial |
| `wt_next` | Next | Weiter | Suivant | Siguiente | Próximo |
| `wt_go` | Let’s go! | Los geht’s! | C’est parti ! | ¡Vamos! | Vamos lá! |
| `wt_welcome` | Morning! Mini Tsuki reporting for guide duty. I’ll show you the useful buttons, then you can explore for yourself. | Morgen! Mini-Tsuki meldet sich zum Dienst. Ich zeige dir die nützlichen Knöpfe, dann kannst du selbst losziehen. | Bonjour ! Mini Tsuki, à ton service. Je te montre les boutons utiles, puis tu pourras explorer par toi-même. | ¡Buenos días! Mini Tsuki se presenta como guía. Te enseño los botones útiles y luego podrás explorar por tu cuenta. | Bom dia! Mini Tsuki se apresentando como guia. Vou mostrar os botões úteis e depois você explora por conta própria. |
| `wt_map` | The Map button is up there. Open it! You can travel to unlocked places and see which ones are open right now. | Der Knopf „Karte“ ist da oben. Öffne sie! Du kannst zu freigeschalteten Orten reisen und siehst, welche gerade geöffnet sind. | Le bouton Carte est là-haut. Ouvre-la ! Tu peux te rendre dans les lieux débloqués et voir lesquels sont ouverts en ce moment. | El botón Mapa está ahí arriba. ¡Ábrelo! Puedes viajar a los lugares desbloqueados y ver cuáles están abiertos ahora. | O botão Mapa está ali em cima. Abra! Você pode ir aos lugares desbloqueados e ver quais estão abertos agora. |
| `wt_inventory` | Now open your {hub}. Your inventory, quests, collectibles and character notes are all in there. Come back when you’ve had a look! | Öffne jetzt „{hub}“. Dein Inventar, deine Aufgaben, Sammelstücke und Notizen zu den Figuren sind alle dort. Komm zurück, wenn du dich umgesehen hast! | Ouvre maintenant « {hub} ». Ton inventaire, tes quêtes, tes trouvailles et tes notes sur les personnages y sont. Reviens quand tu auras jeté un œil ! | Ahora abre «{hub}». Ahí están tu inventario, tus misiones, tus coleccionables y tus notas de personajes. ¡Vuelve cuando hayas echado un vistazo! | Agora abra “{hub}”. Seu inventário, missões, colecionáveis e notas de personagens estão todos lá. Volte quando tiver dado uma olhada! |
| `wt_pc` | Your PC is on the desk. Click the desk or the PC button to use it. Check the school bulletin while you’re there! | Dein PC steht auf dem Schreibtisch. Klicke auf den Schreibtisch oder auf den Knopf „PC“, um ihn zu benutzen. Schau dabei gleich in den Schulaushang! | Ton PC est sur le bureau. Clique sur le bureau ou sur le bouton PC pour l’utiliser. Profites-en pour lire le bulletin de l’école ! | Tu PC está en el escritorio. Haz clic en el escritorio o en el botón PC para usarlo. ¡Y de paso, mira el boletín escolar! | Seu PC está na escrivaninha. Clique na escrivaninha ou no botão PC para usá-lo. Aproveite e confira o boletim escolar! |
| `wt_time` | Keep an eye on the clock. Looking around and opening menus takes no time. Travelling, chatting and other activities do. People move as the day goes on! | Behalte die Uhr im Auge. Umsehen und Menüs kosten keine Zeit. Reisen, Plaudern und andere Dinge schon. Im Laufe des Tages wechseln die Leute den Ort! | Garde un œil sur l’heure. Regarder autour de toi et ouvrir les menus ne prend pas de temps. Te déplacer, discuter et les autres activités, si. Les gens bougent au fil de la journée ! | No pierdas de vista el reloj. Mirar alrededor y abrir menús no gasta tiempo. Viajar, charlar y otras actividades, sí. ¡La gente se mueve a lo largo del día! | Fique de olho no relógio. Olhar ao redor e abrir menus não gasta tempo. Viajar, conversar e outras atividades gastam. As pessoas mudam de lugar ao longo do dia! |
| `wt_door` | Try the bedroom door, or the {place} button below. Rooms in the same area are free to move between. | Probiere die Zimmertür aus oder den Knopf „{place}“ unten. Zwischen Räumen im selben Bereich zu wechseln, kostet keine Zeit. | Essaie la porte de la chambre, ou le bouton « {place} » en bas. Passer d’une pièce à l’autre dans une même zone ne prend pas de temps. | Prueba la puerta de la habitación o el botón «{place}» de abajo. Moverse entre salas de la misma zona no gasta tiempo. | Experimente a porta do quarto ou o botão “{place}” abaixo. Andar entre cômodos da mesma área não gasta tempo. |
| `wt_finish` | That’s it! Use Map to head out, Wait to pass time, and Help if you need me again. Try breakfast with Mum before school. Off you go! | Das war’s! Mit „Karte“ ziehst du los, mit „Warten“ vergeht Zeit, und „Hilfe“ holt mich zurück. Frühstücke doch mit Mama vor der Schule. Ab mit dir! | Et voilà ! Carte pour sortir, Attendre pour passer le temps, et Aide si tu as encore besoin de moi. Pourquoi pas un petit-déjeuner avec Maman avant l’école ? Allez, file ! | ¡Eso es todo! Mapa para salir, Esperar para dejar pasar el tiempo y Ayuda si me necesitas otra vez. ¿Qué tal desayunar con mamá antes de clase? ¡En marcha! | É isso! Mapa para sair, Esperar para passar o tempo e Ajuda se precisar de mim de novo. Que tal tomar café com a mamãe antes da escola? Pode ir! |
| `tm_title` | Midgard — Town Map | Midgard — Stadtkarte | Midgard — Carte de la ville | Midgard — Mapa del pueblo | Midgard — Mapa da cidade |
| `tm_here` | You are here | Sie sind hier | Vous êtes ici | Estás aquí | Você está aqui |
| `tm_until` | Open until {time} | Geöffnet bis {time} Uhr | Ouvert jusqu’à {time} | Abierto hasta las {time} | Aberto até {time} |
| `tm_opens` | Closed · opens {time} | Geschlossen · öffnet {time} Uhr | Fermé · ouvre à {time} | Cerrado · abre a las {time} | Fechado · abre às {time} |
| `tm_always` | Always open | Immer offen | Toujours ouvert | Siempre abierto | Sempre aberto |
| `tm_minutes` | {count} min | {count} Min. | {count} min | {count} min | {count} min |
| `tm_away` | {count} minutes away | {count} Minuten entfernt | à {count} minutes | a {count} minutos | a {count} minutos |
| `tm_free` | Free | Sofort | Immédiat | Inmediato | Imediato |
| `tm_travel` | Travel to {place} | Nach „{place}“ reisen | Aller à : {place} | Viajar a: {place} | Viajar para: {place} |
| `tm_tutorial` | Have a look, then close the map to continue your tutorial. | Sehen Sie sich um und schließen Sie dann die Karte, um das Tutorial fortzusetzen. | Jetez un œil, puis fermez la carte pour continuer le tutoriel. | Echa un vistazo y luego cierra el mapa para continuar el tutorial. | Dê uma olhada e depois feche o mapa para continuar o tutorial. |
| `wa_title` | Take a moment | Einen Moment verweilen | Prendre un moment | Tomarse un momento | Fazer uma pausa |
| `wa_body` | It is {time}. People may move while you wait. | Es ist {time} Uhr. Während Sie warten, können die Leute den Ort wechseln. | Il est {time}. Les gens peuvent se déplacer pendant que vous attendez. | Son las {time}. La gente puede moverse mientras esperas. | São {time}. As pessoas podem mudar de lugar enquanto você espera. |
| `wa_late` | It is {time}. It is too late to wait any longer. You can sleep in your bedroom. | Es ist {time} Uhr. Zum Warten ist es zu spät. In Ihrem Zimmer können Sie schlafen. | Il est {time}. Il est trop tard pour attendre encore. Vous pouvez dormir dans votre chambre. | Son las {time}. Es demasiado tarde para seguir esperando. Puedes dormir en tu habitación. | São {time}. É tarde demais para esperar mais. Você pode dormir no seu quarto. |
| `wa_15` | 15 minutes | 15 Minuten | 15 minutes | 15 minutos | 15 minutos |
| `wa_60` | One hour | Eine Stunde | Une heure | Una hora | Uma hora |
| `wa_next` | The next part of the day | Bis zum nächsten Tagesabschnitt | Le moment suivant de la journée | La siguiente parte del día | A próxima parte do dia |
| `wa_until` | until {time} | bis {time} Uhr | jusqu’à {time} | hasta las {time} | até {time} |
| `hl_title` | Mini Tsuki’s reminders | Mini-Tsukis Merkzettel | Les rappels de Mini Tsuki | Recordatorios de Mini Tsuki | Lembretes da Mini Tsuki |
| `hl_save` | Save and load through the pause menu at any time. | Speichern und laden können Sie jederzeit im Pausenmenü. | Sauvegardez et chargez à tout moment depuis le menu pause. | Guarda y carga en cualquier momento desde el menú de pausa. | Salve e carregue a qualquer momento pelo menu de pausa. |
| `hl_map` | Travel to unlocked, open places. Different areas take 15 minutes; nearby rooms are free. | Reisen Sie zu freigeschalteten, geöffneten Orten. Andere Gebiete kosten 15 Minuten, Räume in der Nähe keine Zeit. | Rejoignez les lieux débloqués et ouverts. Changer de zone prend 15 minutes ; les pièces proches, aucune. | Viaja a lugares desbloqueados y abiertos. Cambiar de zona lleva 15 minutos; las salas cercanas, nada. | Vá a lugares desbloqueados e abertos. Mudar de área leva 15 minutos; cômodos próximos não gastam tempo. |
| `hl_hub` | Inventory, quests, collectibles and character notes. | Inventar, Aufgaben, Sammelstücke und Notizen zu den Figuren. | Inventaire, quêtes, trouvailles et notes sur les personnages. | Inventario, misiones, coleccionables y notas de personajes. | Inventário, missões, colecionáveis e notas de personagens. |
| `hl_wait` | Pass time. New conversations take 10 minutes. Menus and looking around take no time. | Lassen Sie Zeit vergehen. Neue Gespräche dauern 10 Minuten. Menüs und Umsehen kosten keine Zeit. | Faites passer le temps. Une nouvelle conversation prend 10 minutes. Les menus et regarder autour ne prennent pas de temps. | Deja pasar el tiempo. Una conversación nueva lleva 10 minutos. Los menús y mirar alrededor no gastan tiempo. | Passe o tempo. Uma nova conversa leva 10 minutos. Menus e olhar ao redor não gastam tempo. |
| `hl_people` | People | Leute | Les gens | Personas | Pessoas |
| `hl_people_body` | They follow their own routines. Check your PC to see where they usually go. | Sie haben ihren eigenen Tagesablauf. Auf Ihrem PC sehen Sie, wo sie meistens sind. | Chacun suit sa propre routine. Consultez votre PC pour voir où ils vont d’habitude. | Siguen sus propias rutinas. Mira en tu PC adónde suelen ir. | Cada um segue a própria rotina. Veja no seu PC aonde costumam ir. |
| `hl_class` | Classes | Unterricht | Les cours | Clases | Aulas |
| `hl_class_body` | Attend classes from your classroom. | Am Unterricht nehmen Sie in Ihrem Klassenzimmer teil. | Suivez les cours depuis votre salle de classe. | Asiste a clase desde tu aula. | Assista às aulas na sua sala. |
| `hl_home` | At home | Zu Hause | À la maison | En casa | Em casa |
| `hl_home_body` | Click the desk, door, dresser, bed or small collectibles. You can sleep in your bedroom from 21:00. | Klicken Sie auf Schreibtisch, Tür, Kommode, Bett oder kleine Sammelstücke. Ab 21:00 Uhr können Sie in Ihrem Zimmer schlafen. | Cliquez sur le bureau, la porte, la commode, le lit ou les petits objets. Vous pouvez dormir dans votre chambre dès 21:00. | Haz clic en el escritorio, la puerta, la cómoda, la cama o los pequeños coleccionables. Puedes dormir en tu habitación desde las 21:00. | Clique na escrivaninha, na porta, na cômoda, na cama ou nos pequenos colecionáveis. Você pode dormir no quarto a partir das 21:00. |
| `hl_replay` | Replay tutorial | Tutorial wiederholen | Revoir le tutoriel | Repetir el tutorial | Rever o tutorial |
| `pp_new_quest` | New quest | Neue Aufgabe | Nouvelle quête | Misión nueva | Nova missão |
| `pp_new_routes` | New routes available | Neue Wege verfügbar | Nouveaux chemins disponibles | Nuevas rutas disponibles | Novos caminhos disponíveis |
| `pp_plushie` | Plushie found | Plüschtier gefunden | Peluche trouvée | Peluche encontrado | Pelúcia encontrada |
| `pp_routes_title` | Library and Riverside Park | Bibliothek und Park am Fluss | Bibliothèque et parc au bord de l’eau | Biblioteca y parque junto al río | Biblioteca e parque à beira-rio |
| `pp_routes_body` | You can reach the library through the school corridor and the park from your map. | Die Bibliothek erreichen Sie über den Schulflur, den Park über Ihre Karte. | La bibliothèque est accessible par le couloir de l’école, et le parc depuis votre carte. | Puedes llegar a la biblioteca por el pasillo de la escuela y al parque desde tu mapa. | Você chega à biblioteca pelo corredor da escola e ao parque pelo mapa. |
| `pp_secret` | You’ve discovered a secret | Sie haben ein Geheimnis entdeckt | Vous avez découvert un secret | Has descubierto un secreto | Você descobriu um segredo |
| `pp_secret_body` | It has been added to your gallery. | Es wurde Ihrer Galerie hinzugefügt. | Il a été ajouté à votre galerie. | Se ha añadido a tu galería. | Ele foi adicionado à sua galeria. |
| `pp_continue` | Continue | Weiter | Continuer | Continuar | Continuar |
| `pc_app_bulletin` | School bulletin | Schulaushang | Bulletin de l’école | Boletín escolar | Boletim escolar |
| `pc_app_routine` | Daily routines | Tagesabläufe | Routines du jour | Rutinas diarias | Rotinas diárias |
| `pc_app_journal` | Journal | Tagebuch | Journal | Diario | Diário |
| `pc_app_minigames` | Minigames | Minispiele | Mini-jeux | Minijuegos | Minijogos |
| `pc_app_personalise` | Wallpaper | Hintergrund | Fond d’écran | Fondo | Papel de parede |
| `pc_shut` | Shut down | Herunterfahren | Éteindre | Apagar | Desligar |
| `pc_shut_say` | Shut down and return to the room | Herunterfahren und ins Zimmer zurückkehren | Éteindre et revenir dans la chambre | Apagar y volver a la habitación | Desligar e voltar ao quarto |
| `pc_minimise` | Minimise: {app} | Minimieren: {app} | Réduire : {app} | Minimizar: {app} | Minimizar: {app} |
| `pc_close` | Close: {app} | Schließen: {app} | Fermer : {app} | Cerrar: {app} | Fechar: {app} |
| `pc_is_active` | In front | Im Vordergrund | Au premier plan | En primer plano | Em primeiro plano |
| `pc_is_open` | Open | Geöffnet | Ouvert | Abierto | Aberto |
| `pc_is_small` | Minimised | Minimiert | Réduit | Minimizado | Minimizado |
| `pc_bl_title` | New term notices | Aushänge zum neuen Schuljahr | Annonces de la rentrée | Avisos del nuevo curso | Avisos do novo período |
| `pc_bl_body` | The school library is open before and after classes. The riverside park path has reopened following maintenance. | Die Schulbibliothek ist vor und nach dem Unterricht geöffnet. Der Weg im Park am Fluss ist nach Wartungsarbeiten wieder offen. | La bibliothèque de l’école est ouverte avant et après les cours. Le chemin du parc au bord de l’eau a rouvert après des travaux d’entretien. | La biblioteca de la escuela abre antes y después de las clases. El camino del parque junto al río ha reabierto tras las obras de mantenimiento. | A biblioteca da escola abre antes e depois das aulas. O caminho do parque à beira-rio reabriu após a manutenção. |
| `pc_bl_hours` | School hours | Schulzeiten | Horaires de l’école | Horario escolar | Horário escolar |
| `pc_bl_hours_body` | Morning classes end at 12:00. Lunch is 12:00–13:00; afternoon classes end at 15:00. | Der Vormittagsunterricht endet um 12:00 Uhr. Mittagspause ist von 12:00 bis 13:00 Uhr, der Nachmittagsunterricht endet um 15:00 Uhr. | Les cours du matin finissent à 12:00. Pause déjeuner de 12:00 à 13:00 ; les cours de l’après-midi finissent à 15:00. | Las clases de la mañana terminan a las 12:00. El almuerzo es de 12:00 a 13:00; las clases de la tarde terminan a las 15:00. | As aulas da manhã terminam às 12:00. O almoço é das 12:00 às 13:00; as aulas da tarde terminam às 15:00. |
| `pc_bl_read` | Read notice · 5 min | Aushang lesen · 5 Min. | Lire l’annonce · 5 min | Leer el aviso · 5 min | Ler o aviso · 5 min |
| `pc_bl_done` | Read. The library and park are available on your routes. | Gelesen. Bibliothek und Park sind jetzt erreichbar. | Lu. La bibliothèque et le parc sont maintenant accessibles. | Leído. Ya puedes ir a la biblioteca y al parque. | Lido. Agora você pode ir à biblioteca e ao parque. |
| `pc_rt_title` | {name}’s usual day | Ein üblicher Tag: {name} | Journée habituelle : {name} | Un día normal: {name} | Um dia comum: {name} |
| `pc_rt_note` | A little planning makes it easier to cross paths. | Mit etwas Planung läuft man sich leichter über den Weg. | Avec un peu d’organisation, on se croise plus facilement. | Con un poco de planificación es más fácil coincidir. | Com um pouco de planejamento, fica mais fácil se encontrar. |
| `pc_jr_title` | A few things to remember | Ein paar Dinge zum Merken | Quelques choses à retenir | Algunas cosas que recordar | Algumas coisas para lembrar |
| `pc_mg_title` | A little time to play | Ein wenig Zeit zum Spielen | Un peu de temps pour jouer | Un rato para jugar | Um tempinho para jogar |
| `pc_mg_body` | Visit your game library to choose a game, check the instructions, or try another difficulty. | Wählen Sie in Ihrer Spielesammlung ein Spiel aus, lesen Sie die Anleitung oder probieren Sie eine andere Schwierigkeit. | Dans votre ludothèque, choisissez un jeu, lisez les règles ou essayez une autre difficulté. | En tu biblioteca de juegos puedes elegir un juego, leer las instrucciones o probar otra dificultad. | Na sua biblioteca de jogos, escolha um jogo, leia as instruções ou experimente outra dificuldade. |
| `pc_mg_open` | Open game library | Spielesammlung öffnen | Ouvrir la ludothèque | Abrir la biblioteca de juegos | Abrir a biblioteca de jogos |
| `pc_mg_later` | Minigames are available after the tutorial, from Day 2. | Minispiele gibt es nach dem Tutorial, ab Tag 2. | Les mini-jeux sont disponibles après le tutoriel, dès le jour 2. | Los minijuegos están disponibles después del tutorial, desde el día 2. | Os minijogos ficam disponíveis depois do tutorial, a partir do dia 2. |
| `pc_wp_title` | Desktop wallpaper | Desktop-Hintergrund | Fond d’écran du bureau | Fondo de escritorio | Papel de parede da área de trabalho |
| `pc_wp_body` | Choose a view for your own little corner of Ellrijord. | Wählen Sie eine Aussicht für Ihre eigene kleine Ecke von Ellrijord. | Choisissez une vue pour votre petit coin d’Ellrijord. | Elige una vista para tu rinconcito de Ellrijord. | Escolha uma vista para o seu cantinho de Ellrijord. |
| `pc_wp_daylight` | Daylight | Tageslicht | Lumière du jour | Luz del día | Luz do dia |
| `pc_wp_daylight_body` | A little sunlight, a quiet lake, a fresh beginning. | Ein wenig Sonne, ein stiller See, ein neuer Anfang. | Un peu de soleil, un lac paisible, un nouveau départ. | Un poco de sol, un lago tranquilo, un nuevo comienzo. | Um pouco de sol, um lago tranquilo, um novo começo. |
| `pc_wp_twilight` | Twilight | Dämmerung | Crépuscule | Crepúsculo | Crepúsculo |
| `pc_wp_twilight_body` | The last warm light, before the stars come out. | Das letzte warme Licht, bevor die Sterne aufgehen. | La dernière lueur chaude, avant les étoiles. | La última luz cálida antes de que salgan las estrellas. | A última luz quente antes de as estrelas surgirem. |
| `pc_wp_moonlight` | Moonlight | Mondlicht | Clair de lune | Luz de luna | Luar |
| `pc_wp_moonlight_body` | Moonlit water and a moment of stillness. | Wasser im Mondschein und ein Moment der Stille. | L’eau sous la lune et un instant de calme. | Agua bajo la luna y un momento de quietud. | Água ao luar e um momento de quietude. |
| `pc_wp_current` | Your current wallpaper. | Ihr aktueller Hintergrund. | Votre fond d’écran actuel. | Tu fondo actual. | Seu papel de parede atual. |
| `pc_wp_preview` | Preview only. Apply to change your desktop. | Nur eine Vorschau. Übernehmen Sie sie, um den Desktop zu ändern. | Simple aperçu. Appliquez-le pour changer votre bureau. | Solo es una vista previa. Aplícala para cambiar el escritorio. | É só uma prévia. Aplique para mudar sua área de trabalho. |
| `pc_wp_apply` | Apply wallpaper | Hintergrund übernehmen | Appliquer le fond | Aplicar el fondo | Aplicar papel de parede |
| `pc_wp_applied` | Applied | Übernommen | Appliqué | Aplicado | Aplicado |
| `pc_wp_chosen` | Selected | Ausgewählt | Sélectionné | Seleccionado | Selecionado |
| `coll_available` | Available in this version: {count} of {total} planned. | In dieser Version verfügbar: {count} von {total} geplanten. | Disponible dans cette version : {count} sur un total prévu de {total}. | Disponible en esta versión: {count} de un total previsto de {total}. | Disponível nesta versão: {count} de um total previsto de {total}. |

## Minigames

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

## Controller, keyboard, start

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
| `kb_shift` | Shift | Groß | Maj | Mayús | Shift |
| `kb_space` | Space | Leer | Espace | Espacio | Espaço |
| `kb_delete` | Delete | Löschen | Effacer | Borrar | Apagar |
| `kb_done` | Done | Fertig | Terminé | Listo | Pronto |
| `kb_symbols` | Symbols | Zeichen | Symboles | Símbolos | Símbolos |
| `kb_letters` | Letters | Buchstaben | Lettres | Letras | Letras |
| `kb_left` | Move left in the text | Im Text nach links | Aller à gauche dans le texte | Ir a la izquierda en el texto | Ir para a esquerda no texto |
| `kb_right` | Move right in the text | Im Text nach rechts | Aller à droite dans le texte | Ir a la derecha en el texto | Ir para a direita no texto |
| `start_any` | Press any button to continue | Drücken Sie eine beliebige Taste | Appuyez sur n’importe quel bouton pour continuer | Pulsa cualquier botón para continuar | Pressione qualquer botão para continuar |
| `dl_not_owned` | You don’t own this DLC. | Dieser DLC gehört Ihnen nicht. | Vous ne possédez pas ce DLC. | No tienes este DLC. | Você não tem este DLC. |
| `qm_skipping` | Skipping | Wird übersprungen | Passage rapide | Saltando | Pulando |
| `st_key_roam_inventory` | Open the Player Hub | Spieler-Hub öffnen | Ouvrir l’Espace joueur | Abrir el Centro del jugador | Abrir a Central do jogador |
