default enemy_name = "Enemy"
default enemy_hp = 20
default enemy_max_hp = 20
default enemy_dmg = 4

init python:
    import store

    # ---- every skill in the game lives here ----
    SKILLS = {
        "normal":   {"name": "Normal Attack",        "kind": "damage",   "power": 5,  "hp_cost": 0, "desc": "5 dmg"},
        "heavy":    {"name": "Heavy Attack",         "kind": "damage",   "power": 7,  "hp_cost": 1, "desc": "7 dmg, costs 1 HP"},
        "inori_heavy": {"name": "Heavy Attack",         "kind": "damage",   "power": 10, "hp_cost": 0, "desc": "10 dmg"},
        "define":   {"name": "Magical Girl Define!", "kind": "heal_all", "power": 5,  "hp_cost": 0, "desc": "+5 HP to all party members"},
    }

    class Fighter:
        def __init__(self, name, max_hp, skills):
            self.name = name
            self.max_hp = max_hp
            self.hp = max_hp
            self.skills = skills

        @property
        def alive(self):
            return self.hp > 0

        def menu_items(self):
            items = [("What will %s do?" % self.name, None)]   # None = caption
            for skill_id in self.skills:
                s = SKILLS[skill_id]
                if s["hp_cost"] and self.hp <= s["hp_cost"]:
                    continue    # can't afford it
                if s["kind"] == "heal_all" and not any(m.hp < m.max_hp for m in store.party if m.alive):
                    continue    # nobody needs healing
                items.append(("%s (%s)" % (s["name"], s["desc"]), skill_id))
            return items

    def use_skill(user, skill_id):
        s = SKILLS[skill_id]
        user.hp = max(0, user.hp - s["hp_cost"])

        if s["kind"] == "damage":
            store.enemy_hp = max(0, store.enemy_hp - s["power"])
            msg = "%s uses %s! %s takes %d damage." % (user.name, s["name"], store.enemy_name, s["power"])

        elif s["kind"] == "heal_all":
            for m in store.party:
                if m.alive:
                    m.hp = min(m.max_hp, m.hp + s["power"])
            msg = "%s uses %s! The whole party recovers %d HP." % (user.name, s["name"], s["power"])

        if s["hp_cost"]:
            msg += " %s loses %d HP." % (user.name, s["hp_cost"])
        return msg

    def heal_party():
        for m in store.party:
            m.hp = m.max_hp

# ---- the fighters ----
default mc_fighter = Fighter("Player", 30, ["normal", "heavy"])
default inori = Fighter("Inori", 35, ["define", "inori_heavy"])

# the ACTIVE party (order = turn order, first = leader)
default party = [mc_fighter]

#  SCREENS
screen hud_panel(num, name, hp, max_hp, xpos, ypos=0.04):

    frame:
        xalign xpos
        yalign ypos
        background Solid("#7fe8e0")        # thin cyan border
        padding (2, 2)

        frame:
            background Solid("#0a1a22cc")  # dark translucent fill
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
    for i, member in enumerate(party):
        use hud_panel(str(i + 1), member.name, member.hp, member.max_hp, 0.02, 0.04 + i * 0.14)

    use hud_panel("", enemy_name, enemy_hp, enemy_max_hp, 0.98, 0.04)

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

#  BATTLE
label battle(name, hp, dmg):

    $ enemy_name = name
    $ enemy_max_hp = hp
    $ enemy_dmg = dmg

label .start_fight:

    $ enemy_hp = enemy_max_hp

    show screen battle_hud
    "[enemy_name] appears!"

    while True:

        # ---------- PARTY'S TURNS ----------
        $ turn_index = 0
        while turn_index < len(party):
            $ current_member = party[turn_index]

            if current_member.alive:
                call party_turn(current_member)

                if enemy_hp <= 0:
                    jump .win

            $ turn_index += 1

        # ---------- ENEMY'S TURN ----------
        $ victim = renpy.random.choice([m for m in party if m.alive])
        $ victim.hp = max(0, victim.hp - enemy_dmg)
        "[enemy_name] attacks [victim.name]! [enemy_dmg] damage."

        if not victim.alive:
            "[victim.name] is down!"

        # you lose when the leader (first in the party) falls
        if not party[0].alive:
            jump .lose

label .win:

    hide screen battle_hud
    "[enemy_name] was defeated"
    $ config.rollback_enabled = True
    return "win"

label .lose:

    hide screen battle_hud
    "[party[0].name] has gotten an apple that's bad"

    call screen game_over with fade

    if _return == "retry":
        $ heal_party()
        jump .start_fight

    $ config.rollback_enabled = True
    return "lose"


# one member's turn
label party_turn(member):

    $ config.rollback_enabled = False

    $ action = renpy.display_menu(member.menu_items())
    $ result = use_skill(member, action)
    "[result]"

    return