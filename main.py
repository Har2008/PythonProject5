import random
import sys
import os
from shiboken6 import isValid
from pathlib import Path

from game.cards import CARDS
from game.packs import PACKS
from journey.journey_manager import JourneyManager

from save_system import (
    initialize_database,
    load_coins,
    save_coins,
    load_collection,
    save_collection,
    load_progress,
    save_progress
)

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QStackedWidget,
    QFrame,
    QGridLayout,
    QScrollArea,
    QSizePolicy,
    QGraphicsOpacityEffect,
    QMessageBox,
    QSlider,
    QProgressBar
)

from PySide6.QtCore import (
    Qt,
    QTimer,
    QPropertyAnimation,
    QEasingCurve,
    QParallelAnimationGroup,
    QUrl,
    QPoint
)

from PySide6.QtGui import QPixmap
from PySide6.QtMultimedia import QSoundEffect


OPUS_SUSPENSE_SOUND = "assets/sounds/GuardianSuspense.wav"  # Set to an audio file path when you choose a suspense sound.


RARITY_SOUND_LIMITS = {
    "Common": 2.0,
    "Rare": 3.0,
    "Epic": 5.0,
    "Legendary": 10.0,
    "Opus": None,
}


MAJOR_OPUS_IDS = (
    "HarelOpusTry1",
    "OmerOpusTry1",
    "ImroOpusV1",
    "AvivOpusTry1",
    "NatiOpusTry2",
    "EladOpusTry2",
)


RARITY_COLORS = {
    "Common": "#999999",
    "Rare": "#4388D6",
    "Epic": "#A36BDA",
    "Legendary": "#D5A33D",
    "Opus": "#D66B9C",
}


def resource_path(relative_path):
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        base_path = Path(sys._MEIPASS)
    else:
        base_path = Path(__file__).resolve().parent

    return str(base_path / relative_path)


