default player_hp = 30
default player_max_hp = 30
default enemy_hp = 20
default enemy_max_hp = 20
default enemy_name = "Foe"

define slash = CropMove(0.1, "wiperight")

label battle(name, hp, dmg):

    # load this enemy's stats
    $ enemy_name = name
    $ enemy_max_hp = hp
    $ enemy_hp = hp
    $ enemy_dmg = dmg

label .start_fight:
    $ player_hp = player_max_hp
    $ enemy_hp = enemy_max_hp
    show screen battle_hud
    "An enemy appeared"

    while player_hp > 0 and enemy_hp > 0:
        #player
        $ config.rollback_enabled = False  
        menu:
            "What will you do?"
            "Normal Attack (5 dmg)":
                $ enemy_hp = max(0, enemy_hp - 5)
                "[enemy_name] took 5 damage"

            "Heavy Attack (7 dmg, costs 1 HP)" if player_hp > 1:
                $ enemy_hp = max(0, enemy_hp - 7)
                $ player_hp -= 1
                "[enemy_name] took 7 damage"
        #check for win
        if enemy_hp <= 0:
            hide screen battle_hud
            $ config.rollback_enabled = True  
            "BATTLE FINISH"
            return

        #foe
        pause 0.2
        $ player_hp = max(0, player_hp - enemy_dmg)
        "[enemy_name] attacks. You take [enemy_dmg] damage."

    # loop ended, so the player's HP hit 0
    hide screen battle_hud
    "Well... that apple was bad..."

    call screen game_over

    if _return == "retry":
        jump .start_fight

    $ config.rollback_enabled = True
    return "0"

screen hud_panel(num, name, hp, max_hp, xpos):

    frame:
        xalign xpos
        yalign 0.04
        background Solid("#7fe8e0")
        padding (2, 2)

        frame:
            background Solid("#0a1a22cc")
            padding (14, 8)

            vbox:
                spacing 4

                hbox:
                    xsize 356
                    text "[num]" size 22 color "#6fa8b0" xsize 30 yalign 0.5
                    text "[name]" size 26 color "#ffffff" xsize 180 yalign 0.5
                    text "HP" size 18 color "#f2a93b" xsize 36 yalign 0.7
                    text "[hp]" size 26 color "#ffffff" xsize 110 text_align 1.0

                bar:
                    value StaticValue(hp, max_hp)
                    left_bar Solid("#f2a93b")
                    right_bar Solid("#3a2a14")
                    xsize 356
                    ysize 8


screen battle_hud():
    use hud_panel("1", "Player", player_hp, player_max_hp, 0.02)
    use hud_panel("1", enemy_name, enemy_hp, enemy_max_hp, 0.98)

screen game_over():
    modal True
    add Solid("000000")

    vbox:
        xalign 0.5
        yalign 0.5
        spacing 24

        text "{font=fonts/NotoSerifJP-Regular.ttf}負けた":
            size 130
            color "#bd3328"
            xalign 0.5
        text "PLAYER LOST":
            size 67
            color "#96251d"
            xalign 0.5
        textbutton "Retry":
            action Return("retry")
            xsize 300
            padding (16, 10)
            text_xalign 0.5
            xalign 0.5
        textbutton "Exit":
            action MainMenu(confirm=False)
            xsize 300
            padding (16, 10)
            text_xalign 0.5
            xalign 0.5 