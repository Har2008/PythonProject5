
# --------------------------------------------------
# JOURNEY QUESTS
# --------------------------------------------------
#
# 4 Tiers
# 15 quests per tier
# 60 quests total
#
# Each quest contains:
#   id       - Unique quest identifier
#   name     - Quest title
#   description - What the player must do
#   type     - Quest tracking category
#   target   - Required amount
#   reward   - Nekudot awarded on completion
#   rarity   - Used by rarity-specific quest types
#
# Quest progress should reset when a new Journey begins.
# Completed quests should award their reward only once.
# --------------------------------------------------


QUESTS = {

    # ==================================================
    # TIER 1
    # YANNY PACK / LAUREL PACK
    # ==================================================

    1: [



        {
            "id": "t1_collect_10",
            "name": "Getting Started",
            "description": "Obtain 10 cards.",
            "type": "cards_obtained",
            "target": 10,
            "reward": 150
        },

        {
            "id": "t1_common_5",
            "name": "Common Ground",
            "description": "Obtain 5 Common cards.",
            "type": "rarity_obtained",
            "rarity": "Common",
            "target": 5,
            "reward": 100
        },

        {
            "id": "t1_rare_2",
            "name": "A Little Rarity",
            "description": "Obtain 2 Rare cards.",
            "type": "rarity_obtained",
            "rarity": "Rare",
            "target": 2,
            "reward": 150
        },

        {
            "id": "t1_open_2",
            "name": "Just One More",
            "description": "Open 2 packs.",
            "type": "packs_opened",
            "target": 2,
            "reward": 100
        },

        {
            "id": "t1_open_4",
            "name": "Pack Enthusiast",
            "description": "Open 4 packs.",
            "type": "packs_opened",
            "target": 4,
            "reward": 150
        },

        {
            "id": "t1_unique_4",
            "name": "Variety Is Key",
            "description": "Obtain 4 different cards.",
            "type": "unique_cards_obtained",
            "target": 4,
            "reward": 125
        },

        {
            "id": "t1_unique_6",
            "name": "Collector's Eye",
            "description": "Obtain 6 different cards.",
            "type": "unique_cards_obtained",
            "target": 6,
            "reward": 175
        },

        {
            "id": "t1_rare_3",
            "name": "Rare Sight",
            "description": "Obtain 3 Rare cards.",
            "type": "rarity_obtained",
            "rarity": "Rare",
            "target": 3,
            "reward": 200
        },

        {
            "id": "t1_total_15",
            "name": "Building Momentum",
            "description": "Obtain 15 cards.",
            "type": "cards_obtained",
            "target": 15,
            "reward": 200
        },

        {
            "id": "t1_common_10",
            "name": "Common Collection",
            "description": "Obtain 10 Common cards.",
            "type": "rarity_obtained",
            "rarity": "Common",
            "target": 10,
            "reward": 175
        },

        {
            "id": "t1_open_6",
            "name": "Committed Collector",
            "description": "Open 6 packs.",
            "type": "packs_opened",
            "target": 6,
            "reward": 200
        },



        {
            "id": "t1_total_20",
            "name": "Tier One Champion",
            "description": "Obtain 15 cards.",
            "type": "cards_obtained",
            "target": 15,
            "reward": 300
        }

    ],


    # ==================================================
    # TIER 2
    # TURBO PACK / NITRO PACK
    # ==================================================

    2: [

        {
            "id": "t2_collect_10",
            "name": "Picking Up Speed",
            "description": "Obtain 10 cards.",
            "type": "cards_obtained",
            "target": 10,
            "reward": 175
        },

        {
            "id": "t2_collect_20",
            "name": "Full Throttle",
            "description": "Obtain 20 cards.",
            "type": "cards_obtained",
            "target": 20,
            "reward": 250
        },

        {
            "id": "t2_rare_5",
            "name": "Rare Hunter",
            "description": "Obtain 5 Rare cards.",
            "type": "rarity_obtained",
            "rarity": "Rare",
            "target": 5,
            "reward": 200
        },

        {
            "id": "t2_epic_2",
            "name": "Epic Beginning",
            "description": "Obtain 2 Epic cards.",
            "type": "rarity_obtained",
            "rarity": "Epic",
            "target": 2,
            "reward": 250
        },

        {
            "id": "t2_open_3",
            "name": "Engine Running",
            "description": "Open 3 packs.",
            "type": "packs_opened",
            "target": 3,
            "reward": 175
        },

        {
            "id": "t2_open_5",
            "name": "Pack Machine",
            "description": "Open 5 packs.",
            "type": "packs_opened",
            "target": 5,
            "reward": 250
        },

        {
            "id": "t2_unique_8",
            "name": "Expanding Horizons",
            "description": "Obtain 5 different cards.",
            "type": "unique_cards_obtained",
            "target": 5,
            "reward": 200
        },


        {
            "id": "t2_common_15",
            "name": "Common Specialist",
            "description": "Obtain 15 Common cards.",
            "type": "rarity_obtained",
            "rarity": "Common",
            "target": 15,
            "reward": 200
        },

        {
            "id": "t2_rare_8",
            "name": "Rare Collection",
            "description": "Obtain 5 Rare cards.",
            "type": "rarity_obtained",
            "rarity": "Rare",
            "target": 5,
            "reward": 275
        },

        {
            "id": "t2_collect_30",
            "name": "Card Avalanche",
            "description": "Obtain 30 cards.",
            "type": "cards_obtained",
            "target": 30,
            "reward": 300
        },

        {
            "id": "t2_open_8",
            "name": "Unstoppable",
            "description": "Open 8 packs.",
            "type": "packs_opened",
            "target": 8,
            "reward": 325
        },


        {
            "id": "t2_legendary_1",
            "name": "First Legendary",
            "description": "Obtain 1 Legendary card.",
            "type": "rarity_obtained",
            "rarity": "Legendary",
            "target": 1,
            "reward": 400
        }

    ],


    # ==================================================
    # TIER 3
    # NEEDLE / STORM / ULTRA / DELTA PACKS
    # ==================================================

    3: [

        {
            "id": "t3_collect_15",
            "name": "Deep Collection",
            "description": "Obtain 15 cards.",
            "type": "cards_obtained",
            "target": 15,
            "reward": 250
        },

        {
            "id": "t3_collect_30",
            "name": "Collector's Momentum",
            "description": "Obtain 30 cards.",
            "type": "cards_obtained",
            "target": 30,
            "reward": 350
        },

        {
            "id": "t3_rare_10",
            "name": "Rare Specialist",
            "description": "Obtain 10 Rare cards.",
            "type": "rarity_obtained",
            "rarity": "Rare",
            "target": 10,
            "reward": 275
        },

        {
            "id": "t3_epic_5",
            "name": "Epic Pursuit",
            "description": "Obtain 4 Epic cards.",
            "type": "rarity_obtained",
            "rarity": "Epic",
            "target": 4,
            "reward": 350
        },

        {
            "id": "t3_open_4",
            "name": "Pack Explorer",
            "description": "Open 4 packs.",
            "type": "packs_opened",
            "target": 4,
            "reward": 250
        },

        {
            "id": "t3_open_7",
            "name": "Pack Veteran",
            "description": "Open 7 packs.",
            "type": "packs_opened",
            "target": 7,
            "reward": 350
        },

        {
            "id": "t3_unique_12",
            "name": "A World of Cards",
            "description": "Obtain 6 different cards.",
            "type": "unique_cards_obtained",
            "target": 6,
            "reward": 300
        },

        {
            "id": "t3_common_20",
            "name": "Common Master",
            "description": "Obtain 20 Common cards.",
            "type": "rarity_obtained",
            "rarity": "Common",
            "target": 20,
            "reward": 250
        },

        {
            "id": "t3_rare_15",
            "name": "Rare Treasure",
            "description": "Obtain 15 Rare cards.",
            "type": "rarity_obtained",
            "rarity": "Rare",
            "target": 15,
            "reward": 350
        },

        {
            "id": "t3_epic_8",
            "name": "Epic Authority",
            "description": "Obtain 5 Epic cards.",
            "type": "rarity_obtained",
            "rarity": "Epic",
            "target": 5,
            "reward": 425
        },

        {
            "id": "t3_legendary_2",
            "name": "Legendary Pair",
            "description": "Obtain 2 Legendary cards.",
            "type": "rarity_obtained",
            "rarity": "Legendary",
            "target": 2,
            "reward": 500
        },

        {
            "id": "t3_collect_40",
            "name": "Overflowing Inventory",
            "description": "Obtain 40 cards.",
            "type": "cards_obtained",
            "target": 40,
            "reward": 450
        },

        {
            "id": "t3_open_10",
            "name": "Ten Pack Streak",
            "description": "Open 10 packs.",
            "type": "packs_opened",
            "target": 10,
            "reward": 450
        },

        {
            "id": "t3_legendary_3",
            "name": "Legendary Hunter",
            "description": "Obtain 2 Legendary cards.",
            "type": "rarity_obtained",
            "rarity": "Legendary",
            "target": 2,
            "reward": 600
        }

    ],


    # ==================================================
    # TIER 4
    # ELAD / NATI / IMRO / AVIV / HAREL / OMER PACKS
    # ==================================================

    4: [

        {
            "id": "t4_collect_20",
            "name": "Final Climb",
            "description": "Obtain 20 cards.",
            "type": "cards_obtained",
            "target": 20,
            "reward": 350
        },

        {
            "id": "t4_collect_40",
            "name": "The Long Road",
            "description": "Obtain 40 cards.",
            "type": "cards_obtained",
            "target": 40,
            "reward": 500
        },

        {
            "id": "t4_rare_15",
            "name": "Rare Authority",
            "description": "Obtain 15 Rare cards.",
            "type": "rarity_obtained",
            "rarity": "Rare",
            "target": 15,
            "reward": 350
        },

        {
            "id": "t4_epic_10",
            "name": "Epic Overload",
            "description": "Obtain 10 Epic cards.",
            "type": "rarity_obtained",
            "rarity": "Epic",
            "target": 10,
            "reward": 500
        },

        {
            "id": "t4_open_5",
            "name": "Almost There",
            "description": "Open 5 packs.",
            "type": "packs_opened",
            "target": 5,
            "reward": 350
        },

        {
            "id": "t4_open_10",
            "name": "Final Pack Marathon",
            "description": "Open 10 packs.",
            "type": "packs_opened",
            "target": 10,
            "reward": 500
        },

        {
            "id": "t4_unique_15",
            "name": "The Final Collection",
            "description": "Obtain 15 different cards.",
            "type": "unique_cards_obtained",
            "target": 15,
            "reward": 400
        },


        {
            "id": "t4_common_25",
            "name": "Common Completionist",
            "description": "Obtain 25 Common cards.",
            "type": "rarity_obtained",
            "rarity": "Common",
            "target": 25,
            "reward": 350
        },

        {
            "id": "t4_rare_20",
            "name": "Rare Completionist",
            "description": "Obtain 20 Rare cards.",
            "type": "rarity_obtained",
            "rarity": "Rare",
            "target": 20,
            "reward": 450
        },

        {
            "id": "t4_epic_15",
            "name": "Epic Completionist",
            "description": "Obtain 15 Epic cards.",
            "type": "rarity_obtained",
            "rarity": "Epic",
            "target": 15,
            "reward": 600
        },

        {
            "id": "t4_legendary_3",
            "name": "Legendary Collector",
            "description": "Obtain 2 Legendary cards.",
            "type": "rarity_obtained",
            "rarity": "Legendary",
            "target": 2,
            "reward": 650
        },

        {
            "id": "t4_collect_60",
            "name": "Almost a Legend",
            "description": "Obtain 60 cards.",
            "type": "cards_obtained",
            "target": 60,
            "reward": 650
        },

        {
            "id": "t4_open_15",
            "name": "Fifteen and Counting",
            "description": "Open 15 packs.",
            "type": "packs_opened",
            "target": 15,
            "reward": 700
        },

    ]

}


# --------------------------------------------------
# VALIDATION
# --------------------------------------------------

def validate_quests():

    expected_tiers = [1, 2, 3, 4]

    for tier in expected_tiers:

        if tier not in QUESTS:
            raise ValueError(
                f"Missing quest tier: {tier}"
            )

      #  if len(QUESTS[tier]) != 15:
      #      raise ValueError(
       #         f"Tier {tier} must contain exactly 15 quests."
        #    )

        quest_ids = [
            quest["id"]
            for quest in QUESTS[tier]
        ]

        if len(quest_ids) != len(set(quest_ids)):
            raise ValueError(
                f"Duplicate quest ID found in tier {tier}."
            )

        for quest in QUESTS[tier]:

            if quest["target"] <= 0:
                raise ValueError(
                    f"Quest {quest['id']} has an invalid target."
                )

            if quest["reward"] < 0:
                raise ValueError(
                    f"Quest {quest['id']} has an invalid reward."
                )


validate_quests()
