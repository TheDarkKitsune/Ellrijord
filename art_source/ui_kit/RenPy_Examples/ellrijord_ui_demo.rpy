# Optional demo only. Copy PNG_1x contents into game/gui/ellrijord/.
# Call with: call screen ellrijord_ui_demo
# Uses your existing Ren'Py font. This file does not override screen say or other global styles.

style ellrijord_demo_button:
    background Frame("gui/ellrijord/Nine_Slice/button_normal.png", 25, 24, 25, 24)
    hover_background Frame("gui/ellrijord/Nine_Slice/button_hover.png", 25, 24, 25, 24)
    xpadding 24
    ypadding 5
    xminimum 180
    yminimum 50
    ymaximum 50

style ellrijord_demo_button_text:
    color "#4a3631"
    hover_color "#a33f62"
    size 22
    bold True
    xalign 0.5
    yalign 0.5

screen ellrijord_ui_demo():
    modal True
    add Solid("#e6d5cd")
    frame:
        background Frame("gui/ellrijord/Nine_Slice/stitched.png", 24, 24, 24, 24)
        xalign 0.5
        yalign 0.5
        xsize 820
        padding (40, 35)
        vbox:
            spacing 18
            hbox:
                spacing 12
                add "gui/ellrijord/Icons/fox.png" xysize (44, 44)
                text "Tsuki" color "#d0587a" bold True size 34 yalign 0.5
            text "A quiet day at home sounds pretty nice, doesn't it?" color "#4a3631" size 25
            text "Reusable dialogue artwork and buttons" color "#7a625a" size 18
            frame:
                background Frame("gui/ellrijord/Nine_Slice/choice.png", 20, 20, 20, 20)
                xfill True
                padding (18, 14)
                text "Let's spend the afternoon together." color "#4a3631" size 22
            hbox:
                spacing 12
                xalign 1.0
                textbutton "Close" style "ellrijord_demo_button" text_style "ellrijord_demo_button_text" action Return()
