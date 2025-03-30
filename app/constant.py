"""
Constant values for the game.
Contains string constants to be used throughout the game.
"""

from config import MUSIC_VOLUME

# Window settings
WINDOW_CAPTION = "Survivor"

# File extensions
FILE_EXTENSION_PNG = ".png"

# Folder paths
IMAGES_FOLDER = "assets/images"
AUDIO_FOLDER = "assets/audio"
MAP_FOLDER = "assets/maps"
FONTS_FOLDER = "assets/fonts"

# Font files
THALEAH_FAT_FONT = "ThaleahFat.ttf"
PIXELLARI_FONT = "Pixellari.ttf"
PIXELOUT_FONT = "Pixelout.ttf"

# UI images
UI_PATH = f"{IMAGES_FOLDER}/ui"
HEALTH_BAR_PATH = f"{UI_PATH}/health"
SHIELD_BAR_PATH = f"{UI_PATH}/shield"
ENEMY_INDICATOR_PATH = f"{UI_PATH}/enemy"
MAP_TITLES_PATH = f"{UI_PATH}/map_titles"

HUD_PATH = f"{UI_PATH}/hud"
LOW_HEALTH_PATH = f"{HUD_PATH}/low_health.png"
PAUSE_BUTTON_PATH = f"{HUD_PATH}/pause_btn.png"
PAUSE_FRAME_PATH = f"{HUD_PATH}/pause_frame.png"
SHOOT_KEY_PATH = f"{HUD_PATH}/shoot.png"
W_KEY_PATH = f"{HUD_PATH}/w.png"
A_KEY_PATH = f"{HUD_PATH}/a.png"
S_KEY_PATH = f"{HUD_PATH}/s.png"
D_KEY_PATH = f"{HUD_PATH}/d.png"

# Dialogue Images
DIALOGUE_PATH = f"{UI_PATH}/dialogues"
VEYRA_DIALOGUE = f"{DIALOGUE_PATH}/veyra_dialogue.png"

# Score and Map Icons
SCORE_ICON_PATH = f"{HUD_PATH}/score_icon.png"
MAP_ICON_PATH = f"{HUD_PATH}/map_icon.png"
ENEMY_ICON_PATH = f"{HUD_PATH}/enemy_icon.png"

# Player images
PLAYER_IMAGE_PATH = f"{IMAGES_FOLDER}/player"

# Enemy images
ENEMY_IMAGE_PATH = f"{IMAGES_FOLDER}/enemies"

# Weapon images
WEAPONS_PATH = f"{IMAGES_FOLDER}/weapons"
REVOLVER_PATH = f"{WEAPONS_PATH}/Revolver"
M1911_PATH = f"{WEAPONS_PATH}/M1911"
SCARL_PATH = f"{WEAPONS_PATH}/SCAR-L"
AK47_PATH = f"{WEAPONS_PATH}/AK-47"
REMINGTON_PATH = f"{WEAPONS_PATH}/RemingtonM10"
RPG_PATH = f"{WEAPONS_PATH}/RPG"
M32_PATH = f"{WEAPONS_PATH}/M32GrenadeLauncher"

# Map assets
MAP_PATH = f"{MAP_FOLDER}/maps"
L1_MAP = f"{MAP_PATH}/stranded_island.tmx"
L2_MAP = f"{MAP_PATH}/overgrown_hamlet.tmx"
L3_MAP = f"{MAP_PATH}/cursed_wasteland.tmx"
L4_MAP = f"{MAP_PATH}/sunken_canals.tmx"
L5_MAP = f"{MAP_PATH}/icy_vaults.tmx"
L6_MAP = f"{MAP_PATH}/celestite_facility.tmx"

