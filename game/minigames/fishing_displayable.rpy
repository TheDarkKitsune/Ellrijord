# Rendering and input adapter. The simulation lives in fishing_model.rpy.
init -1 python:
    import pygame as fishing_pygame

    ELL_FISHING_AUDIO = {
        "hook": "audio/fishing/hook.ogg", "catch": "audio/fishing/catch.ogg",
        "hurt": "audio/fishing/hurt.ogg", "rare": "audio/fishing/rare.ogg",
        "bait": "audio/fishing/bait.ogg", "omen": "audio/fishing/omen.ogg",
    }

    class EllFishingDisplayable(renpy.Displayable):
        def __init__(self, period="day", rod="wooden", **kwargs):
            super(EllFishingDisplayable, self).__init__(**kwargs)
            self.model = EllFishingModel(period, rod)
            self.last_st = None
            self.cache = {}
            self.text_cache = {}
            self.keys = {}              # what is held down now, and which way it moves the hook: -1 up, 1 down
            self.steered = False        # the hook was last moved without the mouse, and stays where it was left
            self.shown = None           # what the screen shows of the session; it is drawn again when this changes
            self.background = Transform("images/minigames/fishing/backgrounds/" + period + ".png", xysize=(1920, 1080))
            self.shade = Solid("#0d052a99", xysize=(1920, 778))

        def set_pause(self, value=True):
            self.model.paused = value
            self.last_st = None
            # A key that is still held down moves on with its next repeat.
            self.keys = {}
            renpy.redraw(self, 0)

        def abandon(self):
            self.model.finish("abandoned")
            return self.model.result()

        def leave(self):
            renpy.end_interaction(self.abandon())

        def sprite(self, path, size, direction=1, phase=0, alpha=1.0):
            key = (path, size, direction, phase, alpha)
            if key not in self.cache:
                self.cache[key] = Transform(path, xysize=size, xzoom=direction,
                                             yzoom=(1.0, 0.97, 1.03)[phase], alpha=alpha)
            return self.cache[key]

        def draw(self, render, child, x, y, st):
            rendered = renpy.render(child, 1920, 1080, st, st)
            render.blit(rendered, (int(x), int(y)))

        def label(self, render, text, x, y, st, size=24, color="#fffaf4"):
            """Words in the water: points, and what happened to the hook. They have a dark edge, so they can be read on every lake."""
            key = (text, size, color)
            if key not in self.text_cache:
                if len(self.text_cache) > 160:
                    self.text_cache.clear()
                self.text_cache[key] = Text(text, style="eui_label_text", instance="extrabold", size=size, color=color, substitute=False, outlines=[(3, "#1a1226", 0, 0)])
            self.draw(render, self.text_cache[key], x, y, st)

        def render(self, width, height, st, at):
            m = self.model
            # Only event() advances the model: prediction and render-to-file
            # cannot move a hook, collect a fish or grant rewards.
            render = renpy.Render(1920, 1080)
            t = m.elapsed
            self.draw(render, self.background, 0, 0, t)
            if m.encounter:
                self.draw(render, self.shade, 0, 302, t)
                if m.encounter == "omen":
                    silhouette = self.sprite("images/minigames/fishing/silhouettes/void_leviathan.png", (700, 330), alpha=0.55)
                    self.draw(render, silhouette, 1100 - m.encounter_time * 100, 570, t)
            # Deterministic atmosphere follows simulation time, including pause.
            for i in range(16):
                bx = (i * 139 + fishing_math.sin(t * 0.4 + i) * 16) % 1880 + 20
                by = 1040 - ((t * (24 + i % 5 * 6) + i * 61) % 715)
                size = 9 + i % 4 * 3
                self.draw(render, self.sprite("images/minigames/fishing/effects/bubble.png", (size, size)), bx, by, t)
            canvas = render.canvas()
            for i in range(7):
                sx = i * 340 - 150 + int(fishing_math.sin(t * 0.25 + i) * 25)
                canvas.polygon("#caeff509", [(sx, 309), (sx + 35, 309), (sx + 280, 1010), (sx + 110, 1010)])
            for e in m.entities:
                path = ELL_FISHING_SPECIES[e["id"]]["art"] if e["kind"] == "fish" else "images/minigames/fishing/hazards/" + e["id"] + ".png" if e["kind"] == "hazard" else "images/minigames/fishing/gear/bait.png"
                phase = int(t * 5 + e["phase"]) % 3
                self.draw(render, self.sprite(path, (e["width"], e["height"]), e["direction"], phase), e["x"] - e["width"] / 2, e["y"] - e["height"] / 2, t)
                if e["kind"] == "fish" and ELL_FISHING_SPECIES[e["id"]]["rarity"] in ("Rare", "Epic", "Legendary"):
                    self.draw(render, self.sprite("images/minigames/fishing/effects/spark.png", (24, 24)), e["x"] - 30, e["y"] - e["height"] / 2 - 10, t)
            x = int(m.config["hook_x"])
            # Draw the line as its own layer so GL texture caching cannot hide
            # canvas edits made after another child has already been rendered.
            self.draw(render, self.sprite("images/minigames/fishing/gear/rod.png", (300, 150)), x - 292, 111, t)
            self.draw(render, Solid("#26364f99", xysize=(4, max(1, int(m.hook_y - 131)))), x + 1, 131, t)
            self.draw(render, Solid("#e6f3e5dd", xysize=(2, max(1, int(m.hook_y - 131)))), x, 131, t)
            if not m.invulnerable or int(t * 10) % 2:
                self.draw(render, self.sprite("images/minigames/fishing/gear/hook.png", (34, 48)), x - 27, m.hook_y - 8, t)
                if m.hooked:
                    spec = ELL_FISHING_SPECIES[m.hooked]
                    sw, sh = spec["size"]
                    self.draw(render, self.sprite(spec["art"], (sw, sh), -1, int(t * 7) % 3), x - sw * 0.55, m.hook_y - sh * 0.35, t)
                else:
                    self.draw(render, self.sprite("images/minigames/fishing/gear/bait.png", (28, 30)), x - 8, m.hook_y + 17, t)
            for effect in m.effects:
                age = effect["age"]
                self.draw(render, self.sprite("images/minigames/fishing/effects/catch.png", (110, 80), alpha=round(max(0.0, 1 - age / 1.2), 1)), x - 55, effect["y"] - age * 70, t)
                self.label(render, "+{}".format(effect["points"]), x + 45, effect["y"] - age * 100, t, 30, "#ffe49b")
            for i in range(5):
                sy = 302 + int(fishing_math.sin(t * 1.3 + i) * 2)
                canvas.line("#cbfff650", (i * 410 + 10, sy), (i * 410 + 240, sy), width=2)
            # The bar at the top, the hint at the bottom and the buttons are the screen's (ell_fishing_play).
            if m.reverse or m.slow or m.snare:
                self.label(render, L("fs_reversed" if m.reverse else "fs_snagged" if m.snare else "fs_slowed"), x + 50, m.hook_y - 65, t, 24, "#ffd2a8")
            renpy.redraw(self, 1.0 / 60.0)
            renpy.timeout(1.0 / 120.0)
            return render

        def held(self, ev):
            """Up and Down on the keyboard and the directional buttons of a controller. True when the event was one of them; then
            nothing else gets it, so the focus doesn't wander over the buttons while the hook moves."""
            if ev.type in (fishing_pygame.KEYDOWN, fishing_pygame.KEYUP):
                way = {fishing_pygame.K_UP: -1, fishing_pygame.K_DOWN: 1}.get(ev.key)
                if way is None:
                    return False
                name, down = ev.key, ev.type == fishing_pygame.KEYDOWN
            elif ev.type == renpy.display.core.EVENTNAME:
                name = next((n for n in ev.eventnames if n.startswith(("pad_", "repeat_pad_"))), "")
                # The left and the right stick are read in stick(); only their move of the focus is taken away here.
                if "pad_lefty_" in name or "pad_righty_" in name:
                    return True
                way = -1 if "pad_dpup_" in name else 1 if "pad_dpdown_" in name else None
                if way is None:
                    return False
                name, down = "pad" + str(way), name.endswith("press")
            else:
                return False
            if down:
                self.keys[name] = way
            else:
                self.keys.pop(name, None)
            return True

        def stick(self):
            """How far a controller's stick is moved up (-1.0) or down (1.0), with the player's own settings for it."""
            most = 0.0
            for key, pad in (getattr(renpy.store, "renpy_controllers", None) or {}).items():
                for side, axis in (("left", fishing_pygame.CONTROLLER_AXIS_LEFTY), ("right", fishing_pygame.CONTROLLER_AXIS_RIGHTY)):
                    try:
                        value = pad.get_axis(axis)
                        dead = pad_config.get_stick_dead_zone(key, side)
                        full = pad_config.get_stick_max(key, side)
                    except Exception:
                        continue            # unplugged a moment ago
                    if abs(value) > dead:
                        way = min(1.0, (abs(value) - dead) / float(max(1, full - dead))) * (1 if value > 0 else -1)
                        if getattr(persistent, side + "_stick_invert_y", False):
                            way = -way
                        if abs(way) > abs(most):
                            most = way
            return most

        def steer(self, dt):
            """Moves the hook with keys and buttons by the rules of the lake: this only says where it should go, as the mouse does.
            How fast it gets there, and what slows it or turns it around, is the model's."""
            m = self.model
            way = max(-1.0, min(1.0, sum(self.keys.values()))) if self.keys else self.stick()
            if way:
                self.steered = True
            if not self.steered:
                return
            low, high = m.config["min_y"], m.config["max_y"]
            if abs(way) > 0.95:
                target = high if way > 0 else low
            else:
                # Half a stick moves it half as fast, also in weeds. With nothing held it stays where it is.
                # The model moves in whole steps of 1/120 second, so only those that are due now count.
                time = int((m.accumulator + max(0.0, min(0.25, dt)) + 1e-9) * 120) / 120.0
                target = m.hook_y + way * m.config["hook_speed"] * m.rod["speed"] * (0.36 if m.slow else 1.0) * time * (-1 if m.reverse else 1)
                target = max(low, min(high, target))
                if m.reverse:
                    target = low + high - target
            m.mouse_y = target

        def state(self):
            m = self.model
            return (m.caught, m.bait, m.score, m.streak, m.notice if m.notice_time else None, self.listening())

        def listening(self):
            """The seconds the guardian of the deep still stays, or None."""
            m = self.model
            return max(0, int(m.config["legendary_duration"] - m.encounter_time)) if m.encounter else None

        def event(self, ev, x, y, st):
            m = self.model
            taken = not m.paused and self.held(ev)
            if ev.type == fishing_pygame.MOUSEMOTION and not self.keys:
                # Ren'Py supplies these in virtual displayable coordinates.
                m.mouse_y = float(y)
                self.steered = False
            if ev.type == fishing_pygame.ACTIVEEVENT and not ev.gain:
                # Another window is in front. A question that is open stays open.
                if not m.paused:
                    self.set_pause(True)
                    renpy.run(SetScreenVariable("overlay", "pause"))
                    eui_fish_focus("pause")
            if self.last_st is not None:
                if not m.paused:
                    self.steer(st - self.last_st)
                m.update(st - self.last_st)
            self.last_st = st
            while m.events:
                path = ELL_FISHING_AUDIO.get(m.events.pop(0))
                if path and renpy.loadable(path):
                    renpy.sound.play(path)
            if m.finished:
                return m.result()
            renpy.timeout(1.0 / 120.0)
            if self.shown != self.state():
                self.shown = self.state()
                renpy.restart_interaction()
            if taken:
                raise renpy.IgnoreEvent()

        def visit(self):
            return [self.background, self.shade] + list(self.cache.values()) + list(self.text_cache.values())
