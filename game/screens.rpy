init offset = -1

default quick_menu = True

style default:
    font "fonts/msyh.ttf"
    size 30
    color "#e8dcc0"

style nav_button is button:
    background Solid("#1c1711dd")
    hover_background Solid("#3a2f22")
    padding (28, 12)
    xsize 320

style small_button is nav_button:
    xsize None
    padding (22, 8)

style choice_button is nav_button:
    xsize 1040
    padding (40, 18)

style slot_button is nav_button:
    xsize 400
    padding (20, 12)


screen say(who, what):
    window:
        id "window"
        background Solid("#0c0907e8")
        xfill True
        yalign 1.0
        ysize 300
        padding (200, 36)
        vbox:
            spacing 14
            if who is not None:
                text who:
                    size 32
                    color "#d9c79b"
            text what:
                id "what"
                size 32
                color "#e8dcc0"
                line_spacing 8


screen choice(items):
    vbox:
        xalign 0.5
        yalign 0.44
        spacing 16
        for i in items:
            textbutton i.caption:
                action i.action
                style "choice_button"


screen quick_menu():
    zorder 100
    if quick_menu:
        hbox:
            xalign 0.5
            yalign 0.995
            spacing 14
            textbutton "回退" action Rollback() style "small_button"
            textbutton "快进" action Skip() alternate Skip(fast=True, confirm=True) style "small_button"
            textbutton "自动" action Preference("auto-forward", "toggle") style "small_button"
            textbutton "存档" action ShowMenu("save") style "small_button"
            textbutton "读档" action ShowMenu("load") style "small_button"
            textbutton "设置" action ShowMenu("preferences") style "small_button"


screen main_menu():
    tag menu
    add "images/bg_title.png"
    add Solid("#0806059c")
    vbox:
        xalign 0.10
        yalign 0.20
        spacing 6
        text "长 夜 行":
            size 108
            color "#e6d5ac"
        text "1 3 4 8":
            size 44
            color "#c2a25a"
    text "黑死病之年，一个收尸人的二十七天":
        xalign 0.10
        yalign 0.44
        size 26
        color "#9a8f78"
    vbox:
        xalign 0.10
        yalign 0.78
        spacing 12
        textbutton "开始游戏" action Start() style "nav_button"
        textbutton "读取存档" action ShowMenu("load") style "nav_button"
        textbutton "史识图鉴" action ShowMenu("knowledge_gallery") style "nav_button"
        textbutton "设置" action ShowMenu("preferences") style "nav_button"
        textbutton "退出" action Quit(confirm=False) style "nav_button"
    text "v1.0　史实以统编教材五册为准，人物情节为虚构":
        xalign 0.98
        yalign 0.98
        size 18
        color "#6b6252"
        xanchor 1.0


screen save():
    tag menu
    modal True
    add Solid("#0b0907f2")
    frame:
        xalign 0.5
        yalign 0.5
        xsize 1440
        ysize 860
        padding (48, 36)
        background Solid("#171310")
        vbox:
            spacing 22
            text "保存进度" size 46 color "#e6d5ac"
            grid 3 2:
                spacing 18
                for i in range(6):
                    textbutton ("存档 " + str(i + 1) + "　" + FileTime(i, format="%Y-%m-%d  %H:%M", empty="空")):
                        action FileAction(i)
                        style "slot_button"
            hbox:
                spacing 12
                textbutton "上一页" action FilePagePrevious() style "small_button"
                textbutton "下一页" action FilePageNext() style "small_button"
                textbutton "返回" action Return() style "small_button"


screen load():
    tag menu
    modal True
    add Solid("#0b0907f2")
    frame:
        xalign 0.5
        yalign 0.5
        xsize 1440
        ysize 860
        padding (48, 36)
        background Solid("#171310")
        vbox:
            spacing 22
            text "读取进度" size 46 color "#e6d5ac"
            grid 3 2:
                spacing 18
                for i in range(6):
                    textbutton ("存档 " + str(i + 1) + "　" + FileTime(i, format="%Y-%m-%d  %H:%M", empty="空")):
                        action FileAction(i)
                        style "slot_button"
            hbox:
                spacing 12
                textbutton "上一页" action FilePagePrevious() style "small_button"
                textbutton "下一页" action FilePageNext() style "small_button"
                textbutton "返回" action Return() style "small_button"


screen preferences():
    tag menu
    modal True
    add Solid("#0b0907f2")
    frame:
        xalign 0.5
        yalign 0.5
        xsize 1100
        ysize 720
        padding (60, 44)
        background Solid("#171310")
        vbox:
            spacing 20
            text "设置" size 46 color "#e6d5ac"
            text "文字显示速度" size 24 color "#b9ae96"
            hbox:
                spacing 12
                textbutton "慢" action Preference("text speed", 20) style "small_button"
                textbutton "正常" action Preference("text speed", 40) style "small_button"
                textbutton "快" action Preference("text speed", 70) style "small_button"
            text "自动前进" size 24 color "#b9ae96"
            hbox:
                spacing 12
                textbutton "关闭" action Preference("auto-forward time", 0) style "small_button"
                textbutton "慢" action Preference("auto-forward time", 20) style "small_button"
                textbutton "快" action Preference("auto-forward time", 6) style "small_button"
            text "显示模式" size 24 color "#b9ae96"
            hbox:
                spacing 12
                textbutton "窗口" action Preference("display", "window") style "small_button"
                textbutton "全屏" action Preference("display", "fullscreen") style "small_button"
            textbutton "返回" action Return() style "small_button"
            hbox:
                spacing 12
                textbutton "返回主菜单" action MainMenu(confirm=True) style "small_button"
                textbutton "退出游戏" action Quit(confirm=True) style "small_button"


screen about():
    tag menu
    modal True
    add Solid("#0b0907f2")
    frame:
        xalign 0.5
        yalign 0.5
        xsize 1200
        ysize 700
        padding (60, 44)
        background Solid("#171310")
        vbox:
            spacing 20
            text "关于本作" size 46 color "#e6d5ac"
            text "长夜行·1348" size 32 color "#d9c79b"
            text "一部以 1348 年黑死病为背景的历史向视觉小说。\n所有史实表述以高中历史统编教材五册为准，人物与情节为虚构。\n\n引擎：Ren'Py 8.4.1\n文本、美术、程序：由 AI 辅助生成并经人工整理。":
                size 24
                color "#cfc4ad"
                line_spacing 8
            textbutton "返回" action Return() style "small_button"


screen confirm(message, yes_action, no_action):
    modal True
    zorder 300
    add Solid("#000000cc")
    frame:
        xalign 0.5
        yalign 0.5
        xsize 800
        padding (48, 36)
        background Solid("#1b1611")
        vbox:
            spacing 26
            text message size 28 color "#e8dcc0" xalign 0.5 text_align 0.5
            hbox:
                xalign 0.5
                spacing 20
                textbutton "确定" action yes_action style "small_button"
                textbutton "取消" action no_action style "small_button"


screen notify(message):
    zorder 200
    frame at notify_appear:
        xalign 0.5
        yalign 0.04
        padding (28, 12)
        background Solid("#1b1611ee")
        text message size 24 color "#e6d5ac"
    timer 3.0 action Hide("notify")


transform notify_appear:
    on show:
        alpha 0.0
        yoffset -20
        linear 0.25 alpha 1.0 yoffset 0
    on hide:
        linear 0.4 alpha 0.0


screen skip_indicator():
    zorder 120
    frame:
        xalign 0.98
        yalign 0.02
        padding (22, 8)
        background Solid("#1b1611dd")
        text "快进中" size 22 color "#c2a25a"