# Map titles and frames
MAP_TITLE_ORANGE_PATH = f"{MAP_TITLES_PATH}/map_title_frame1.png"
MAP_TITLE_TURQUOISE_PATH = f"{MAP_TITLES_PATH}/map_title_frame2.png"
MAP_TITLE_BROWN_PATH = f"{MAP_TITLES_PATH}/map_title_frame3.png"
MAP_TITLE_WHITE_PATH = f"{MAP_TITLES_PATH}/map_title_frame4.png"
MAP_TITLE_BLUE_PATH = f"{MAP_TITLES_PATH}/map_title_frame5.png"

# Map layer names
GROUND_LAYER = "Ground"
OBJECTS_LAYER = "Objects"
COLLISIONS_LAYER = "Collisions"
ENTITIES_LAYER = "Entities"

# Audio files
BUTTON_SOUND = f"{AUDIO_FOLDER}/button_click.mp3"
SHOOT_SOUND = f"{AUDIO_FOLDER}/shoot.wav"
IMPACT_SOUND = f"{AUDIO_FOLDER}/impact.ogg"
HIT_SOUND = f"{AUDIO_FOLDER}/hit.mp3"
DEATH_SOUND = f"{AUDIO_FOLDER}/shoot.wav"
WALK_SOUND = f"{AUDIO_FOLDER}/foot_step.wav"
NEXT_DIALOGUE = f"{AUDIO_FOLDER}/npc_next.mp3"
LEVEL_COMPLETE_SOUND = f"{AUDIO_FOLDER}/shoot.wav"
EXPLOSION_SOUND = f"{AUDIO_FOLDER}/explosion.mp3"
TITLE_BGM = f"{AUDIO_FOLDER}/menu_bgm.mp3"
PLAYER_DEATH_BGM = f"{AUDIO_FOLDER}/player_death.mp3"
ENDING_BGM = TITLE_BGM

# BGM files
LV1_BGM = f"{AUDIO_FOLDER}/lv1_bgm.wav"
LV2_BGM = f"{AUDIO_FOLDER}/lv2_bgm.mp3"
LV3_BGM = f"{AUDIO_FOLDER}/lv3_bgm.mp3"
LV4_BGM = f"{AUDIO_FOLDER}/lv4_bgm.mp3"
LV5_BGM = f"{AUDIO_FOLDER}/lv5_bgm.mp3"
LV6_BGM = f"{AUDIO_FOLDER}/lv6_bgm.mp3"

# Entity names
# Player
PLAYER_ENTITY = "Player"

# Enemies
ENEMY_BLUE_ORC = "BlueOrc"
ENEMY_BLUE_PLANT = "BluePlant"
ENEMY_GREEN_ORC = "GreenOrc"
ENEMY_MAGMA_SLIME = "MagmaSlime"
ENEMY_PURPLE_PLANT = "PurplePlant"
ENEMY_RED_PLANT = "RedPlant"
ENEMY_TOXIC_SLIME = "ToxicSlime"

# Weapons
WEAPON_REVOLVER = "Revolver"
WEAPON_M1911 = "M1911"
WEAPON_SCARL = "SCAR-L"
WEAPON_AK47 = "AK-47"
WEAPON_REMINGTON = "RemingtonM10"
WEAPON_RPG = "RPG"
WEAPON_M32 = "M32GrenadeLauncher"

# Weapon types
WEAPON_TYPE_SINGLE = "single"
WEAPON_TYPE_SHOTGUN = "shotgun"
WEAPON_TYPE_EXPLOSIVE = "explosive"

# Weapon effects
EXPLOSION_PATH = f"{WEAPONS_PATH}/Explosion"
MUZZLEFLASH_PATH = f"{WEAPONS_PATH}/MuzzleFlash"

# Colors
COLOR_BLACK = (0, 0, 0)
COLOR_WHITE = (255, 255, 255)
COLOR_RED = (255, 0, 0)
COLOR_PURPLE = (255, 0, 255)
COLOR_DARK_GRAY = (50, 50, 50)
COLOR_MEDIUM_GRAY = (80, 80, 80)

