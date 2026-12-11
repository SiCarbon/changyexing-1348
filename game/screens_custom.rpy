screen hud():
    zorder 100
    $ kc_tmp = len(persistent.know)
    frame:
        background Solid("#0c0906b8")
        xalign 0.0
        yalign 0.0
        padding (26, 12)
        hbox:
            spacing 30
            text "[chapter_name]" size 22 color "#d9c79b"
            text "信任 [trust]" size 22 color "#a8c4e6"
            text "弗罗林 [coin]" size 22 color "#e2c68d"
            text ("史识 " + str(kc_tmp) + " / 46") size 22 color "#b9cfa6"
    textbutton "史识图鉴":
        action ShowMenu("knowledge_gallery")
        xalign 0.99
        yalign 0.0
        text_size 20
        text_color "#d9c79b"
        background Solid("#0c0906b8")
        hover_background Solid("#2a231c")
        padding (22, 10)

screen explain_card(kid, ok=True):
    modal True
    zorder 200
    add Solid("#000000b0")
    frame:
        xalign 0.5
        yalign 0.5
        xmaximum 1000
        padding (48, 36)
        background Solid("#1b1611f2")
        vbox:
            spacing 16
            text ("史实判断 · 正确" if ok else "史实补正") size 24 color ("#c8e0a8" if ok else "#e8b48a")
            text (KNOW[kid]["title"]) size 40 color "#f0e3c2"
            text (KNOW[kid]["lesson"]) size 19 color "#948a76"
            text (KNOW[kid]["text"]) size 25 color "#ddd2bb" line_spacing 8
            textbutton "收入史识，继续":
                action Return()
                xalign 1.0
                text_size 22
                text_color "#1a1613"
                background Solid("#c2a25a")
                hover_background Solid("#d8b96e")
                padding (26, 10)

screen journal_page(key):
    modal True
    zorder 200
    $ _j = JOURNAL[key]
    add Solid("#0b0906f0")
    frame:
        xalign 0.5
        yalign 0.5
        xmaximum 1180
        padding (60, 44)
        background Solid("#1b1611")
        vbox:
            spacing 18
            text (_j["title"]) size 36 color "#d9c79b"
            text (_j["body"]) size 23 color "#ddd2bb" line_spacing 9
            text "本页收入史识" size 19 color "#948a76"
            vbox:
                spacing 4
                for k in _j["know"]:
                    text ("· " + KNOW[k]["title"]) size 19 color "#b9cfa6"
            textbutton "合上手记":
                action Return()
                xalign 1.0
                text_size 22
                text_color "#1a1613"
                background Solid("#c2a25a")
                hover_background Solid("#d8b96e")
                padding (26, 10)

screen knowledge_gallery():
    tag menu
    modal True
    zorder 300
    default book = "纲要上"
    $ kc_tmp = len(persistent.know)
    add Solid("#0b0907f2")
    frame:
        xalign 0.5
        yalign 0.5
        xsize 1580
        ysize 960
        padding (36, 26)
        background Solid("#171310")
        vbox:
            spacing 14
            hbox:
                spacing 16
                text "史识图鉴" size 40 color "#e6d5ac"
                text ("已收录 " + str(kc_tmp) + " / 46") size 21 color "#948a76" yalign 1.0
            hbox:
                spacing 8
                for bk in BOOK_ORDER:
                    textbutton bk:
                        action SetScreenVariable("book", bk)
                        text_size 23
                        text_color ("#1a1613" if book == bk else "#d9c79b")
                        background Solid("#c2a25a" if book == bk else "#2a231c")
                        hover_background Solid("#3a2f22")
                        padding (22, 8)
            vbox:
                spacing 8
                for kid in KNOW_BY_BOOK[book]:
                    frame:
                        background Solid("#211b15")
                        padding (24, 9)
                        xsize 1450
                        vbox:
                            spacing 3
                            text (KNOW[kid]["title"]) size 23 color ("#f0e3c2" if kid in persistent.know else "#5f5749")
                            if kid in persistent.know:
                                text (KNOW[kid]["lesson"]) size 14 color "#8f8471"
                            else:
                                text "未解锁 · 在剧情中读到时收录" size 14 color "#8a6a4a"
            hbox:
                spacing 12
                textbutton "关闭":
                    action Return()
                    text_size 22
                    text_color "#1a1613"
                    background Solid("#c2a25a")
                    hover_background Solid("#d8b96e")
                    padding (26, 10)

screen ending_screen(title):
    modal True
    zorder 400
    $ kc_tmp = len(persistent.know)
    add Solid("#0a0806dd")
    frame:
        xalign 0.5
        yalign 0.5
        xmaximum 1000
        padding (60, 46)
        background Solid("#1b1611")
        vbox:
            spacing 16
            text "结 局" size 22 color "#948a76"
            text title size 52 color "#e6d5ac"
            text ("信任 " + str(trust) + "　·　史识 " + str(kc_tmp) + " / 46") size 24 color "#b9cfa6"
            text "本作所有史实均取自高中历史统编教材五册，游戏中出现的年代、人物身份与制度描述以教材表述为准；人物与情节为虚构。" size 18 color "#8f8471" line_spacing 4
            hbox:
                spacing 14
                textbutton "查看史识图鉴":
                    action ShowMenu("knowledge_gallery")
                    text_size 21
                    text_color "#1a1613"
                    background Solid("#c2a25a")
                    hover_background Solid("#d8b96e")
                    padding (24, 10)
                textbutton "回到标题":
                    action MainMenu(confirm=False)
                    text_size 21
                    text_color "#d9c79b"
                    background Solid("#2a231c")
                    hover_background Solid("#3a2f22")
                    padding (24, 10)