# Nekudot awarded whenever a card is obtained after its first copy.
class GachaApp(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Soundboard RNG!")
        self.setMinimumSize(1000, 650)
        self.resize(1200, 750)

        initialize_database()

        self.dark_mode = (
            load_progress("dark_mode", "True") == "True"
        )

        # Rarities whose reveal animation and card sound are skipped in AUTO OPEN.
        # Only Common is enabled by default.
        self.auto_skip_rarities = {
            rarity
            for rarity in ("Common", "Rare", "Epic", "Legendary")
            if load_progress(
                f"auto_skip_{rarity}",
                "True" if rarity == "Common" else "False"
            ) == "True"
        }

        self.game_mode = load_progress("game_mode", "")

        self.coins = load_coins()
        self.collection = load_collection()

        # Journey manager
        self.journey_manager = JourneyManager()

        if (
            self.game_mode == "Journey"
            and not self.journey_manager.state.get("started", False)
        ):
            self.journey_manager.start_journey()

        self._reveal_generation = 0
        self._reveal_animations = []

        self.card_sound = QSoundEffect(self)
        self.card_sound.setVolume(1.0)

        self.card_sound.playingChanged.connect(
            self._on_card_sound_playing_changed
        )

        self.card_sound.statusChanged.connect(
            self._on_card_sound_status_changed
        )

        self._reveal_queue = []
        self._reveal_index = 0
        self._active_reveal_generation = None
        self.auto_open_pack_id = None
        self._fast_open_active = False
        self._active_animation_done = True
        self._active_sound_done = True
        self._active_sound_started = False
        self._sound_waiting_for_load = False

        self.nekudot_flash_generation = 0

        self.journey_pack_slider = None
        self.journey_pack_label = None
        self.journey_artwork = None
        self.journey_open_button = None
        self.journey_quests_layout = None
        self.journey_balance_label = None
        self.journey_rebirth_label = None
        self.journey_tier_label = None
        self.journey_rebirth_button = None
        self.journey_select_button = None
        self.journey_advance_button = None
        self.journey_preview_pack_id = None
        self.journey_opus_circles = []
        self.pack_selection_page = None
        self.pack_selection_layout = None

        self.pages = QStackedWidget()
        self.page_names = [
            "Journey",
            "Pack Shop",
            "Nekudot",
            "Collection",
            "Settings"
        ]

        self.create_interface()
        self.apply_theme()


    # --------------------------------------------------
    # SOUND
    # --------------------------------------------------

    def play_card_sound(self, card):

        self.card_sound.stop()

        sound_path = card.get("sound")

        if not sound_path:
            return

        project_folder = os.path.dirname(
            os.path.abspath(__file__)
        )

        full_sound_path = os.path.join(
            project_folder,
            sound_path
        )

        if not os.path.exists(full_sound_path):
            print(f"Sound file not found: {full_sound_path}")
            return

        self.card_sound.setSource(
            QUrl.fromLocalFile(full_sound_path)
        )

        self.card_sound.play()

    # --------------------------------------------------
    # INTERFACE
    # --------------------------------------------------

    def create_interface(self):

        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(28, 22, 28, 22)
        main_layout.setSpacing(22)

        top_bar = QHBoxLayout()

        logo = QLabel("Soundboard RNG!")
        logo.setStyleSheet(
            "font-size: 23px; font-weight: 800;"
        )

        top_bar.addWidget(logo)
        top_bar.addStretch()

        self.nav_buttons = []

        for index, name in enumerate(self.page_names):

            button = QPushButton(name)
            button.setCursor(
                Qt.CursorShape.PointingHandCursor
            )

            button.clicked.connect(
                lambda checked=False, i=index:
                self.change_page(i)
            )

            top_bar.addWidget(button)
            self.nav_buttons.append(button)

        self.update_navigation_access()

        main_layout.addLayout(top_bar)

        self.status_label = QLabel("")
        self.status_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        self.status_label.setStyleSheet(
            "font-size: 13px; padding: 6px;"
        )

        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setObjectName("separator")

        main_layout.addWidget(separator)

        for name in self.page_names:
            self.pages.addWidget(self.create_page(name))

        self.reveal_page = QWidget()

        self.reveal_layout = QVBoxLayout(
            self.reveal_page
        )

        self.reveal_layout.setAlignment(
            Qt.AlignmentFlag.AlignTop
        )

        self.reveal_layout.setContentsMargins(
            12, 24, 12, 12
        )

        self.reveal_layout.setSpacing(20)

        self.pages.addWidget(self.reveal_page)

        # Hidden from navigation: used only when choosing a Journey pack.
        self.pack_selection_page = QWidget()
        self.pack_selection_layout = QVBoxLayout(
            self.pack_selection_page
        )
        self.pack_selection_layout.setContentsMargins(12, 24, 12, 12)
        self.pack_selection_layout.setSpacing(18)

        self.pages.addWidget(self.pack_selection_page)

        main_layout.addWidget(self.pages)

        self.change_page(0)

    # --------------------------------------------------
    # PACK CARD WIDGET
    # --------------------------------------------------

    def create_pack_card(
            self,
            pack_id,
            pack,
            button_text,
            show_contents=False
    ):

        pack_frame = QFrame()
        pack_frame.setObjectName("homePackCard")
        pack_frame.setFixedWidth(320)

        pack_layout = QVBoxLayout(pack_frame)
        pack_layout.setContentsMargins(12, 14, 12, 14)
        pack_layout.setSpacing(12)

        # PACK ARTWORK
        artwork = self.create_pack_artwork(pack)

        pack_layout.addWidget(
            artwork,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        # PACK NAME — directly below the artwork
        pack_name = QLabel(pack["name"])
        pack_name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        pack_name.setWordWrap(True)
        pack_name.setStyleSheet(
            "font-size: 18px; font-weight: 700;"
        )

        pack_layout.addWidget(pack_name)

        # OPEN BUTTONS
        open_button = QPushButton(button_text)
        open_button.setFixedSize(220, 44)
        open_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        open_button.clicked.connect(
            lambda checked=False, pid=pack_id:
            self.open_pack(pid)
        )

        pack_layout.addWidget(
            open_button,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        action_row = QHBoxLayout()

        auto_button = QPushButton("AUTO OPEN")
        auto_button.clicked.connect(
            lambda checked=False, pid=pack_id:
            self.start_auto_open(pid)
        )

        fast_button = QPushButton("FAST OPEN")
        fast_button.clicked.connect(
            lambda checked=False, pid=pack_id:
            self.open_pack(pid, fast_open=True)
        )

        action_row.addWidget(auto_button)
        action_row.addWidget(fast_button)

        pack_layout.addLayout(action_row)

        # PACK DETAILS
        pack_details = QLabel(
            f'{pack["price"]} Nekudot · '
            f'{pack["cards_per_opening"]} Card(s)'
        )

        pack_details.setAlignment(Qt.AlignmentFlag.AlignCenter)
        pack_details.setStyleSheet(
            "color: #999999; font-size: 13px;"
        )

        pack_layout.addWidget(pack_details)

        # PACK CONTENTS
        if show_contents:

            is_agenda_pack = (
                    str(pack_id).lower() in ("agenda", "agenda_pack")
                    or pack["name"].strip().lower() == "agenda pack"
            )

            if is_agenda_pack:

                agenda_description = QLabel(
                    "Every sound you ever heard."
                )

                agenda_description.setAlignment(
                    Qt.AlignmentFlag.AlignCenter
                )

                agenda_description.setWordWrap(True)

                agenda_description.setStyleSheet(
                    "font-size: 30px; font-weight: 1000;"
                )

                pack_layout.addWidget(agenda_description)

            else:

                contents_title = QLabel("Cards in this pack")
                contents_title.setStyleSheet(
                    "font-size: 13px; font-weight: 700;"
                )

                pack_layout.addWidget(contents_title)

                for card_id in pack["cards"]:
                    card = CARDS[card_id]

                    # Show the real name only if the player has discovered it.
                    discovered = self.collection.get(card_id, 0) > 0

                    card_name = (
                        card["name"] if discovered else "???"
                    )

                    row = QHBoxLayout()

                    name_label = QLabel(card_name)
                    row.addWidget(name_label)
                    row.addStretch()

                    rarity_label = QLabel(card["rarity"])
                    rarity_label.setStyleSheet(
                        f"""
                        color: {RARITY_COLORS.get(card["rarity"], "#999999")};
                        font-weight: 700;
                        """
                    )

                    row.addWidget(rarity_label)
                    pack_layout.addLayout(row)

        return pack_frame

    # --------------------------------------------------
    # PACK SHOP GRID
    # --------------------------------------------------

    def create_pack_grid(self, show_contents=False):

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        content = QWidget()
        grid = QGridLayout(content)

        grid.setContentsMargins(8, 8, 8, 8)
        grid.setHorizontalSpacing(20)
        grid.setVerticalSpacing(24)

        for column in range(3):
            grid.setColumnStretch(column, 1)

        index = 0

        for pack_id, pack in PACKS.items():

            # Opus Packs are earned through rebirth, not purchased.
            if pack_id == "opus_pack":
                continue

            pack_card = self.create_pack_card(
                pack_id,
                pack,
                "Ship It",
                show_contents
            )

            grid.addWidget(
                pack_card,
                index // 3,
                index % 3,
                Qt.AlignmentFlag.AlignHCenter
                | Qt.AlignmentFlag.AlignTop
            )

            index += 1

        scroll.setWidget(content)

        return scroll

    # --------------------------------------------------
    # PAGE CREATION
    # --------------------------------------------------

    def create_page(self, name):

        page = QWidget()
        layout = QVBoxLayout(page)

        layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        layout.setContentsMargins(12, 24, 12, 12)
        layout.setSpacing(16)

        if name not in ("Collection", "Journey"):

            title = QLabel(name)
            title.setStyleSheet(
                "font-size: 30px; font-weight: 700;"
            )

            layout.addWidget(title)

        if name == "Journey":

            if not self.game_mode:

                layout.addStretch()

                welcome = QLabel(
                    "Welcome to Soundboard RNG!"
                )
                welcome.setAlignment(Qt.AlignmentFlag.AlignCenter)
                welcome.setStyleSheet(
                    "font-size: 27px; font-weight: 800;"
                )

                description = QLabel(
                    "How would you like to play?"
                )
                description.setAlignment(Qt.AlignmentFlag.AlignCenter)
                description.setStyleSheet("font-size: 17px;")

                layout.addWidget(welcome)
                layout.addWidget(description)

                journey_button = QPushButton("Journey Mode")
                journey_button.setFixedSize(260, 55)
                journey_button.clicked.connect(
                    lambda: self.select_game_mode("Journey")
                )

                free_button = QPushButton("Free Play")
                free_button.setFixedSize(260, 55)
                free_button.clicked.connect(
                    lambda: self.select_game_mode("Free")
                )

                layout.addWidget(
                    journey_button,
                    alignment=Qt.AlignmentFlag.AlignCenter
                )

                layout.addWidget(
                    free_button,
                    alignment=Qt.AlignmentFlag.AlignCenter
                )

                layout.addStretch()

            elif self.game_mode == "Journey":

                self.create_journey_screen(layout)

            else:

                if self.all_major_opuses_collected():
                    message_text = (
                        "YOU DID IT , CHAINTRISH !\n\n"
                        "YOU COLLECTED ALL 6 MAJOR OPUSES !\n\n"
                        "You have completed Journey Mode !\n\n"
                        "Free Play , the Pack Shop , and the Nekudot Clicker "
                        "are now unlocked.\n\n"
                        "A special NEW PACK has been unlocked in the Pack Shop !"
                    )
                else:
                    message_text = (
                        "FREE PLAY\n\n"
                        "All packs and the Nekudot clicker are unlocked.\n\n"
                        "Enjoy opening packs and building your collection!"
                    )

                message = QLabel(message_text)

                message.setAlignment(Qt.AlignmentFlag.AlignCenter)
                message.setStyleSheet(
                    "font-size: 21px; font-weight: 700;"
                )

                layout.addStretch()
                layout.addWidget(message)
                layout.addStretch()

        elif name == "Pack Shop":

            self.shop_balance = QLabel(
                f"YOUR NEKUDOT: {self.coins}"
            )

            self.shop_balance.setStyleSheet(
                "font-size: 17px; font-weight: 700;"
            )

            layout.addWidget(self.shop_balance)
            layout.addWidget(
                self.create_pack_grid(show_contents=True),
                1
            )

        elif name == "Nekudot":

            description = QLabel(
                "Say something in VC"
            )

            description.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            description.setStyleSheet(
                "font-size: 16px; color: #999999;"
            )

            layout.addWidget(description)

            self.nekudot_area = QFrame()
            self.nekudot_area.setObjectName("nekudotArea")
            self.nekudot_area.setMinimumHeight(380)

            clicker_layout = QVBoxLayout(
                self.nekudot_area
            )

            clicker_layout.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            clicker_layout.setSpacing(24)

            self.nekudot_balance = QLabel(
                f"YOUR NEKUDOT: {self.coins}"
            )

            self.nekudot_balance.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            self.nekudot_balance.setStyleSheet(
                "font-size: 20px; font-weight: 700;"
            )

            clicker_layout.addWidget(
                self.nekudot_balance
            )

            self.nekudot_result = QLabel("Ready?")
            self.nekudot_result.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            self.nekudot_result.setStyleSheet(
                "font-size: 25px; font-weight: 800;"
            )

            clicker_layout.addWidget(
                self.nekudot_result
            )

            self.nekudot_button = QPushButton("CLICK!")
            self.nekudot_button.setFixedSize(180, 100)

            self.nekudot_button.clicked.connect(
                self.click_nekudot
            )

            clicker_layout.addWidget(
                self.nekudot_button,
                alignment=Qt.AlignmentFlag.AlignCenter
            )

            layout.addWidget(self.nekudot_area)
            layout.addStretch()

        elif name == "Collection":

            self.collection_scroll = QScrollArea()
            self.collection_scroll.setWidgetResizable(True)
            self.collection_scroll.setFrameShape(
                QFrame.Shape.NoFrame
            )

            self.collection_content = QWidget()

            self.collection_layout = QVBoxLayout(
                self.collection_content
            )

            self.collection_layout.setContentsMargins(
                0, 0, 0, 0
            )

            self.collection_layout.setSpacing(16)
            self.collection_layout.setAlignment(
                Qt.AlignmentFlag.AlignTop
            )

            self.collection_scroll.setWidget(
                self.collection_content
            )

            layout.addWidget(self.collection_scroll, 1)
            self.refresh_collection()

        elif name == "Settings":

            theme_title = QLabel("Appearance")
            theme_title.setStyleSheet(
                "font-size: 20px; font-weight: 700;"
            )

            layout.addWidget(theme_title)

            light_button = QPushButton("Light Mode")
            light_button.clicked.connect(
                lambda: self.set_theme(False)
            )

            layout.addWidget(light_button)

            dark_button = QPushButton("Dark Mode")
            dark_button.clicked.connect(
                lambda: self.set_theme(True)
            )

            layout.addWidget(dark_button)
            layout.addSpacing(20)

            auto_open_title = QLabel("AUTO OPEN — SKIP RARITY EFFECTS")
            auto_open_title.setStyleSheet(
                "font-size: 20px; font-weight: 700;"
            )
            layout.addWidget(auto_open_title)

            auto_open_description = QLabel(
                "Checked rarities will appear immediately during AUTO OPEN, "
                "without their reveal animation or card sound. "
                "Manual pack openings are not affected."
            )
            auto_open_description.setWordWrap(True)
            auto_open_description.setStyleSheet(
                "color: #999999; font-size: 13px;"
            )
            layout.addWidget(auto_open_description)

            self.auto_skip_buttons = {}
            for rarity in ("Common", "Rare", "Epic", "Legendary"):
                skip_button = QPushButton()
                skip_button.setCheckable(True)
                skip_button.setChecked(
                    rarity in self.auto_skip_rarities
                )
                skip_button.setMinimumWidth(260)
                self.update_auto_skip_button_text(skip_button, rarity)
                skip_button.toggled.connect(
                    lambda checked, current_rarity=rarity,
                    current_button=skip_button:
                    self.set_auto_skip_rarity(
                        current_rarity, checked, current_button
                    )
                )
                layout.addWidget(skip_button)
                self.auto_skip_buttons[rarity] = skip_button

            layout.addSpacing(20)

            journey_title = QLabel("Journey Settings")
            journey_title.setStyleSheet(
                "font-size: 20px; font-weight: 700;"
            )

            layout.addWidget(journey_title)

            reset_journey_button = QPushButton("Reset Journey")
            reset_journey_button.clicked.connect(
                self.reset_journey
            )

            layout.addWidget(reset_journey_button)
            layout.addSpacing(20)

            reset_everything_button = QPushButton(
                "RESET EVERYTHING"
            )

            reset_everything_button.setStyleSheet(
                "QPushButton { color: #E05252; font-weight: 800; }"
            )

            reset_everything_button.clicked.connect(
                self.reset_everything
            )

            layout.addWidget(reset_everything_button)

        if name not in (
            "Collection",
            "Journey",
            "Pack Shop",
            "Nekudot"
        ):
            layout.addStretch()

        return page

    def update_auto_skip_button_text(self, button, rarity):
        enabled = button.isChecked()
        state_text = "ON — SKIP" if enabled else "OFF — PLAY"
        button.setText(f"{rarity.upper()}: {state_text}")

        color = RARITY_COLORS.get(rarity, "#999999")
        if enabled:
            button.setStyleSheet(
                f"QPushButton {{ border: 2px solid {color}; "
                "font-weight: 800; }}"
            )
        else:
            button.setStyleSheet("font-weight: 600;")

    def set_auto_skip_rarity(self, rarity, checked, button=None):
        if checked:
            self.auto_skip_rarities.add(rarity)
        else:
            self.auto_skip_rarities.discard(rarity)

        save_progress(f"auto_skip_{rarity}", str(bool(checked)))

        if button is not None:
            self.update_auto_skip_button_text(button, rarity)

    # --------------------------------------------------
    # JOURNEY SCREEN
    # --------------------------------------------------

    def create_journey_screen(self, layout):

        body = QHBoxLayout()
        body.setSpacing(22)

        # QUESTS PANEL
        quest_panel = QFrame()
        quest_panel.setObjectName("journeyPanel")
        quest_panel.setMinimumWidth(280)
        quest_panel.setMaximumWidth(380)

        quest_panel_layout = QVBoxLayout(quest_panel)
        quest_panel_layout.setContentsMargins(16, 16, 16, 16)
        quest_panel_layout.setSpacing(14)

        quest_title = QLabel("QUESTS")
        quest_title.setStyleSheet(
            "font-size: 21px; font-weight: 800;"
        )

        quest_panel_layout.addWidget(quest_title)

        self.journey_quests_layout = QVBoxLayout()
        self.journey_quests_layout.setSpacing(14)

        quest_panel_layout.addLayout(self.journey_quests_layout)
        quest_panel_layout.addStretch()

        self.refresh_journey_quests()

        body.addWidget(quest_panel, 1)

        # SELECTED PACK PANEL
        pack_panel = QFrame()
        pack_panel.setObjectName("journeyPanel")

        pack_panel_layout = QVBoxLayout(pack_panel)
        pack_panel_layout.setContentsMargins(18, 16, 18, 16)
        pack_panel_layout.setSpacing(14)

        heading = QLabel("YOUR CHOSEN PACK")
        heading.setAlignment(Qt.AlignmentFlag.AlignCenter)
        heading.setStyleSheet(
            "font-size: 17px; font-weight: 800;"
        )

        pack_panel_layout.addWidget(heading)

        self.journey_pack_label = QLabel("")
        self.journey_pack_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        self.journey_pack_label.setStyleSheet(
            "font-size: 23px; font-weight: 800;"
        )

        pack_panel_layout.addWidget(self.journey_pack_label)

        self.journey_artwork = QLabel("PACK ARTWORK")
        self.journey_artwork.setObjectName("journeyArtwork")
        self.journey_artwork.setFixedSize(220, 280)
        self.journey_artwork.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        pack_panel_layout.addWidget(
            self.journey_artwork,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        self.journey_pack_details = QLabel("")
        self.journey_pack_details.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        pack_panel_layout.addWidget(self.journey_pack_details)

        self.journey_open_button = QPushButton("OPEN PACK")
        self.journey_open_button.setFixedSize(230, 48)
        self.journey_open_button.clicked.connect(
            self.open_selected_journey_pack
        )

        pack_panel_layout.addWidget(
            self.journey_open_button,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        journey_open_actions = QHBoxLayout()
        self.journey_auto_button = QPushButton("AUTO OPEN")
        self.journey_auto_button.clicked.connect(
            self.start_selected_journey_auto_open
        )
        self.journey_fast_button = QPushButton("FAST OPEN")
        self.journey_fast_button.clicked.connect(
            self.fast_open_selected_journey_pack
        )
        journey_open_actions.addWidget(self.journey_auto_button)
        journey_open_actions.addWidget(self.journey_fast_button)
        pack_panel_layout.addLayout(journey_open_actions)

        self.journey_advance_button = QPushButton("ADVANCE")
        self.journey_advance_button.setFixedSize(230, 48)
        self.journey_advance_button.clicked.connect(
            self.advance_journey
        )

        pack_panel_layout.addWidget(
            self.journey_advance_button,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        pack_panel_layout.addStretch()

        body.addWidget(pack_panel, 2)

        layout.addLayout(body, 1)

        # Six small, unlabeled circles show which Major Opuses are owned.
        opus_indicator_row = QHBoxLayout()
        opus_indicator_row.addStretch()
        self.journey_opus_circles = []

        for _ in MAJOR_OPUS_IDS:
            circle = QFrame()
            circle.setFixedSize(15, 15)
            circle.setObjectName("journeyOpusIndicator")
            self.journey_opus_circles.append(circle)
            opus_indicator_row.addWidget(circle)

        opus_indicator_row.setSpacing(7)
        layout.addLayout(opus_indicator_row)
        self.update_journey_opus_indicators()

        self.update_journey_pack_display()
        self.refresh_journey_status()

    def update_journey_opus_indicators(self):
        if not self.journey_opus_circles:
            return

        for circle, card_id in zip(self.journey_opus_circles, MAJOR_OPUS_IDS):
            owned = self.collection.get(card_id, 0) > 0
            if owned:
                circle.setStyleSheet(
                    "QFrame#journeyOpusIndicator {"
                    "background-color: #d5a33d;"
                    "border: 2px solid #f5c542;"
                    "border-radius: 7px;"
                    "}"
                )
            else:
                circle.setStyleSheet(
                    "QFrame#journeyOpusIndicator {"
                    "background-color: transparent;"
                    "border: 2px solid #8a6a2c;"
                    "border-radius: 7px;"
                    "}"
                )

    def show_pack_selection_screen(self):

        if self.pack_selection_page is None:
            return

        self.clear_layout(self.pack_selection_layout)

        tier = self.journey_manager.get_current_tier()

        if tier == 1:
            title_text = "CHOOSE YOUR STARTING PACK"
        elif tier == 5:
            title_text = "THE FINAL CHOICE: OPUS PACK"
        else:
            title_text = "CHOOSE YOUR NEXT PACK"

        title = QLabel(title_text)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(
            "font-size: 28px; font-weight: 800;"
        )

        subtitle = QLabel(
            "Open the Opus Pack to proceed."
            if tier == 5 else
            "All packs below have equal chances.."
        )
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet(
            "font-size: 14px; color: #999999;"
        )

        self.pack_selection_layout.addWidget(title)
        self.pack_selection_layout.addWidget(subtitle)

        pack_ids = self.journey_manager.get_current_tier_pack_ids()

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        content = QWidget()
        grid = QGridLayout(content)
        grid.setContentsMargins(8, 12, 8, 12)
        grid.setHorizontalSpacing(18)
        grid.setVerticalSpacing(18)

        # Tier 3 is a 2-by-2 grid; Tier 4 remains a 3-by-2 grid.
        # The single Opus Pack card spans both columns and is centered.
        if tier in (3, 5):
            columns = 2
        elif len(pack_ids) > 2:
            columns = 3
        else:
            columns = 2

        for column in range(columns):
            grid.setColumnStretch(column, 1)

        for index, pack_id in enumerate(pack_ids):
            pack = PACKS[pack_id]

            card = QFrame()
            card.setObjectName("journeyChoiceCard")
            card.setMinimumWidth(240)

            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(12, 12, 12, 12)
            card_layout.setSpacing(10)

            artwork = self.create_pack_artwork(pack)

            card_layout.addWidget(
                artwork,
                alignment=Qt.AlignmentFlag.AlignCenter
            )

            name = QLabel(pack["name"])
            name.setAlignment(Qt.AlignmentFlag.AlignCenter)
            name.setWordWrap(True)
            name.setStyleSheet(
                "font-size: 18px; font-weight: 800;"
            )

            card_layout.addWidget(name)

            details = QLabel(
                f'{pack["cards_per_opening"]} Card(s)'
                if self.game_mode == "Journey" else
                f'{pack["price"]} Nekudot · '
                f'{pack["cards_per_opening"]} Card(s)'
            )
            details.setAlignment(Qt.AlignmentFlag.AlignCenter)
            details.setStyleSheet(
                "color: #999999; font-size: 13px;"
            )

            card_layout.addWidget(details)

            choose_button = QPushButton("CHOOSE THIS PACK")
            choose_button.setFixedHeight(42)
            choose_button.clicked.connect(
                lambda checked=False, pid=pack_id:
                self.choose_journey_pack(pid)
            )

            card_layout.addWidget(choose_button)

            if tier == 5:
                grid.addWidget(
                    card,
                    0,
                    0,
                    1,
                    2,
                    Qt.AlignmentFlag.AlignHCenter
                    | Qt.AlignmentFlag.AlignTop
                )
            else:
                grid.addWidget(
                    card,
                    index // columns,
                    index % columns,
                    Qt.AlignmentFlag.AlignHCenter
                    | Qt.AlignmentFlag.AlignTop
                )

        scroll.setWidget(content)

        self.pack_selection_layout.addWidget(scroll, 1)

        self.pages.setCurrentWidget(self.pack_selection_page)

    def choose_journey_pack(self, pack_id):

        if not self.journey_manager.select_pack(pack_id):
            self.status_label.setText(
                "You cannot change your pack choice during this Journey tier."
            )
            return

        self.status_label.setText(
            f"{PACKS[pack_id]['name']} selected!"
        )

        self.rebuild_journey_page()
        self.change_page(0)

    # --------------------------------------------------
    # JOURNEY QUESTS
    # --------------------------------------------------

    def refresh_journey_quests(self):

        if self.journey_quests_layout is None:
            return

        self.clear_layout(self.journey_quests_layout)

        quests = self.journey_manager.get_current_quests()

        if not quests:
            stage_label = QLabel(
                "Open the Opus Pack once. Then you can rebirth."
            )
            stage_label.setWordWrap(True)
            stage_label.setStyleSheet(
                "font-size: 14px; font-weight: 700; color: #999999;"
            )
            self.journey_quests_layout.addWidget(stage_label)
            return

        for quest in quests:

            is_golden = quest.get("golden", False)
            quest_box = QFrame()
            quest_box.setObjectName("journeyGoldenQuest" if is_golden else "journeyQuest")
            if is_golden:
                quest_box.setStyleSheet(
                    "QFrame#journeyGoldenQuest {"
                    "background-color: #33280f;"
                    "border: 2px solid #d5a33d;"
                    "border-radius: 9px;"
                    "}"
                )

            quest_layout = QVBoxLayout(quest_box)
            quest_layout.setContentsMargins(10, 10, 10, 10)
            quest_layout.setSpacing(6)

            if is_golden:
                golden_label = QLabel("GOLDEN QUEST")
                golden_label.setStyleSheet(
                    "font-size: 11px; font-weight: 900; color: #f5c542;"
                )
                quest_layout.addWidget(golden_label)

            description = QLabel(
                quest.get("description", "")
            )

            description.setWordWrap(True)
            description.setStyleSheet(
                "font-size: 15px; color: #f5c542;" if is_golden
                else "font-size: 15px; color: #999999;"
            )

            quest_layout.addWidget(description)

            target = max(1, int(quest.get("target", 1)))
            progress = int(quest.get("progress", 0))
            completed = quest.get("completed", False)

            progress_bar = QProgressBar()
            progress_bar.setRange(0, target)
            progress_bar.setValue(min(progress, target))
            progress_bar.setTextVisible(True)
            progress_fill = "#d5a33d" if is_golden else "#22c55e"
            progress_border = "#d5a33d" if is_golden else "#555555"
            progress_bar.setStyleSheet(f"""
                QProgressBar {{
                    border: 1px solid {progress_border};
                    border-radius: 5px;
                    text-align: center;
                    background-color: #333333;
                    min-height: 16px;
                }}
                QProgressBar::chunk {{
                    background-color: {progress_fill};
                    border-radius: 4px;
                }}
            """)

            quest_layout.addWidget(progress_bar)

            progress_text = QLabel(
                "COMPLETED" if completed else "Progress"
            )
            progress_text.setStyleSheet(
                "font-size: 12px; font-weight: 700; color: #f5c542;"
                if is_golden else
                "font-size: 12px; font-weight: 700;"
            )
            quest_layout.addWidget(progress_text)

            self.journey_quests_layout.addWidget(
                quest_box
            )

    # --------------------------------------------------
    # JOURNEY PACK SLIDER
    # --------------------------------------------------

    def update_journey_pack_display(self):

        if self.journey_pack_label is None:
            return

        selected_pack_id = self.journey_manager.get_selected_pack()

        if not selected_pack_id:
            self.journey_pack_label.setText(
                "No pack selected"
            )

            self.journey_artwork.setPixmap(QPixmap())
            self.journey_artwork.setText("CHOOSE A PACK")

            self.journey_pack_details.setText(
                "Choose your pack to begin this tier."
            )

            self.journey_open_button.setEnabled(False)

            if hasattr(self, "journey_auto_button"):
                self.journey_auto_button.setEnabled(False)
                self.journey_fast_button.setEnabled(False)

            return

        pack = PACKS[selected_pack_id]

        self.journey_pack_label.setText(pack["name"])

        artwork_path = pack.get("artwork")

        if artwork_path:
            artwork_path = resource_path(artwork_path)

        if artwork_path and os.path.exists(artwork_path):

            pixmap = QPixmap(artwork_path)

            self.journey_artwork.setPixmap(
                pixmap.scaled(
                    self.journey_artwork.width(),
                    self.journey_artwork.height(),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
            )

            self.journey_artwork.setText("")

        else:

            self.journey_artwork.setPixmap(QPixmap())
            self.journey_artwork.setText("PACK ARTWORK")

        self.journey_artwork.setStyleSheet("""
            QLabel#journeyArtwork {
                border: 1px dashed #888888;
                border-radius: 10px;
                background-color: palette(alternate-base);
                color: #888888;
                font-size: 12px;
                font-weight: 700;
            }
        """)

        self.journey_pack_details.setText(
            f'{pack["cards_per_opening"]} Cards'
        )

        ready_for_advance = self.journey_manager.is_ready_for_advance()
        ready_for_rebirth = self.journey_manager.is_ready_for_rebirth()

        can_open = not ready_for_advance and not ready_for_rebirth

        self.journey_open_button.setEnabled(can_open)

        if hasattr(self, "journey_auto_button"):
            self.journey_auto_button.setEnabled(can_open)
            self.journey_fast_button.setEnabled(can_open)

        if self.journey_advance_button is not None:
            self.journey_advance_button.setEnabled(
                ready_for_advance or ready_for_rebirth
            )

            self.journey_advance_button.setText(
                "REBIRTH" if ready_for_rebirth else "ADVANCE"
            )

    def advance_journey(self):

        if self.journey_manager.is_ready_for_rebirth():
            self.claim_opus_and_rebirth()
            return

        if not self.journey_manager.is_ready_for_advance():
            self.status_label.setText(
                "Complete all five quests before advancing."
            )
            return

        if not self.journey_manager.advance_tier():
            return

        self.show_pack_selection_screen()

    def open_selected_journey_pack(self):

        pack_id = self.journey_manager.get_selected_pack()

        if not pack_id:
            self.status_label.setText(
                "Choose a pack first!"
            )
            return

        self.open_pack(pack_id)

    def start_selected_journey_auto_open(self):
        pack_id = self.journey_manager.get_selected_pack()
        if not pack_id:
            self.status_label.setText("Choose a pack first!")
            return
        self.start_auto_open(pack_id)

    def fast_open_selected_journey_pack(self):
        pack_id = self.journey_manager.get_selected_pack()
        if not pack_id:
            self.status_label.setText("Choose a pack first!")
            return
        self.open_pack(pack_id, fast_open=True)

    def start_auto_open(self, pack_id):
        """Open the same pack repeatedly until Close Pack is clicked."""
        self.auto_open_pack_id = pack_id
        self.open_pack(pack_id)

    # --------------------------------------------------
    # JOURNEY REBIRTH
    # --------------------------------------------------

    def claim_opus_and_rebirth(self):

        if not self.journey_manager.is_ready_for_rebirth():
            self.status_label.setText(
                "Open the Opus Pack before rebirthing."
            )
            return

        # Check completion before rebirth resets the Journey cycle.
        all_six_major_opuses = self.all_major_opuses_collected()

        rebirth_started = self.journey_manager.perform_rebirth(
            self.collection
        )

        if not rebirth_started:
            self.status_label.setText(
                "Rebirth could not be completed. Please try again."
            )
            return

        self.collection = load_collection()
        self.update_balance()
        self.refresh_collection()

        if all_six_major_opuses:
            # The Journey rebirth is completed first; the reward for
            # completing the full Major Opus collection is Free Mode.
            self.game_mode = "Free"
            save_progress("game_mode", "Free")
            self.status_label.setText(
                "CONGRATULATIONS! You collected all six Major Opuses. "
                "Free Play, the Pack Shop, and the Nekudot Clicker are unlocked!"
            )
        else:
            self.status_label.setText(
                "Rebirth complete! Choose Yanny or Laurel to begin again."
            )

        self.update_navigation_access()

        # No bonus Opus is granted. If all six were collected, the
        # rebuilt Journey tab now displays the Free Play congratulations.
        self.rebuild_journey_page()

    # --------------------------------------------------
    # JOURNEY STATUS
    # --------------------------------------------------

    def refresh_journey_status(self):

        if self.game_mode != "Journey":
            return

        if self.journey_advance_button is not None:
            ready_for_advance = self.journey_manager.is_ready_for_advance()
            ready_for_rebirth = self.journey_manager.is_ready_for_rebirth()

            self.journey_advance_button.setEnabled(
                ready_for_advance or ready_for_rebirth
            )
            self.journey_advance_button.setText(
                "REBIRTH" if ready_for_rebirth else "ADVANCE"
            )

    def refresh_journey_page(self):

        if self.game_mode != "Journey":
            return

        self.rebuild_journey_page()

    # --------------------------------------------------
    # NEKUDOT CLICKER
    # --------------------------------------------------

    def click_nekudot(self):

        if not (
                self.game_mode == "Free"
                or self.journey_features_unlocked()
        ):
            self.status_label.setText(
                "Nekudot is locked until you collect all six Major Opuses."
            )
            return

        outcomes = [0, 100, 200, 300, 400, 500]
        probabilities = [25, 30, 20, 15, 5, 5]

        reward = random.choices(
            outcomes,
            weights=probabilities,
            k=1
        )[0]

        if reward == 0:

            self.nekudot_result.setText(
                "You get Credit !"
            )

            self.nekudot_result.setStyleSheet(
                "font-size: 25px; font-weight: 800;"
            )

            return

        self.coins += reward
        save_coins(self.coins)
        self.update_balance()

        reward_colors = {
            100: "#9ad46c",
            200: "#00C853",
            300: "#2196F3",
            400: "#A020F0",
            500: "#FFD700",
        }

        reward_color = reward_colors[reward]

        self.nekudot_result.setText(
            f"You Get {reward} Nekudot !"
        )

        self.nekudot_result.setStyleSheet(
            f"""
            font-size: 25px;
            font-weight: 800;
            color: {reward_color};
            """
        )

        self._flash_nekudot_area(reward_color)

    def _flash_nekudot_area(self, color):

        self.nekudot_flash_generation += 1
        generation = self.nekudot_flash_generation

        def flash_step(step):

            if generation != self.nekudot_flash_generation:
                return

            if step >= 6:

                self.nekudot_area.setStyleSheet("""
                    QFrame#nekudotArea {
                        background-color: transparent;
                        border: 1px solid #777777;
                        border-radius: 14px;
                    }
                """)

                return

            if step % 2 == 0:

                self.nekudot_area.setStyleSheet(
                    f"""
                    QFrame#nekudotArea {{
                        background-color: {color};
                        border: 2px solid {color};
                        border-radius: 14px;
                    }}
                    """
                )

            else:

                self.nekudot_area.setStyleSheet("""
                    QFrame#nekudotArea {
                        background-color: transparent;
                        border: 1px solid #777777;
                        border-radius: 14px;
                    }
                """)

            QTimer.singleShot(
                140,
                lambda: flash_step(step + 1)
            )

        flash_step(0)

    # --------------------------------------------------
    # NAVIGATION
    # --------------------------------------------------

    def select_game_mode(self, mode):

        self.game_mode = mode
        save_progress("game_mode", mode)

        if mode == "Journey":
            self.journey_manager.start_journey()

        self.update_navigation_access()

        self.status_label.setText(
            f"{mode} Mode selected."
        )

        if (
                mode == "Journey"
                and self.journey_manager.is_awaiting_pack_selection()
        ):
            self.show_pack_selection_screen()
        else:
            self.rebuild_journey_page()
            self.change_page(0)

    def all_major_opuses_collected(self):

        return all(
            self.collection.get(card_id, 0) > 0
            for card_id in MAJOR_OPUS_IDS
        )

    def journey_features_unlocked(self):

        return (
            self.game_mode == "Journey"
            and self.all_major_opuses_collected()
        )

    def update_navigation_access(self):

        if not hasattr(self, "nav_buttons"):
            return

        unlocked = (
            self.game_mode == "Free"
            or self.journey_features_unlocked()
        )

        for index in (1, 2):

            button = self.nav_buttons[index]
            button.setEnabled(unlocked)

            if not unlocked:
                button.setToolTip(
                    "Collect all six Major Opuses to unlock this section."
                )
            else:
                button.setToolTip("")

    def change_page(self, index):

        if index in (1, 2):

            unlocked = (
                self.game_mode == "Free"
                or self.journey_features_unlocked()
            )

            if not unlocked:
                self.status_label.setText(
                    "Collect all six Major Opuses to unlock this section."
                )
                return

        self.pages.setCurrentIndex(index)

        for i, button in enumerate(self.nav_buttons):

            button.setProperty("active", i == index)

            button.style().unpolish(button)
            button.style().polish(button)

        if index == 3:
            self.refresh_collection()

    # --------------------------------------------------
    # THEMES
    # --------------------------------------------------

    def set_theme(self, dark_mode):

        self.dark_mode = dark_mode
        save_progress("dark_mode", str(dark_mode))
        self.apply_theme()

    def toggle_theme(self):

        self.set_theme(not self.dark_mode)

    # --------------------------------------------------
    # RESET OPTIONS
    # --------------------------------------------------

    def reset_journey(self):

        answer = QMessageBox.question(
            self,
            "Reset Journey",
            "Are you sure you want to reset your game mode "
            "and Journey progress?\n\n"
            "Your collection will be kept, but your Nekudot "
            "balance will return to 5000.",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        self.journey_manager.reset_journey()

        self.game_mode = ""
        self.coins = 5000

        save_progress("game_mode", "")
        save_coins(self.coins)
        save_collection(self.collection)

        self.update_balance()
        self.update_navigation_access()

        self.status_label.setText(
            "Game mode reset. Choose how you want to play."
        )

        self.rebuild_journey_page()
        self.change_page(0)

    def reset_everything(self):

        answer = QMessageBox.question(
            self,
            "RESET EVERYTHING",
            "This will permanently erase your balance, "
            "collection, and Journey progress.\n\n"
            "Are you absolutely sure?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        self.journey_manager.reset_journey()

        self.game_mode = ""
        self.coins = 5000
        self.collection = {}

        save_progress("game_mode", "")
        save_coins(self.coins)
        save_collection(self.collection)

        self.update_balance()
        self.refresh_collection()
        self.update_navigation_access()

        self.status_label.setText(
            "Everything has been reset."
        )

        self.rebuild_journey_page()
        self.change_page(0)

    def rebuild_journey_page(self):

        old_page = self.pages.widget(0)
        new_page = self.create_page("Journey")

        self.pages.removeWidget(old_page)
        old_page.deleteLater()

        self.pages.insertWidget(0, new_page)

        self.update_navigation_access()

        if (
                self.game_mode == "Journey"
                and self.journey_manager.is_awaiting_pack_selection()
        ):
            self.show_pack_selection_screen()
        else:
            self.pages.setCurrentIndex(0)

    # --------------------------------------------------
    # PACK UNLOCKS
    # --------------------------------------------------

    def is_pack_unlocked(self, pack_id):

        if self.game_mode == "Free":
            return True

        if self.game_mode == "Journey":

            if self.journey_features_unlocked():
                return True

            return self.journey_manager.is_pack_unlocked(pack_id)

        return False

    def refresh_pack_shop(self):
        """Rebuild Pack Shop card lists so newly discovered names appear immediately."""
        if self.pages.count() <= 1:
            return

        old_page = self.pages.widget(1)
        if old_page is None:
            return

        new_page = self.create_page("Pack Shop")
        self.pages.removeWidget(old_page)
        old_page.deleteLater()
        self.pages.insertWidget(1, new_page)

    # --------------------------------------------------
    # PACK OPENING
    # --------------------------------------------------

    def open_pack(self, pack_id, fast_open=False):

        if fast_open:
            self.auto_open_pack_id = None

        if pack_id not in PACKS:
            self.status_label.setText(
                "This pack does not exist."
            )
            self.auto_open_pack_id = None
            return

        if self.game_mode == "Journey":

            if not self.journey_manager.is_pack_unlocked(pack_id):
                self.status_label.setText(
                    "This pack has not been unlocked yet."
                )
                return

            if self.journey_manager.get_selected_pack() != pack_id:
                self.status_label.setText(
                    "You must use the pack you chose for this Journey."
                )
                return

            if self.journey_manager.state.get("ready_for_rebirth", False):
                self.status_label.setText(
                    "Claim your Major Opus before continuing."
                )
                return

        elif self.game_mode != "Free":

            self.status_label.setText(
                "Choose a game mode first."
            )
            return

        pack = PACKS[pack_id]

        # Journey packs are free and do not use the Nekudot balance.
        if self.game_mode == "Free" and self.coins < pack["price"]:
            self.status_label.setText(
                "Not enough Nekudot to open this pack."
            )
            self.auto_open_pack_id = None
            return

        revealed_cards = []
        obtained_card_ids = []

        # OPUS PACK: give an unowned Major Opus if possible.
        # If all six are already owned, give a random one.
        if pack_id == "opus_pack":

            missing_opuses = [
                card_id
                for card_id in MAJOR_OPUS_IDS
                if card_id in pack["cards"]
                   and self.collection.get(card_id, 0) <= 0
            ]

            if missing_opuses:
                chosen_card_id = random.choice(missing_opuses)
            else:
                chosen_card_id = random.choice(
                    [
                        card_id
                        for card_id in MAJOR_OPUS_IDS
                        if card_id in pack["cards"]
                    ]
                )

            obtained_card_ids.append(chosen_card_id)
            revealed_cards.append(CARDS[chosen_card_id])


        # ALL OTHER PACKS: retain normal rarity probabilities.
        else:

            rarity_groups = {}

            for card_id in pack["cards"]:
                card = CARDS[card_id]

                rarity_groups.setdefault(
                    card["rarity"], []
                ).append(card_id)

            probabilities = pack["rarity_probabilities"]

            eligible_rarities = [
                rarity
                for rarity, cards in rarity_groups.items()
                if probabilities.get(rarity, 0) > 0
            ]

            if not eligible_rarities:
                self.status_label.setText(
                    "This pack has no eligible cards."
                )
                self.auto_open_pack_id = None
                return

            weights = [
                probabilities[rarity]
                for rarity in eligible_rarities
            ]

            for _ in range(pack["cards_per_opening"]):
                chosen_rarity = random.choices(
                    eligible_rarities,
                    weights=weights,
                    k=1
                )[0]

                chosen_card_id = random.choice(
                    rarity_groups[chosen_rarity]
                )

                revealed_cards.append(CARDS[chosen_card_id])
                obtained_card_ids.append(chosen_card_id)

        # Record Journey progress before updating the lifetime collection.
        if self.game_mode == "Journey":

            result = self.journey_manager.record_pack_opened(
                pack_id,
                obtained_card_ids
            )

            if result.get("error"):
                self.status_label.setText(result["error"])
                return

        # Record obtained cards in the collection.
        for card_id in obtained_card_ids:
            self.collection[card_id] = (
                    self.collection.get(card_id, 0) + 1
            )

        # Only Free Play spends Nekudot. Journey packs are unlimited.
        if self.game_mode == "Free":
            self.coins -= pack["price"]
            save_coins(self.coins)

        save_collection(self.collection)
        self.update_balance()
        self.refresh_collection()
        self.refresh_pack_shop()

        if self.game_mode == "Journey":
            self.update_journey_opus_indicators()

        if self.game_mode == "Journey":
            self.status_label.setText(
                "Journey pack opened! No Nekudot are used or awarded."
            )
        else:
            self.status_label.setText(
                f"{self.coins} NEKUDOT"
            )

        if self.game_mode == "Journey":
            self.refresh_journey_quests()
            self.update_journey_pack_display()
            self.refresh_journey_status()

        self.show_revealed_cards(
            revealed_cards,
            pack["name"],
            pack.get("artwork"),
            fast_open=fast_open
        )



    # --------------------------------------------------
    # CARD REVEAL ANIMATIONS
    # --------------------------------------------------

    def show_revealed_cards(self, cards, pack_name, pack_artwork=None, fast_open=False):

        self._reveal_generation += 1
        generation = self._reveal_generation
        self.card_sound.stop()

        for animation in self._reveal_animations:
            animation.stop()
        self._reveal_animations.clear()
        self.clear_layout(self.reveal_layout)

        # Pack artwork and name are centred above the cards.
        header = QVBoxLayout()
        header.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        header.setSpacing(7)

        artwork = self.create_pack_artwork(
            {"artwork": pack_artwork}, width=125, height=155
        )
        header.addWidget(artwork, alignment=Qt.AlignmentFlag.AlignHCenter)

        title = QLabel(pack_name)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(
            "font-size: 25px; font-weight: 900; letter-spacing: 1px;"
        )
        header.addWidget(title)
        self.reveal_layout.addLayout(header)

        self.reveal_hint = QLabel("Shipping it ...")
        self.reveal_hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.reveal_hint.setStyleSheet(
            "color: #999999; font-size: 13px; font-weight: 600;"
        )
        self.reveal_layout.addWidget(self.reveal_hint)

        grid = QGridLayout()
        grid.setSpacing(14)
        grid.setContentsMargins(4, 4, 4, 4)
        for column in range(len(cards)):
            grid.setColumnStretch(column, 1)

        animation_settings = {
            "Common": {"duration": 350, "pause": 180, "effect": "fade"},
            "Rare": {"duration": 500, "pause": 220, "effect": "fade"},
            "Epic": {"duration": 850, "pause": 400, "effect": "pulse"},
            "Legendary": {"duration": 1250, "pause": 550, "effect": "flash"},
            "Opus": {"duration": 1750, "pause": 850, "effect": "burst"},
        }
        card_surfaces = {
            "Common": ("#292929", "#202020"),
            "Rare": ("#172B43", "#202020"),
            "Epic": ("#38204F", "#21182F"),
            "Legendary": ("#554018", "#2B2112"),
            "Opus": ("#542044", "#25142D"),
        }

        reveal_items = []
        for index, card in enumerate(cards):
            rarity_name = card["rarity"]
            border_color = RARITY_COLORS.get(rarity_name, "#777777")
            surface_top, surface_bottom = card_surfaces.get(
                rarity_name, card_surfaces["Common"]
            )

            card_name = card["name"]
            name_line_count = max(1, (len(card_name) + 17) // 18)
            card_height = max(230, 190 + (name_line_count - 1) * 28)

            card_frame = QFrame()
            card_frame.setObjectName("revealedCard")
            card_frame.setMinimumSize(170, 0)
            card_frame.setMaximumHeight(0)
            card_frame.setSizePolicy(
                QSizePolicy.Policy.Expanding,
                QSizePolicy.Policy.Fixed
            )

            card_layout = QVBoxLayout(card_frame)
            card_layout.setContentsMargins(16, 18, 16, 18)
            card_layout.setSpacing(12)

            rarity = QLabel(f"✦  {rarity_name.upper()}  ✦")
            rarity.setAlignment(Qt.AlignmentFlag.AlignCenter)
            rarity.setStyleSheet(f"""
                QLabel {{
                    color: {border_color};
                    font-size: 12px;
                    font-weight: 900;
                    letter-spacing: 2px;
                    padding: 7px 10px;
                    background-color: rgba(0, 0, 0, 45);
                    border: 1px solid {border_color};
                    border-radius: 8px;
                }}
            """)

            display_name = card_name
            if " " not in display_name and len(display_name) > 18:
                display_name = "\n".join(
                    display_name[i:i + 18]
                    for i in range(0, len(display_name), 18)
                )

            name = QLabel(display_name)
            name.setAlignment(Qt.AlignmentFlag.AlignCenter)
            name.setWordWrap(True)
            name.setToolTip(card_name)

            if len(card_name) <= 14:
                font_size = 18
            elif len(card_name) <= 20:
                font_size = 15
            elif len(card_name) <= 30:
                font_size = 13
            elif len(card_name) <= 40:
                font_size = 11
            else:
                font_size = 10

            name.setMinimumHeight(name_line_count * (font_size + 5))

            name.setStyleSheet(f"""
                QLabel {{
                    color: {"#FFFFFF" if self.dark_mode else "#171717"};
                    font-size: {font_size}px;
                    font-weight: 900;
                    padding: 8px 2px;
                }}
            """)

            card_number = QLabel(f"CARD  {index + 1:02d}")
            card_number.setAlignment(Qt.AlignmentFlag.AlignCenter)
            card_number.setStyleSheet(
                "font-size: 10px; color: rgba(180,180,180,190);"
                "font-weight: 700; letter-spacing: 2px;"
            )

            card_layout.addWidget(rarity)
            card_layout.addStretch(1)
            card_layout.addWidget(name)
            card_layout.addStretch(1)
            card_layout.addWidget(card_number)

            border_width = {
                "Common": 1, "Rare": 2, "Epic": 2,
                "Legendary": 3, "Opus": 4,
            }.get(rarity_name, 1)

            card_frame.setStyleSheet(f"""
                QFrame#revealedCard {{
                    border: {border_width}px solid {border_color};
                    border-radius: 16px;
                    background-color: {surface_top};
                    background: qlineargradient(
                        x1: 0, y1: 0, x2: 0, y2: 1,
                        stop: 0 {surface_top},
                        stop: 1 {surface_bottom}
                    );
                }}
            """)

            grid.addWidget(card_frame, 0, index)
            opacity_effect = QGraphicsOpacityEffect(card_frame)
            opacity_effect.setOpacity(0.0)
            card_frame.setGraphicsEffect(opacity_effect)
            card_frame.setVisible(False)

            reveal_items.append({
                "frame": card_frame,
                "effect": opacity_effect,
                "rarity": rarity_name,
                "card": card,
                "card_height": card_height,
                "name_label": name,
                "rarity_label": rarity,
                "settings": animation_settings.get(
                    rarity_name, animation_settings["Common"]
                ),
                "opus_revealed": False,
            })

        cards_container = QWidget()
        cards_container.setLayout(grid)
        self.reveal_layout.addWidget(
            cards_container,
            alignment=Qt.AlignmentFlag.AlignHCenter
        )

        if self.auto_open_pack_id:
            auto_status = QLabel("AUTO OPEN ACTIVE · Close Pack to stop")
            auto_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
            auto_status.setStyleSheet(
                "font-size: 13px; font-weight: 800; color: #22c55e;"
            )
            self.reveal_layout.addWidget(auto_status)

        self.reveal_layout.addStretch()

        close_button = QPushButton("CLOSE PACK")
        close_button.setMinimumSize(150, 54)
        close_button.setStyleSheet("""
            QPushButton {
                font-size: 17px;
                font-weight: 900;
                padding: 12px 30px;
                border-radius: 12px;
            }
            QPushButton:hover {
                border: 2px solid #ffffff;
            }
        """)
        close_button.clicked.connect(self.close_reveal)
        self.reveal_layout.addWidget(
            close_button,
            alignment=Qt.AlignmentFlag.AlignHCenter
        )

        self.pages.setCurrentWidget(self.reveal_page)
        self._fast_open_active = fast_open
        self._reveal_queue = reveal_items
        self._reveal_index = 0
        self._active_reveal_generation = generation
        self._active_animation_done = True
        self._active_sound_done = True
        self._active_sound_started = False
        self._sound_waiting_for_load = False

        if fast_open:
            self.card_sound.stop()
            for item in self._reveal_queue:
                item["frame"].setVisible(True)
                item["frame"].setMaximumHeight(item["card_height"])
                item["effect"].setOpacity(1.0)
            self._reveal_index = len(self._reveal_queue)
            self._finish_reveal(generation)
        else:
            QTimer.singleShot(
                250, lambda: self._reveal_next_card(generation)
            )


    def _reveal_next_card(self, generation):

        if generation != self._reveal_generation:
            return

        if self._reveal_index >= len(self._reveal_queue):
            self._finish_reveal(generation)
            return

        item = self._reveal_queue[self._reveal_index]

        self._active_reveal_generation = generation
        self._active_animation_done = False
        self._active_sound_started = False
        self._active_sound_done = True
        self._sound_waiting_for_load = False

        self.card_sound.stop()

        # AUTO OPEN uses the player's saved per-rarity skip settings.
        if (
                self.auto_open_pack_id
                and item["rarity"] in self.auto_skip_rarities
        ):
            frame = item["frame"]
            effect = item["effect"]

            frame.setVisible(True)
            frame.setMaximumHeight(item["card_height"])
            effect.setOpacity(1.0)

            self._active_animation_done = True
            self._active_sound_done = True

            self._reveal_index += 1

            QTimer.singleShot(
                40,
                lambda: self._reveal_next_card(generation)
            )
            return

        # An Opus first appears as an unidentified blank card for two seconds.
        if item["rarity"] == "Opus" and not item.get("opus_revealed", False):
            self._start_opus_blank_card(item, generation)
            return

        # Normal reveal for manual opening and non-skipped rarities.
        sound_path = item["card"].get("sound")

        if sound_path:

            full_sound_path = resource_path(sound_path)

            if os.path.exists(full_sound_path):

                self._active_sound_done = False
                self._sound_waiting_for_load = True

                self.card_sound.setSource(
                    QUrl.fromLocalFile(full_sound_path)
                )

                if self.card_sound.status() == QSoundEffect.Status.Ready:
                    self._start_active_card_sound(generation)

                elif self.card_sound.status() == QSoundEffect.Status.Error:

                    print(f"Could not load sound: {full_sound_path}")

                    self._sound_waiting_for_load = False
                    self._active_sound_done = True

            else:
                print(f"Sound file not found: {full_sound_path}")

        self._start_card_reveal(item, generation)
        self._try_advance_reveal()

    def _start_opus_blank_card(self, item, generation):
        """Show a blank Opus card for two seconds before revealing its identity."""
        frame = item["frame"]
        frame.setVisible(True)
        frame.setMaximumHeight(item["card_height"])
        item["effect"].setOpacity(1.0)

        item["name_label"].setText("")
        item["rarity_label"].setText("")
        item["name_label"].setVisible(False)
        item["rarity_label"].setVisible(False)

        self.reveal_hint.setText("✦  THE OPUS IS WAITING  ✦")
        self.reveal_hint.setStyleSheet(
            "color: #FF8BD1; font-size: 20px; font-weight: 1000;"
            "letter-spacing: 2px;"
        )
        self._active_animation_done = True
        self._active_sound_done = True

        # Change OPUS_SUSPENSE_SOUND near the top of this file when ready.
        suspense_sound = OPUS_SUSPENSE_SOUND
        if suspense_sound:
            suspense_path = resource_path(suspense_sound)
            if os.path.exists(suspense_path):
                self.card_sound.stop()
                self.card_sound.setSource(QUrl.fromLocalFile(suspense_path))
                self.card_sound.play()
            else:
                print(f"Opus suspense sound not found: {suspense_path}")

        QTimer.singleShot(
            2000,
            lambda current_item=item, current_generation=generation:
            self._reveal_opus_identity(current_item, current_generation)
        )

    def _reveal_opus_identity(self, item, generation):
        if generation != self._reveal_generation:
            return
        if self._reveal_index >= len(self._reveal_queue):
            return
        if self._reveal_queue[self._reveal_index] is not item:
            return

        item["name_label"].setText(item["card"]["name"])
        item["rarity_label"].setText("✦  OPUS  ✦")
        item["name_label"].setVisible(True)
        item["rarity_label"].setVisible(True)
        item["opus_revealed"] = True

        self.reveal_hint.setText("✦✦✦  AN OPUS HAS APPEARED  ✦✦✦")
        self.reveal_hint.setStyleSheet(
            "color: #FF8BD1; font-size: 21px; font-weight: 1000;"
        )

        # This starts the real card's sound and its full Opus reveal effect.
        self._reveal_next_card(generation)

    def _start_active_card_sound(self, generation):

        if generation != self._reveal_generation:
            return

        if not self._sound_waiting_for_load:
            return

        if self.card_sound.status() != QSoundEffect.Status.Ready:
            return

        self._sound_waiting_for_load = False
        self._active_sound_started = True
        self._active_sound_done = False

        item = self._reveal_queue[self._reveal_index]
        rarity = item["card"].get("rarity")

        duration_limit = RARITY_SOUND_LIMITS.get(rarity)

        self.card_sound.play()

        if duration_limit is not None:

            current_index = self._reveal_index

            QTimer.singleShot(
                int(duration_limit * 1000),
                lambda: self._stop_card_sound_if_current(
                    generation,
                    current_index
                )
            )

    def _stop_card_sound_if_current(self, generation, card_index):

        if generation != self._reveal_generation:
            return

        if card_index != self._reveal_index:
            return

        self.card_sound.stop()

    def _on_card_sound_status_changed(self):

        if self._active_reveal_generation != self._reveal_generation:
            return

        if not self._sound_waiting_for_load:
            return

        if self.card_sound.status() == QSoundEffect.Status.Ready:

            self._start_active_card_sound(
                self._active_reveal_generation
            )

        elif self.card_sound.status() == QSoundEffect.Status.Error:

            print("The card sound could not be loaded.")

            self._sound_waiting_for_load = False
            self._active_sound_done = True

            self._try_advance_reveal()

    def _on_card_sound_playing_changed(self):

        if self._active_reveal_generation != self._reveal_generation:
            return

        if self.card_sound.isPlaying():

            self._active_sound_started = True

        elif self._active_sound_started:

            self._active_sound_started = False
            self._active_sound_done = True

            self._try_advance_reveal()

    def _on_reveal_animation_finished(self, generation):

        if generation != self._reveal_generation:
            return

        self._active_animation_done = True
        self._try_advance_reveal()

    def _try_advance_reveal(self):

        if self._active_reveal_generation != self._reveal_generation:
            return

        if not self._active_animation_done:
            return

        if not self._active_sound_done:
            return

        self._reveal_index += 1

        generation = self._reveal_generation

        QTimer.singleShot(
            250,
            lambda: self._reveal_next_card(generation)
        )

    def _start_card_reveal(self, item, generation):

        if generation != self._reveal_generation:
            return

        frame = item["frame"]
        opacity_effect = item["effect"]
        rarity = item["rarity"]
        settings = item["settings"]

        duration = settings["duration"]
        effect_type = settings["effect"]

        # Announce the bigger pulls in the reveal header.
        if rarity == "Epic":
            self.reveal_hint.setText("✦ EPIC PULL! ✦")
            self.reveal_hint.setStyleSheet(
                "color: #B783FF; font-size: 16px; font-weight: 900;"
            )
        elif rarity == "Legendary":
            self.reveal_hint.setText("✦✦ LEGENDARY PULL! ✦✦")
            self.reveal_hint.setStyleSheet(
                "color: #FFD166; font-size: 19px; font-weight: 900;"
            )
        elif rarity == "Opus":
            self.reveal_hint.setText("✦✦✦  AN OPUS HAS APPEARED  ✦✦✦")
            self.reveal_hint.setStyleSheet(
                "color: #FF8BD1; font-size: 21px; font-weight: 1000;"
            )
            self._shake_for_opus()

        frame.setMaximumHeight(0)
        frame.setVisible(True)

        height_animation = QPropertyAnimation(
            frame,
            b"maximumHeight",
            self
        )
        height_animation.setDuration(duration)
        height_animation.setStartValue(0)
        height_animation.setEndValue(item["card_height"])
        height_animation.setEasingCurve(
            QEasingCurve.Type.OutBack
            if rarity in ["Epic", "Legendary", "Opus"]
            else QEasingCurve.Type.OutCubic
        )

        opacity_animation = QPropertyAnimation(
            opacity_effect,
            b"opacity",
            self
        )
        opacity_animation.setDuration(duration)
        opacity_animation.setStartValue(0.0)
        opacity_animation.setEndValue(1.0)
        opacity_animation.setEasingCurve(QEasingCurve.Type.OutCubic)

        if effect_type == "pulse":
            # Small, quick purple pulse.
            opacity_animation.setKeyValueAt(0.55, 0.72)
            opacity_animation.setKeyValueAt(0.78, 1.0)

        elif effect_type == "flash":
            # Stronger gold flashes, without hiding the card for too long.
            opacity_animation.setKeyValueAt(0.22, 1.0)
            opacity_animation.setKeyValueAt(0.34, 0.35)
            opacity_animation.setKeyValueAt(0.48, 1.0)
            opacity_animation.setKeyValueAt(0.62, 0.55)
            opacity_animation.setKeyValueAt(0.78, 1.0)

        elif effect_type == "burst":
            # Dramatic Opus reveal with several bright flashes.
            opacity_animation.setKeyValueAt(0.12, 1.0)
            opacity_animation.setKeyValueAt(0.24, 0.18)
            opacity_animation.setKeyValueAt(0.38, 1.0)
            opacity_animation.setKeyValueAt(0.52, 0.22)
            opacity_animation.setKeyValueAt(0.68, 1.0)
            opacity_animation.setKeyValueAt(0.84, 0.55)
            opacity_animation.setKeyValueAt(1.0, 1.0)

        animation_group = QParallelAnimationGroup(self)
        animation_group.addAnimation(height_animation)
        animation_group.addAnimation(opacity_animation)
        self._reveal_animations.append(animation_group)

        animation_group.finished.connect(
            lambda current_generation=generation:
            self._on_reveal_animation_finished(current_generation)
        )

        animation_group.start()

    def _shake_for_opus(self):
        """Briefly shake the game window when an Opus is revealed."""
        original_position = self.pos()

        if getattr(self, "_opus_shake_animation", None) is not None:
            self._opus_shake_animation.stop()

        shake = QPropertyAnimation(self, b"pos", self)
        shake.setDuration(620)
        shake.setStartValue(original_position)
        shake.setKeyValueAt(0.10, original_position + QPoint(-9, 2))
        shake.setKeyValueAt(0.20, original_position + QPoint(9, -2))
        shake.setKeyValueAt(0.32, original_position + QPoint(-12, 1))
        shake.setKeyValueAt(0.44, original_position + QPoint(12, -1))
        shake.setKeyValueAt(0.56, original_position + QPoint(-7, 2))
        shake.setKeyValueAt(0.68, original_position + QPoint(7, -2))
        shake.setKeyValueAt(0.82, original_position + QPoint(-3, 1))
        shake.setEndValue(original_position)
        shake.setEasingCurve(QEasingCurve.Type.OutCubic)

        self._opus_shake_animation = shake
        shake.start()

    def _finish_reveal(self, generation):

        if generation != self._reveal_generation:
            return

        self.reveal_hint.setText("Shipped it.")

        if self.auto_open_pack_id:
            if self.game_mode == "Journey":
                if (
                    self.journey_manager.is_ready_for_advance()
                    or self.journey_manager.is_ready_for_rebirth()
                    or self.journey_manager.is_awaiting_pack_selection()
                ):
                    self.auto_open_pack_id = None
                    return

            next_pack_id = self.auto_open_pack_id
            QTimer.singleShot(
                250,
                lambda pid=next_pack_id: self._continue_auto_open(pid, generation)
            )

    def _continue_auto_open(self, pack_id, previous_generation):
        if previous_generation != self._reveal_generation:
            return
        if self.auto_open_pack_id != pack_id:
            return
        self.open_pack(pack_id)

    def close_reveal(self):

        # Closing the reveal screen always stops Auto Open.
        self.auto_open_pack_id = None
        self._fast_open_active = False
        self._reveal_generation += 1
        self.card_sound.stop()

        for animation in self._reveal_animations:
            animation.stop()

        self._reveal_animations.clear()

        self.clear_layout(self.reveal_layout)

        # Free Play returns to the Pack Shop.
        # Journey always returns to the Journey screen.
        if self.game_mode == "Free":
            self.change_page(1)
        else:
            self.change_page(0)

        if self.game_mode == "Journey":
            self.rebuild_journey_page()
            self.change_page(0)

    # --------------------------------------------------
    # LAYOUT CLEANUP
    # --------------------------------------------------

    def clear_layout(self, layout):

        while layout.count():

            item = layout.takeAt(0)

            child_layout = item.layout()

            if child_layout is not None:
                self.clear_layout(child_layout)
                child_layout.deleteLater()

            widget = item.widget()

            if widget is not None:
                widget.setParent(None)
                widget.deleteLater()

    # --------------------------------------------------
    # COLLECTION
    # --------------------------------------------------

    def refresh_collection(self):

        if not hasattr(self, "collection_layout"):
            return

        self.clear_layout(self.collection_layout)

        title = QLabel("My Collection")
        title.setStyleSheet(
            "font-size: 30px; font-weight: 900; letter-spacing: 1px;"
        )
        self.collection_layout.addWidget(title)

        total_unique = len(self.collection)
        total_obtained = sum(self.collection.values())

        stats = QLabel(
            f"{total_unique} Unique Cards  ·  "
            f"{total_obtained} Total Cards Obtained"
        )
        stats.setStyleSheet(
            "color: #999999; font-size: 13px; font-weight: 600;"
        )
        self.collection_layout.addWidget(stats)

        collection_surfaces = {
            "Common": ("#303030", "#222222"),
            "Rare": ("#1D3855", "#172638"),
            "Epic": ("#43265D", "#281A38"),
            "Legendary": ("#5A451D", "#302310"),
            "Opus": ("#612747", "#32172F"),
        }

        for pack_id, pack in PACKS.items():

            pack_unlocked = self.is_pack_unlocked(pack_id)

            pack_section = QFrame()
            pack_section.setObjectName("collectionPackSection")

            section_layout = QVBoxLayout(pack_section)
            section_layout.setContentsMargins(14, 14, 14, 14)
            section_layout.setSpacing(12)

            header = QHBoxLayout()

            pack_name = QLabel(pack["name"] if pack_unlocked else "???")
            pack_name.setStyleSheet(
                "font-size: 19px; font-weight: 900;"
            )
            header.addWidget(pack_name)
            header.addStretch()

            discovered_count = sum(
                1
                for card_id in pack["cards"]
                if self.collection.get(card_id, 0) > 0
            )
            total_cards = len(pack["cards"])

            pack_stats = QLabel(
                f"{discovered_count}/{total_cards} Discovered"
            )
            pack_stats.setStyleSheet(
                "color: #999999; font-size: 12px; font-weight: 700;"
            )
            header.addWidget(pack_stats)
            section_layout.addLayout(header)

            card_scroll = QScrollArea()
            card_scroll.setWidgetResizable(True)
            card_scroll.setFrameShape(QFrame.Shape.NoFrame)
            card_scroll.setHorizontalScrollBarPolicy(
                Qt.ScrollBarPolicy.ScrollBarAsNeeded
            )
            card_scroll.setVerticalScrollBarPolicy(
                Qt.ScrollBarPolicy.ScrollBarAlwaysOff
            )
            # Give this pack's card row enough vertical room for its longest name.
            longest_name = max(
                (
                    len(CARDS[card_id]["name"])
                    if self.collection.get(card_id, 0) > 0 else 3
                )
                for card_id in pack["cards"]
            )
            estimated_lines = max(1, (longest_name + 15) // 16)
            pack_card_height = max(170, 150 + (estimated_lines - 1) * 22)

            card_scroll.setFixedHeight(pack_card_height + 26)

            card_content = QWidget()
            card_row = QHBoxLayout(card_content)
            card_row.setContentsMargins(3, 5, 3, 7)
            card_row.setSpacing(13)

            for card_id in pack["cards"]:

                card = CARDS[card_id]
                obtained_count = self.collection.get(card_id, 0)
                discovered = obtained_count > 0
                rarity_name = card["rarity"]

                border_color = RARITY_COLORS.get(
                    rarity_name, "#777777"
                )
                surface_top, surface_bottom = collection_surfaces.get(
                    rarity_name, collection_surfaces["Common"]
                )

                card_frame = QFrame()
                card_frame.setObjectName("collectionCard")
                card_frame.setFixedSize(180, pack_card_height)

                card_layout = QVBoxLayout(card_frame)
                card_layout.setContentsMargins(9, 11, 9, 11)
                card_layout.setSpacing(7)

                rarity = QLabel(rarity_name.upper())
                rarity.setAlignment(Qt.AlignmentFlag.AlignCenter)
                rarity.setStyleSheet(f"""
                    color: {border_color};
                    font-size: 10px;
                    font-weight: 900;
                    letter-spacing: 1px;
                """)
                card_layout.addWidget(rarity)

                card_name = card["name"] if discovered else "???"

                # Break very long unspaced names into readable lines.
                display_name = card_name
                if " " not in display_name and len(display_name) > 16:
                    display_name = "\n".join(
                        display_name[i:i + 16]
                        for i in range(0, len(display_name), 16)
                    )

                name = QLabel(display_name)
                name.setAlignment(Qt.AlignmentFlag.AlignCenter)
                name.setWordWrap(True)
                name.setToolTip(card_name)

                if len(card_name) <= 18:
                    font_size = 14
                elif len(card_name) <= 28:
                    font_size = 12
                elif len(card_name) <= 40:
                    font_size = 10
                else:
                    font_size = 9

                name.setStyleSheet(f"""
                    color: #FFFFFF;
                    font-size: {font_size}px;
                    font-weight: 900;
                    padding: 4px 2px;
                """)
                card_layout.addStretch(1)
                card_layout.addWidget(name)
                card_layout.addStretch(1)

                obtained = QLabel(
                    f"OBTAINED  ×{obtained_count}"
                    if discovered else "NOT DISCOVERED"
                )
                obtained.setAlignment(Qt.AlignmentFlag.AlignCenter)
                obtained.setStyleSheet(
                    "color: #D0D0D0; font-size: 9px; font-weight: 800;"
                    "letter-spacing: 1px;"
                )
                card_layout.addWidget(obtained)

                card_frame.setStyleSheet(f"""
                    QFrame#collectionCard {{
                        border: 2px solid {border_color};
                        border-radius: 13px;
                        background-color: {surface_top};
                        background: qlineargradient(
                            x1: 0, y1: 0, x2: 0, y2: 1,
                            stop: 0 {surface_top},
                            stop: 1 {surface_bottom}
                        );
                    }}
                    QFrame#collectionCard:hover {{
                        border: 3px solid {border_color};
                    }}
                """)

                card_row.addWidget(card_frame)

            card_row.addStretch()
            card_scroll.setWidget(card_content)
            section_layout.addWidget(card_scroll)

            pack_section.setStyleSheet("""
                QFrame#collectionPackSection {
                    border: 1px solid #555555;
                    border-radius: 12px;
                    background-color: palette(alternate-base);
                }
            """)
            self.collection_layout.addWidget(pack_section)

        self.collection_layout.addStretch()

    # --------------------------------------------------
    # WINDOW RESIZING
    # --------------------------------------------------

    def resizeEvent(self, event):

        super().resizeEvent(event)

        if (
            hasattr(self, "collection_layout")
            and self.pages.currentIndex() == 3
        ):

            current_width = (
                self.collection_scroll.viewport().width()
            )

            if (
                not hasattr(self, "_last_collection_width")
                or abs(
                    current_width - self._last_collection_width
                ) >= 40
            ):

                self._last_collection_width = current_width
                self.refresh_collection()

    # --------------------------------------------------
    # THEMES
    # --------------------------------------------------

    def apply_theme(self):

        if self.dark_mode:

            background = "#151515"
            surface = "#202020"
            text = "#F5F5F5"
            secondary = "#A0A0A0"
            border = "#343434"
            accent = "#FFFFFF"
            accent_text = "#151515"

        else:

            background = "#F7F7F7"
            surface = "#FFFFFF"
            text = "#171717"
            secondary = "#777777"
            border = "#E5E5E5"
            accent = "#171717"
            accent_text = "#FFFFFF"

        self.setStyleSheet(f"""
            QMainWindow, QWidget {{
                background-color: {background};
                color: {text};
                font-family: "Segoe UI";
                font-size: 14px;
            }}

            QPushButton {{
                background-color: {surface};
                color: {text};
                border: 1px solid {border};
                border-radius: 7px;
                padding: 10px 16px;
            }}

            QPushButton:hover {{
                border: 1px solid {secondary};
            }}

            QPushButton:disabled {{
                color: {secondary};
                background-color: {background};
                border: 1px solid {border};
            }}

            QPushButton[active="true"] {{
                background-color: {accent};
                color: {accent_text};
                border: 1px solid {accent};
            }}

            QFrame#journeyPanel {{
                border: 1px solid {border};
                border-radius: 12px;
                background-color: {surface};
            }}

            QFrame#journeyQuest {{
                border: 1px solid {border};
                border-radius: 8px;
                background-color: {background};
            }}

            QProgressBar {{
                border: 1px solid {border};
                border-radius: 5px;
                text-align: center;
                background-color: #333333;
                min-height: 16px;
            }}

            QProgressBar::chunk {{
                background-color: {accent};
                border-radius: 4px;
            }}

            QLabel#balance {{
                background-color: {surface};
                border: 1px solid {border};
                border-radius: 8px;
                padding: 20px;
                font-size: 17px;
                font-weight: 600;
            }}

            QFrame#separator {{
                color: {border};
                background-color: {border};
                max-height: 1px;
                border: none;
            }}
        """)

    # --------------------------------------------------
    # PACK ARTWORK PLACEHOLDERS
    # --------------------------------------------------

    def create_pack_artwork(self, pack, width=220, height=280):

        artwork = QLabel()
        artwork.setObjectName("packArtwork")

        artwork.setAlignment(Qt.AlignmentFlag.AlignCenter)
        artwork.setFixedSize(width, height)

        artwork_path = pack.get("artwork")

        if artwork_path:
            artwork_path = resource_path(artwork_path)

        if artwork_path and os.path.exists(artwork_path):

            pixmap = QPixmap(artwork_path)

            artwork.setPixmap(
                pixmap.scaled(
                    width,
                    height,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
            )

            artwork.setStyleSheet("""
                QLabel#packArtwork {
                    border: 1px solid #777777;
                    border-radius: 9px;
                    background-color: transparent;
                }
            """)

        else:

            artwork.setText("PACK ARTWORK")

            artwork.setStyleSheet("""
                QLabel#packArtwork {
                    border: 1px dashed #888888;
                    border-radius: 9px;
                    background-color: palette(alternate-base);
                    color: #888888;
                    font-size: 11px;
                    font-weight: 600;
                    letter-spacing: 2px;
                }
            """)

        return artwork

    # --------------------------------------------------
    # BALANCE AND SAVING
    # --------------------------------------------------

    def update_balance(self):
        balance_text = f"YOUR NEKUDOT: {self.coins}"

        # Keep every visible balance display in sync, regardless of
        # which page is currently open.
        for attribute_name in (
            "balance_label",
            "journey_balance_label",
            "shop_balance",
            "nekudot_balance",
        ):
            label = getattr(self, attribute_name, None)

            if label is None:
                continue

            if isValid(label):
                label.setText(balance_text)
            else:
                setattr(self, attribute_name, None)

    # --------------------------------------------------
    # SAVE WHEN THE WINDOW CLOSES
    # --------------------------------------------------

    def closeEvent(self, event):

        save_coins(self.coins)
        save_collection(self.collection)

        if (
            self.game_mode == "Journey"
            and self.journey_manager.state.get("started", False)
        ):
            self.journey_manager._save_state()

        self.card_sound.stop()

        event.accept()


# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------

if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = GachaApp()
    window.show()

    sys.exit(app.exec())