# UI text
UI_TEXT_ENEMY_COUNT = "Enemies: "
UI_TEXT_SCORE = "Score: "
UI_TEXT_LEVEL_PREFIX = "Level "
UI_TEXT_MISSION_COMPLETE = "Mission Complete!"
UI_TEXT_YOU_DIED = "You Died!"
UI_TEXT_LOADING = "Loading..."
UI_TEXT_PAUSED = "Game Paused"
UI_TEXT_CONTINUE = "Continue"
UI_TEXT_RESPAWN = "Respawn"
UI_TEXT_QUIT = "Quit"
UI_TEXT_PLAY = "Play"
UI_TEXT_SETTINGS = "Settings"
UI_TEXT_EXIT = "Exit"

# Animation states
ANIMATION_STATE_IDLE = "idle"
ANIMATION_STATE_RUN = "run"
ANIMATION_STATE_DEATH = "death"
ANIMATION_STATE_HURT = "hurt"
ANIMATION_STATE_ATTACK = "attack"

# Directions
DIRECTION_UP = "up"
DIRECTION_DOWN = "down"
DIRECTION_LEFT = "left"
DIRECTION_RIGHT = "right"
DIRECTION_UP_LEFT = "up-left"
DIRECTION_UP_RIGHT = "up-right"
DIRECTION_DOWN_LEFT = "down-left"
DIRECTION_DOWN_RIGHT = "down-right"

# Game states
SCREEN_TITLE = "title"
SCREEN_LOADING = "loading"
SCREEN_GAME = "game"

# Death tips
TIPS = [
    "Tip: Keep moving to avoid enemy fire!",
    "Tip: Use cover to shield yourself.",
    "Tip: Watch your shield levels!",
    "Tip: Plan your movements carefully!",
]

# Hints
HINTS = [
    "Good job, are you ready for the next level...?",
    "The shadows of NexPrime still linger in the ruins...",
    "Your strength is awakening, wield it wisely...",
    "The path to the next level is fraught with danger...",
    "Beware of the darkness that lies ahead...",
]

# Level dialogue text
TUTORIAL_DIALOGUE_LV1 = [
    "Awaken, survivor... \nThe world has fallen to ruin.",
    "I am Veyra, your companion in \nthis fractured wasteland.",
    "You're fortunate to be alive, \nbut the world is not as lucky.",
    "Had I not found you on this \nbarren island...",
    "You would have perished \nlike your kin.",
    "You must fight to reclaim \nwhat was lost.",
    "Avenge for the victims of \nNexPrime.",
    "Use WASD to move through \nthis broken land.",
    "Aim with your mouse, \nand click to fire your weapon.",
    "Survive the horde of \nenemies that approach.",
    "Press SPACE to continue \nwhen you're ready...",
]

TUTORIAL_DIALOGUE_LV2 = [
    "Welcome to Level Two...",
    "The enemies here are stronger \nand more numerous.",
    "This settlement used to be \nglorious, but now it's overrun.",
    "Once, it was the harbour of life, \nnow a haven for the dead.",
    "So...",
    "Be careful of the tricky \npaths and hidden dangers.",
    "Press SPACE to begin...",
]

TUTORIAL_DIALOGUE_LV3 = [
    "Level Three... The true \nchallenge begins.",
    "This wasteland smells of \ndeath and decay.",
    "NexPrime used to experiment \nhere, creating monstrosities.",
    "The Aberrants are the \nresult of their hubris.",
    "Be CAREFUL...",
    "These enemies are deadlier \nthan any we've faced.",
    "Stay vigilant. Trust your instincts.",
    "Press SPACE to continue...",
]

