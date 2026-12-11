define config.name = _("长夜行·1348")
define config.version = "1.0"

define gui.show_name = True

define gui.about = _("一部以 1348 年黑死病为背景的历史向视觉小说。所有史实表述以高中历史统编教材五册为准，人物与情节为虚构。")

define build.name = "ChangYeXing1348"
define config.save_directory = "ChangYeXing1348-1"

define config.has_sound = True
define config.has_music = False
define config.has_voice = False

define config.main_menu_music = None
define config.enter_transition = Dissolve(0.3)
define config.exit_transition = Dissolve(0.3)
define config.intra_transition = Dissolve(0.2)
define config.after_load_transition = None
define config.end_game_transition = Fade(0.5, 0.5, 0.5)

define config.window = "auto"
define config.window_show_transition = Dissolve(0.2)
define config.window_hide_transition = Dissolve(0.2)

default preferences.text_cps = 40
default preferences.afm_time = 15

init python:
    build.classify("**~", None)
    build.classify("**.bak", None)
    build.classify("**/.**", None)
    build.classify("**/#**", None)
    build.classify("**/thumbs.db", None)
    build.documentation("*.html")
    build.documentation("*.txt")
    config.overlay_screens.append("quick_menu")
