
import json
import random
import time

from game.cards import CARDS
from game.packs import PACKS
from game.quests import QUESTS

from save_system import (
    load_progress,
    save_progress,
    save_collection,
)


# --------------------------------------------------
# JOURNEY CONFIGURATION
# --------------------------------------------------

TIER_PACKS = {
    1: ["Yanny Pack", "Laurel Pack"],
    2: ["Turbo Pack", "Nitro Pack"],
    3: [
        "needle_pack",
        "storm_pack",
        "ultra_pack",
        "delta_pack",
    ],
    4: [
        "elad_pack",
        "nati_pack",
        "aviv_pack",
        "imro_pack",
        "harel_pack",
        "omer_pack",
    ],
}

MAJOR_OPUS_IDS = [
    "HarelOpusTry1",
    "OmerOpusTry1",
    "ImroOpusV1",
    "AvivOpusTry1",
    "NatiOpusTry2",
    "EladOpusTry2",
]

QUESTS_PER_TIER = 5
OPUS_PACK_ID = "opus_pack"

GOLDEN_QUESTS = {
    1: {"id": "golden_tier_1", "description": "Yanny or Laurel", "target": 1},
    2: {"id": "golden_tier_2", "description": "Who's Calling", "target": 1},
    3: {"id": "golden_tier_3", "description": "Right or Left", "target": 1},
    4: {"id": "golden_tier_4", "description": "Two Moments", "target": 2},
    5: {"id": "golden_tier_5", "description": "OPEN THE OPUS PACK", "target": 1},
}


# --------------------------------------------------
# JOURNEY MANAGER
# --------------------------------------------------