TUTORIAL_DIALOGUE_LV4 = [
    "Level Four... We're approaching \nthe heart of darkness.",
    "The enemies are relentless now, \ntheir numbers overwhelming.",
    "This canal used to be a \ncity to the underground dwellers.",
    "But after the Aberrants \ninvaded...",
    "*sighs*",
    "Now, each step forward is a \nbattle for survival.",
    "Your skills will be tested \nlike never before.",
    "Plan your moves carefully.",
    "Press SPACE when you're \nready to face the onslaught...",
]

TUTORIAL_DIALOGUE_LV5 = [
    "The fifth level...",
    "This icy fortress used to be \nthe seat of power for NexPrime.",
    "This is where the strongest \nenemies reside.",
    "...",
    "Everything you've learned \nwill be put to the test.",
    "Beware of the tricky \npaths and hidden dangers.",
    "Press SPACE to face the \nchallenge...",
]

TUTORIAL_DIALOGUE_LV6 = [
    "Congrats, survivor...",
    "You've made it into the \nCelestite Facility.",
    "This is where the true \nnightmare began.",
    "This facility was once \nused by NexPrime to bioengineer \nthe human race.",
    "Do you remember the \nCelestite incident?",
    "...",
    "You shall find out soon enough.",
    "PRess SPACE to continue...",
]

ENDING_DIALOGUE = [
    "Congratulations, survivor...",
    "You have vanquished the monsters of NexPrime.",
    "But in this victory, you stand alone...",
    "The last remnant of a world lost to ruin...",
    "The Celestite incident claimed all but you...",
    "It is a heavy burden to bear...",
    "However...",
    "I, Veyra, must now depart...",
    "My purpose is fulfilled...",
    "Walk forth into the night, and remember...",
    "You are the last light in this darkness...",
    "Goodbye, survivor...",
    "Press SPACE to continue...",
]

# Map info
MAP_INFO = {
    "LevelOne": {
        "label": UI_TEXT_LEVEL_PREFIX + "1",
        "name": "Stranded Island",
        "frame": MAP_TITLE_ORANGE_PATH,
        "dialogue": TUTORIAL_DIALOGUE_LV1,
        "bgm": LV1_BGM,
        "bgm_volume": MUSIC_VOLUME,
    },
    "LevelTwo": {
        "label": UI_TEXT_LEVEL_PREFIX + "2",
        "name": "Overgrown Hamlet",
        "frame": MAP_TITLE_TURQUOISE_PATH,
        "dialogue": TUTORIAL_DIALOGUE_LV2,
        "bgm": LV2_BGM,
        "bgm_volume": MUSIC_VOLUME,
    },
    "LevelThree": {
        "label": UI_TEXT_LEVEL_PREFIX + "3",
        "name": "Cursed Wasteland",
        "frame": MAP_TITLE_BROWN_PATH,
        "dialogue": TUTORIAL_DIALOGUE_LV3,
        "bgm": LV3_BGM,
        "bgm_volume": MUSIC_VOLUME,
    },
    "LevelFour": {
        "label": UI_TEXT_LEVEL_PREFIX + "4",
        "name": "Sunken Canals",
        "frame": MAP_TITLE_WHITE_PATH,
        "dialogue": TUTORIAL_DIALOGUE_LV4,
        "bgm": LV4_BGM,
        "bgm_volume": MUSIC_VOLUME,
    },
    "LevelFive": {
        "label": UI_TEXT_LEVEL_PREFIX + "5",
        "name": "Icy Vaults",
        "frame": MAP_TITLE_BLUE_PATH,
        "dialogue": TUTORIAL_DIALOGUE_LV5,
        "bgm": LV5_BGM,
        "bgm_volume": MUSIC_VOLUME,
    },
    "LevelSix": {
        "label": UI_TEXT_LEVEL_PREFIX + "6",
        "name": "Celestite Facility",
        "frame": MAP_TITLE_BROWN_PATH,
        "dialogue": TUTORIAL_DIALOGUE_LV6,
        "bgm": LV5_BGM,
        "bgm_volume": MUSIC_VOLUME,
    },
}