class JourneyManager:

    def __init__(self):
        self.state = self._load_state()

        self._session_started_at = (
            time.time() if self.state["started"] else None
        )

    # --------------------------------------------------
    # DEFAULT STATE
    # --------------------------------------------------

    def _default_state(self):
        return {
            "started": False,
            "tier": 1,
            "rebirths": 0,
            "selected_quests": [],
            "quest_progress": {},
            "completed_quests": [],
            "unlocked_packs": [],
            "selected_pack": None,
            "awaiting_pack_selection": False,
            "journey_unique_cards": [],
            "total_cards_obtained": 0,
            "total_packs_opened": 0,
            "ready_for_advance": False,
            "ready_for_rebirth": False,
            "agenda_unlocked": False,
            "opus_pack_opened": False,
            "elapsed_seconds": 0,
        }

    # --------------------------------------------------
    # LOADING AND SAVING
    # --------------------------------------------------

    def _load_state(self):
        saved_data = load_progress("journey_state", "")

        if not saved_data:
            return self._default_state()

        try:
            state = json.loads(saved_data)
            if not isinstance(state, dict):
                return self._default_state()
        except (json.JSONDecodeError, TypeError):
            return self._default_state()

        defaults = self._default_state()

        # Keep fields introduced by newer versions at their defaults.
        for key, value in defaults.items():
            if key not in state:
                state[key] = value

        # Migrate older saves that did not have an explicit
        # pack-selection state. Their previous automatic selection
        # must not count as the player's deliberate choice.
        try:
            original_state = json.loads(saved_data)
        except (json.JSONDecodeError, TypeError):
            original_state = {}

        if "awaiting_pack_selection" not in original_state:
            if state["started"] and not state["ready_for_advance"]:
                state["selected_pack"] = None
                state["awaiting_pack_selection"] = True
            else:
                state["awaiting_pack_selection"] = False

        # Existing saves may contain the old three-quest setup.
        # Replace that selection so every regular tier now requires
        # five completed quests, and remove the old Tier 4 instant rebirth.
        current_tier = state.get("tier", 1)
        if current_tier in (1, 2, 3, 4):
            state["ready_for_rebirth"] = False
            if len(state.get("selected_quests", [])) != QUESTS_PER_TIER:
                available_quests = QUESTS.get(current_tier, [])
                if len(available_quests) >= QUESTS_PER_TIER:
                    selected = random.sample(
                        available_quests,
                        QUESTS_PER_TIER
                    )
                    state["selected_quests"] = [
                        quest["id"] for quest in selected
                    ]
                    state["quest_progress"] = {
                        str(quest["id"]): 0 for quest in selected
                    }
                    state["completed_quests"] = []
                    state["ready_for_advance"] = False

        # Keep the permanent Golden Quest in every saved Journey stage.
        current_golden = GOLDEN_QUESTS.get(state.get("tier"))
        if current_golden:
            golden_id = current_golden["id"]
            state.setdefault("quest_progress", {})
            state.setdefault("completed_quests", [])
            if state.get("tier") == 5 and state.get("opus_pack_opened"):
                state["quest_progress"][golden_id] = 1
                if golden_id not in state["completed_quests"]:
                    state["completed_quests"].append(golden_id)
            else:
                state["quest_progress"].setdefault(golden_id, 0)

        # Tier 5 is the one-pack Opus stage.
        if state.get("tier") == 5 and OPUS_PACK_ID in PACKS:
            if OPUS_PACK_ID not in state["unlocked_packs"]:
                state["unlocked_packs"].append(OPUS_PACK_ID)

        # A selected pack must belong to the current tier.
        selected_pack = state.get("selected_pack")
        current_tier_packs = (
            [OPUS_PACK_ID] if state["tier"] == 5
            else TIER_PACKS.get(state["tier"], [])
        )

        if selected_pack not in current_tier_packs:
            state["selected_pack"] = None

        # If a save is waiting for a choice, it cannot also have
        # a selected pack.
        if state["awaiting_pack_selection"]:
            state["selected_pack"] = None

        return state

    def _save_state(self):
        self.state["elapsed_seconds"] = self.get_elapsed_seconds()

        save_progress(
            "journey_state",
            json.dumps(self.state)
        )

    # --------------------------------------------------
    # START JOURNEY
    # --------------------------------------------------

    def start_journey(self):
        if self.state["started"]:
            return

        self.state["started"] = True
        self.state["tier"] = 1
        self.state["unlocked_packs"] = []
        self.state["selected_pack"] = None
        self.state["awaiting_pack_selection"] = True
        self.state["ready_for_advance"] = False
        self.state["ready_for_rebirth"] = False

        self._unlock_tier_packs(1)
        self._select_quests_for_tier(1)

        self._session_started_at = time.time()
        self._save_state()

    def is_awaiting_pack_selection(self):
        return (
            self.state["started"]
            and self.state["awaiting_pack_selection"]
        )

    # --------------------------------------------------
    # QUEST SELECTION
    # --------------------------------------------------

    def _select_quests_for_tier(self, tier):
        self.state["selected_quests"] = []
        self.state["quest_progress"] = {}
        self.state["completed_quests"] = []

        golden_quest = GOLDEN_QUESTS.get(tier)
        if golden_quest:
            self.state["quest_progress"][golden_quest["id"]] = 0

        if tier == 5:
            return

        available_quests = QUESTS.get(tier, [])

        if len(available_quests) < QUESTS_PER_TIER:
            raise ValueError(
                f"Tier {tier} needs at least "
                f"{QUESTS_PER_TIER} quests."
            )

        selected = random.sample(
            available_quests,
            QUESTS_PER_TIER
        )

        self.state["selected_quests"] = [
            quest["id"] for quest in selected
        ]

        for quest in selected:
            self.state["quest_progress"][str(quest["id"])] = 0

    def get_current_quests(self):
        tier = self.state["tier"]
        result = []

        if tier in (1, 2, 3, 4):
            available_quests = QUESTS.get(tier, [])
            selected_ids = self.state["selected_quests"]

            for quest in available_quests:
                quest_id = quest["id"]
                if quest_id not in selected_ids:
                    continue

                quest_copy = dict(quest)
                quest_copy["progress"] = self.state["quest_progress"].get(
                    str(quest_id), 0
                )
                quest_copy["completed"] = (
                    quest_id in self.state["completed_quests"]
                )
                quest_copy["target"] = int(quest_copy["target"])
                quest_copy["reward"] = 0
                result.append(quest_copy)

        golden = GOLDEN_QUESTS.get(tier)
        if golden:
            golden_copy = dict(golden)
            golden_id = golden["id"]
            golden_copy.update({
                "type": "golden_objective",
                "golden": True,
                "progress": self.state["quest_progress"].get(golden_id, 0),
                "completed": golden_id in self.state["completed_quests"],
                "reward": 0,
            })
            result.append(golden_copy)

        return result

    def are_current_quests_complete(self):
        selected = list(self.state["selected_quests"])
        golden = GOLDEN_QUESTS.get(self.state["tier"])
        if golden:
            selected.append(golden["id"])
        completed = self.state["completed_quests"]

        return bool(selected) and all(
            quest_id in completed for quest_id in selected
        )

    # --------------------------------------------------
    # PACK UNLOCKING AND SELECTION
    # --------------------------------------------------

    def _unlock_tier_packs(self, tier):
        for pack_id in TIER_PACKS.get(tier, []):
            if (
                pack_id in PACKS
                and pack_id not in self.state["unlocked_packs"]
            ):
                self.state["unlocked_packs"].append(pack_id)

    def get_unlocked_pack_ids(self):
        unlocked = self.state["unlocked_packs"]
        ordered_packs = []

        for tier in range(1, 5):
            for pack_id in TIER_PACKS[tier]:
                if pack_id in unlocked and pack_id in PACKS:
                    ordered_packs.append(pack_id)

        if (
            OPUS_PACK_ID in self.state["unlocked_packs"]
            and OPUS_PACK_ID in PACKS
            and OPUS_PACK_ID not in ordered_packs
        ):
            ordered_packs.append(OPUS_PACK_ID)

        if (
            self.state["agenda_unlocked"]
            and "agenda_pack" in PACKS
            and "agenda_pack" not in ordered_packs
        ):
            ordered_packs.append("agenda_pack")

        return ordered_packs

    def get_current_tier_pack_ids(self):
        current_packs = (
            [OPUS_PACK_ID] if self.state["tier"] == 5
            else TIER_PACKS.get(self.state["tier"], [])
        )
        return [
            pack_id
            for pack_id in current_packs
            if (
                pack_id in self.state["unlocked_packs"]
                and pack_id in PACKS
            )
        ]

    def is_pack_unlocked(self, pack_id):
        return pack_id in self.get_unlocked_pack_ids()

    def select_pack(self, pack_id):
        # A pack can only be selected during the dedicated
        # selection stage for the current tier.
        if not self.state["started"]:
            return False

        if not self.state["awaiting_pack_selection"]:
            return False

        if pack_id not in self.get_current_tier_pack_ids():
            return False

        if self.state["ready_for_advance"]:
            return False

        self.state["selected_pack"] = pack_id
        self.state["awaiting_pack_selection"] = False

        self._save_state()
        return True

    def get_selected_pack(self):
        selected = self.state.get("selected_pack")

        if not selected:
            return None

        if selected not in self.get_current_tier_pack_ids():
            return None

        return selected

    # --------------------------------------------------
    # RECORD PACK OPENING
    # --------------------------------------------------

    def record_pack_opened(self, pack_id, card_ids):
        if not self.state["started"]:
            return {
                "error": "Journey has not started.",
                "reward_earned": 0,
            }

        if self.state["awaiting_pack_selection"]:
            return {
                "error": "Choose your Journey pack first.",
                "reward_earned": 0,
            }

        if not self.is_pack_unlocked(pack_id):
            return {
                "error": "This pack is locked.",
                "reward_earned": 0,
            }

        if self.state["ready_for_advance"]:
            return {
                "error": "Click ADVANCE before opening another pack.",
                "reward_earned": 0,
            }

        if self.state.get("selected_pack") != pack_id:
            return {
                "error": "You must use the pack chosen for this tier.",
                "reward_earned": 0,
            }

        # The Opus stage requires one opening, then rebirth becomes available.
        if self.state["tier"] == 5:
            if pack_id != OPUS_PACK_ID:
                return {
                    "error": "Only the Opus Pack can be opened at this stage.",
                    "reward_earned": 0,
                }
            if self.state.get("opus_pack_opened", False):
                return {
                    "error": "The Opus Pack has already been opened. Rebirth now.",
                    "reward_earned": 0,
                }
            self.state["opus_pack_opened"] = True
            opus_golden_id = GOLDEN_QUESTS[5]["id"]
            self.state["quest_progress"][opus_golden_id] = 1
            if opus_golden_id not in self.state["completed_quests"]:
                self.state["completed_quests"].append(opus_golden_id)
            self.state["total_packs_opened"] += 1
            self.state["total_cards_obtained"] += len(card_ids)
            self.state["ready_for_rebirth"] = True
            self._save_state()
            return {
                "error": None,
                "reward_earned": 0,
                "completed_quests": [],
                "tier_advanced": False,
                "current_tier": 5,
                "ready_for_advance": False,
                "ready_for_rebirth": True,
            }

        card_ids = list(card_ids)

        self.state["total_packs_opened"] += 1
        self.state["total_cards_obtained"] += len(card_ids)

        previous_unique = set(
            self.state["journey_unique_cards"]
        )

        newly_unique = set(card_ids) - previous_unique

        self.state["journey_unique_cards"] = list(
            previous_unique | set(card_ids)
        )

        reward_earned = 0
        completed_now = []

        for quest in self.get_current_quests():
            quest_id = quest["id"]
            quest_key = str(quest_id)

            if quest["completed"]:
                continue

            quest_type = quest["type"]
            progress_increase = 0

            if quest_type == "cards_obtained":
                progress_increase = len(card_ids)

            elif quest_type == "packs_opened":
                progress_increase = 1

            elif quest_type == "unique_cards_obtained":
                progress_increase = len(newly_unique)

            elif quest_type == "rarity_obtained":
                required_rarity = quest.get("rarity")

                progress_increase = sum(
                    1
                    for card_id in card_ids
                    if (
                        card_id in CARDS
                        and CARDS[card_id]["rarity"] == required_rarity
                    )
                )

            current_progress = self.state["quest_progress"].get(
                quest_key, 0
            )

            new_progress = min(
                quest["target"],
                current_progress + progress_increase
            )

            self.state["quest_progress"][quest_key] = new_progress

            if new_progress >= quest["target"]:
                self.state["completed_quests"].append(quest_id)
                completed_now.append(quest_id)

        # Update the permanent Golden Quest independently of the five
        # randomly selected quests.
        golden = GOLDEN_QUESTS.get(self.state["tier"])
        if golden:
            golden_id = golden["id"]
            current_golden_progress = self.state["quest_progress"].get(
                golden_id, 0
            )
            if golden_id not in self.state["completed_quests"]:
                if self.state["tier"] == 1:
                    obtained_yanny_or_laurel = False
                    for card_id in card_ids:
                        card = CARDS.get(card_id, {})
                        identity = f"{card_id} {card}".lower()
                        if "yanny" in identity or "laurel" in identity:
                            obtained_yanny_or_laurel = True
                            break
                    progress_increase = 1 if obtained_yanny_or_laurel else 0
                else:
                    progress_increase = sum(
                        1 for card_id in card_ids
                        if card_id in CARDS
                        and str(CARDS[card_id].get("rarity", "")).lower() == "legendary"
                    )

                new_golden_progress = min(
                    golden["target"],
                    current_golden_progress + progress_increase
                )
                self.state["quest_progress"][golden_id] = new_golden_progress
                if new_golden_progress >= golden["target"]:
                    self.state["completed_quests"].append(golden_id)
                    completed_now.append(golden_id)

        if self.are_current_quests_complete():
            self.state["ready_for_advance"] = True

        self._save_state()

        return {
            "error": None,
            "reward_earned": reward_earned,
            "completed_quests": completed_now,
            "tier_advanced": False,
            "current_tier": self.state["tier"],
            "ready_for_advance": self.state["ready_for_advance"],
            "ready_for_rebirth": self.state["ready_for_rebirth"],
        }

    # --------------------------------------------------
    # MANUAL TIER ADVANCEMENT
    # --------------------------------------------------

    def advance_tier(self):
        if not self.state["ready_for_advance"]:
            return False

        current_tier = self.state["tier"]

        if current_tier >= 5:
            return False

        next_tier = current_tier + 1

        self.state["tier"] = next_tier
        self.state["selected_pack"] = None
        self.state["awaiting_pack_selection"] = True
        self.state["ready_for_advance"] = False
        self.state["ready_for_rebirth"] = False
        self.state["opus_pack_opened"] = False

        if next_tier == 5:
            if OPUS_PACK_ID not in PACKS:
                return False
            if OPUS_PACK_ID not in self.state["unlocked_packs"]:
                self.state["unlocked_packs"].append(OPUS_PACK_ID)
        else:
            self._unlock_tier_packs(next_tier)

        self._select_quests_for_tier(next_tier)

        self._save_state()
        return True

    def get_current_tier(self):
        return self.state["tier"]

    def is_ready_for_advance(self):
        return self.state["ready_for_advance"]

    def is_ready_for_rebirth(self):
        return self.state["ready_for_rebirth"]

    # --------------------------------------------------
    # MAJOR OPUS / REBIRTH
    # --------------------------------------------------

    def perform_rebirth(self, collection):
        """Begin a fresh Journey cycle without granting bonus cards."""
        if not self.state["ready_for_rebirth"]:
            return False

        # Major Opuses must come only from cards actually opened in packs.
        # If all six are already in the collection, unlock the next feature.
        self._check_major_opus_completion(collection)

        self.state["rebirths"] += 1
        self.state["tier"] = 1
        self.state["selected_pack"] = None
        self.state["awaiting_pack_selection"] = True
        self.state["ready_for_advance"] = False
        self.state["ready_for_rebirth"] = False
        self.state["opus_pack_opened"] = False

        self.state["journey_unique_cards"] = []
        self.state["total_cards_obtained"] = 0
        self.state["total_packs_opened"] = 0

        # Keep previously unlocked packs, but require a fresh Tier 1 choice.
        self._unlock_tier_packs(1)
        self._select_quests_for_tier(1)

        self._check_major_opus_completion(collection)
        self._save_state()
        return True

    def get_rebirth_count(self):
        return self.state["rebirths"]

    # --------------------------------------------------
    # MAJOR OPUS COMPLETION
    # --------------------------------------------------

    def _check_major_opus_completion(self, collection):
        all_collected = all(
            collection.get(card_id, 0) > 0
            for card_id in MAJOR_OPUS_IDS
        )

        if all_collected:
            self._unlock_agenda()

        return all_collected

    def _unlock_agenda(self):
        self.state["agenda_unlocked"] = True

        if (
            "agenda_pack" in PACKS
            and "agenda_pack" not in self.state["unlocked_packs"]
        ):
            self.state["unlocked_packs"].append("agenda_pack")

    def all_major_opuses_collected(self, collection):
        return self._check_major_opus_completion(collection)

    def is_pack_shop_unlocked(self, collection):
        return self.all_major_opuses_collected(collection)

    def is_nekudot_unlocked(self, collection):
        return self.all_major_opuses_collected(collection)

    # --------------------------------------------------
    # ELAPSED JOURNEY TIME
    # --------------------------------------------------

    def get_elapsed_seconds(self):
        saved_seconds = self.state["elapsed_seconds"]

        if self._session_started_at is None:
            return int(saved_seconds)

        current_session = time.time() - self._session_started_at

        return int(saved_seconds + current_session)

    def get_formatted_elapsed_time(self):
        total_seconds = self.get_elapsed_seconds()

        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60

        return (
            f"{hours:02d}:"
            f"{minutes:02d}:"
            f"{seconds:02d}"
        )

    # --------------------------------------------------
    # RESET JOURNEY DATA
    # --------------------------------------------------

    def reset_journey(self):
        self.state = self._default_state()
        self._session_started_at = None
        self._save_state()

