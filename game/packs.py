
from game.cards import CARDS

PACKS = {


    "Yanny Pack": {
        "name": "Yanny Pack",
        "price": 100,
        "cards_per_opening": 3,
        "artwork": "assets/artworks/YannyPack1.jpg",
        "cards": [

            "a4",
            "beefstroganoff",
            "BoomSound",
            
            "idk",
            "ContextMissing1",
            
            "Yanny",

            "TamarMitkash"
        ],
        "rarity_probabilities": {
            "Common": 59.8,
            "Rare": 25,
            "Epic": 15,
            "Legendary": 0,
            "Opus": 0.2,
        },
    },




    "Laurel Pack": {
        "name": "Laurel Pack",
        "price": 100,
        "cards_per_opening": 3,
        "artwork": "assets/artworks/LaurelPack1.png",
        "cards": [
            "WAHHH",
            "RightTry1",
            "ShadowMantle",
            
            "WeewoTry2",
            "a5",

            "Laurel",

            "TamarMitkash"

        ],
        "rarity_probabilities": {
            "Common": 59.8,
            "Rare": 25,
            "Epic": 15,
            "Legendary": 0,
            "Opus": 0.2,
        },
    },








    "Turbo Pack": {
        "name": "Turbo Pack",
        "price": 100,
        "cards_per_opening": 3,
        "artwork": "assets/artworks/TurboPack1.png",
        "cards": [

            "DiscordJoin",
            "DiscordLeave",
            "DiscordMute",

            "DiscordPing",

            "PhoneCall",
            
            "PhoneCallTamarMit",

            "TamarMitkashV2"
        ],
        "rarity_probabilities": {
            "Common": 57.8,
            "Rare": 35,
            "Epic": 5,
            "Legendary": 2,
            "Opus": 0.2,
        },
    },

    "Nitro Pack": {
        "name": "Nitro Pack",
        "price": 100,
        "cards_per_opening": 3,
        "artwork": "assets/artworks/NitroPack1.png",
        "cards": [

            "CensorShort",
            "FriendLaugh1",
            "a3",

            "ContextMissing2",

            "PhoneCall",

            "PhoneCallStereoMad",

            "TamarMitkashV2"

        ],
        "rarity_probabilities": {
            "Common": 57.8,
            "Rare": 35,
            "Epic": 5,
            "Legendary": 2,
            "Opus": 0.2,
        },
    },








    "needle_pack": {
        "name": "Needle Pack",
        "price": 150,
        "cards_per_opening": 4,
        "cards": [
            "CorrectTry1",
            "VCruelty",

            "BowNowNowNowNow",
            "Chaos2",
            "InputOutput",

            "GreenNeedle",
            "GreenYanny",
            "ContexMissing5",

            "VerityFull2",
            "RealTekLeft",

            "TamarMitkashREAL",
        ],
        "rarity_probabilities": {
            "Common": 57.8,  # 28.9
            "Rare": 30,      # 10
            "Epic": 10,      # 3.33
            "Legendary": 2,  # 1
            "Opus": 0.2,     # 0.2
        },
        "artwork": "assets/artworks/NeedlePack1.png",
    },

    "storm_pack": {
        "name": "Storm Pack",
        "price": 150,
        "cards_per_opening": 4,
        "cards": [
            "CorrectTry1",
            "VFalsity",

            "a6",
            "Chaos2",
            "NarratorTry1",

            "GreenNeedle",
            "BrainLaurel",
            "AlarmIntroV2",

            "LordVerity1",
            "RealTekLeft",

            "TamarMitkashREAL",
        ],
        "rarity_probabilities": {
            "Common": 57.8,  # 28.9
            "Rare": 30,      # 10
            "Epic": 10,      # 3.33
            "Legendary": 2,  # 1
            "Opus": 0.2,     # 0.2
        },
        "artwork": "assets/artworks/StormPack1.png",
    },

    "ultra_pack": {
        "name": "Ultra Pack",
        "price": 150,
        "cards_per_opening": 4,
        "cards": [
            "BuzzTry1",
            "Vlovity",

            "Balala",
            "AltarsOfAp",
            "ShatteredIllusion",

            "FairydustRemix",
            "GabrielTry2",
            "PanopticonDying",

            "UltrakillYou",
            "RealTekRight",

            "TamarMitkashREAL",
        ],
        "rarity_probabilities": {
            "Common": 57.8,  # 28.9
            "Rare": 30,      # 10
            "Epic": 10,      # 3.33
            "Legendary": 2,  # 1
            "Opus": 0.2,     # 0.2
        },
        "artwork": "assets/artworks/UltraPack1.png",
    },

    "delta_pack": {
        "name": "Delta Pack",
        "price": 150,
        "cards_per_opening": 4,
        "cards": [
            "BuzzTry1",
            "VVerity",

            "EggRoom1",
            "WeirdRouteTry1",
            "GreenRoom1",

            "FloweryTry3",
            "GasterTry1",
            "RoarTry1",

            "CaineThatIs",
            "RealTekRight",

            "TamarMitkashREAL",
        ],
        "rarity_probabilities": {
            "Common": 57.8,  # 28.9
            "Rare": 30,      # 10
            "Epic": 10,      # 3.33
            "Legendary": 2,  # 1
            "Opus": 0.2,     # 0.2
        },
        "artwork": "assets/artworks/DeltaPack1.png",
    },














    "elad_pack": {
        "name": "Elad Pack",
        "price": 200,
        "cards_per_opening": 5,
        "cards": [
            "EladExactly1",
            "EladKen1",
            "EladOkay1",
            "EladTov1",
            "EladTov2",
            "EladUlay1",
            "EladKenOkayBye1",
            "EladMoa1",
            "EladTragic1",
            "EladOnThatNote2",
            "EladAllSay1",
            "EladBrb1",
            "EladBrb2",
            "EladBuyKids1",
            "Chantrish",
            "EladBalala1",
            "EladBalalaSh2",
            "EladDesert1",
            "EladEatKids",
            "EladGoEatKids",
            "EladSaddam1",
            "EladSherutim1",
            "EladHeat1",
            "EladOnThatNote1",
            "EladQ1G5",
            "EladRoffle1",
            "EladYannyLo1",
            "BdikatReiyaHushlema",
            "MyPC",
            "EladEizeMehemAndHaverim1",
            "EladOpusTry2",
        ],
        "rarity_probabilities": {
            "Common": 57.6,
            "Rare": 25,
            "Epic": 15,
            "Legendary": 5,
            "Opus": 0.4,
        },
        "artwork": "assets/artworks/EladPack1.png",
    },

    "nati_pack": {
        "name": "Nati Pack",
        "price": 200,
        "cards_per_opening": 5,
        "cards": [
            "NatiBarur1",
            "NatiDontKnow1",
            "NatiLo1",
            "NatiMa1",
            "NatiShalom1",
            "NatiShipIt1",
            "NatiZaz1",
            "NatiOnThatNote1",
            "NatiZoharOneMoreTime",
            "NatiHeat1",
            "NatiHeatBloop1",
            "NatiOpusTry2",
        ],
        "rarity_probabilities": {
            "Common": 57.6,
            "Rare": 25,
            "Epic": 15,
            "Legendary": 5,
            "Opus": 0.4,
        },
        "artwork": "assets/artworks/NatiPack1.png",
    },

    "aviv_pack": {
        "name": "Aviv Pack",
        "price": 200,
        "cards_per_opening": 5,
        "cards": [
            "AvivLo1",
            "AvivKen1",
            "AvivDon'tKnow1",
            "AvivBalala3",
            "AvivJARONATry1",
            "AvivKnowsWhat",
            "AvivUlay1",
            "AvivUlay2",
            "AvivUlay3",
            "AvivWhatToSay",
            "AvivHaklata1",
            "AvivSectors1",
            "AvivAngryBird",
            "AvivChaintrish1",
            "AvivOpusTry1",
        ],
        "rarity_probabilities": {
            "Common": 57.6,
            "Rare": 25,
            "Epic": 15,
            "Legendary": 5,
            "Opus": 0.4,
        },
        "artwork": "assets/artworks/AvivPack1.png",
    },

    "imro_pack": {
        "name": "Imro Pack",
        "price": 200,
        "cards_per_opening": 5,
        "cards": [
            "ImroLo1",
            "ImroMa1",
            "ImroKenZehu1",
            "ImroLiked1",
            "ImroNotLiked1",
            "ImriTovPeeps",
            "ImroBalala1",
            "ImroHavera1",
            "ImroHayaKef1",
            "ImroMaZeHaya1",
            "ImroNoNoNo1",
            "ImroGayHaver1",
            "ImroBadDog1",
            "ImroEizeMehem2",
            "ImroAllGood1",
            "ImroPeepChipSpedTry1",
            "ImroOpusV1",
        ],
        "rarity_probabilities": {
            "Common": 57.6,
            "Rare": 25,
            "Epic": 15,
            "Legendary": 5,
            "Opus": 0.4,
        },
        "artwork": "assets/artworks/ImroPack1.png",
    },

    "omer_pack": {
        "name": "Omer Pack",
        "price": 200,
        "cards_per_opening": 5,
        "cards": [
            "MaNaase1",
            "OmerYofi1",
            "OmerBatuah1",
            "OmerKen1",
            "OmerLo1",
            "OmerLylaTov",
            "OmerMa1",
            "OmerMhm1",
            "OmerMiAmar1",
            "OmerOMG1",
            "OmerCloset1",
            "GalRotzeVal",
            "GalRotzeValREVE",
            "OmerBalatro1",
            "OmerMaklit1",
            "OmerRecordedEverything",
            "OmerScari1",
            "badDogTry1",
            "OmerOneMoreTime",
            "OmerMiAmar2",
            "OmerOpusTry1",
        ],
        "rarity_probabilities": {
            "Common": 57.6,
            "Rare": 25,
            "Epic": 15,
            "Legendary": 5,
            "Opus": 0.4,
        },
        "artwork": "assets/artworks/OmerPack1.png",
    },

    "harel_pack": {
        "name": "Harel Pack",
        "price": 200,
        "cards_per_opening": 5,
        "cards": [
            "LoTRY1",
            "KenTRY1",
            "WhyWouldIDoThat",
            "YouGetCredit",
            "AnkhTry1",
            "HarelBalala1",
            "SpinLaWheel",
            "TovHaverimHayaCef",
            "KillYouAllTry1",
            "HarelHeat1",
            "SectorsTry2",
            "WrongAndStupid",
            "UsingSoundboardTry1",
            "HarelOpusTry1",
        ],
        "rarity_probabilities": {
            "Common": 57.6,
            "Rare": 25,
            "Epic": 15,
            "Legendary": 5,
            "Opus": 0.4,
        },
        "artwork": "assets/artworks/HarelPack1.png",
    },



    "opus_pack": {
        "name": "Opus Pack",
        "price": 0,
        "cards_per_opening": 1,
        "cards": [
            "HarelOpusTry1",
            "OmerOpusTry1",
            "ImroOpusV1",
            "AvivOpusTry1",
            "NatiOpusTry2",
            "EladOpusTry2",
        ],
        "rarity_probabilities": {
            "Common": 0,
            "Rare": 0,
            "Epic": 0,
            "Legendary": 0,
            "Opus": 100,
        },
        "artwork": "assets/artworks/OpusPack1.png",
    },








    "agenda_pack": {
        "name": "Agenda Pack",
        "price": 250,
        "cards_per_opening": 10,
        # "cards": list(CARDS.keys()),
        "cards": [
            "a3",
            "a4",
            "AvivDon'tKnow1",
            "AvivKen1",
            "AvivLo1",
            "beefstroganoff",
            "BoomSound",
            "BuzzTry1",
            "CensorShort",
            "CorrectTry1",
            "DiscordJoin",
            "DiscordLeave",
            "DiscordMute",
            "EladExactly1",
            "EladKen1",
            "EladOkay1",
            "EladTov1",
            "EladTov2",
            "EladUlay1",
            "FriendLaugh1",
            "ImroKenZehu1",
            "ImroLiked1",
            "ImroLo1",
            "ImroMa1",
            "ImroNotLiked1",
            "KenTRY1",
            "LoTRY1",
            "MaNaase1",
            "NatiBarur1",
            "NatiDontKnow1",
            "NatiLo1",
            "NatiMa1",
            "NatiShalom1",
            "OmerBatuah1",
            "OmerKen1",
            "OmerLo1",
            "OmerLylaTov",
            "OmerMa1",
            "OmerMhm1",
            "OmerYofi1",
            "RightTry1",
            "ShadowMantle",
            "VCruelty",
            "VFalsity",
            "Vlovity",
            "VVerity",
            "WAHHH",
            "WhyWouldIDoThat",
            "YouGetCredit",
            "a5",
            "a6",
            "AltarsOfAp",
            "AnkhTry1",
            "AvivBalala3",
            "AvivJARONATry1",
            "AvivKnowsWhat",
            "AvivUlay1",
            "AvivUlay2",
            "AvivUlay3",
            "AvivWhatToSay",
            "Balala",
            "BowNowNowNowNow",
            "Chaos2",
            "ContextMissing1",
            "ContextMissing2",
            "DiscordPing",
            "EggRoom1",
            "EladAllSay1",
            "EladBrb1",
            "EladBrb2",
            "EladBuyKids1",
            "EladKenOkayBye1",
            "EladMoa1",
            "EladOnThatNote2",
            "EladTragic1",
            "GreenRoom1",
            "HarelBalala1",
            "idk",
            "ImriTovPeeps",
            "ImroBalala1",
            "ImroHavera1",
            "ImroHayaKef1",
            "ImroMaZeHaya1",
            "ImroNoNoNo1",
            "InputOutput",
            "NarratorTry1",
            "NatiShipIt1",
            "NatiZaz1",
            "OmerCloset1",
            "OmerMiAmar1",
            "OmerOMG1",
            "ShatteredIllusion",
            "SpinLaWheel",
            "WeewoTry2",
            "WeirdRouteTry1",
            "AlarmIntroV2",
            "AvivHaklata1",
            "AvivSectors1",
            "BrainLaurel",
            "Chantrish",
            "ContexMissing5",
            "EladBalala1",
            "EladBalalaSh2",
            "EladDesert1",
            "EladEatKids",
            "EladGoEatKids",
            "EladSaddam1",
            "EladSherutim1",
            "FairydustRemix",
            "FloweryTry3",
            "GabrielTry2",
            "GalRotzeVal",
            "GalRotzeValREVE",
            "GasterTry1",
            "GreenNeedle",
            "GreenYanny",
            "ImroBadDog1",
            "ImroGayHaver1",
            "KillYouAllTry1",
            "Laurel",
            "NatiOnThatNote1",
            "NatiZoharOneMoreTime",
            "OmerBalatro1",
            "OmerMaklit1",
            "PanopticonDying",
            "PhoneCall",
            "RoarTry1",
            "TovHaverimHayaCef",
            "Yanny",
            "AvivAngryBird",
            "badDogTry1",
            "BdikatReiyaHushlema",
            "CaineThatIs",
            "EladHeat1",
            "EladOnThatNote1",
            "EladQ1G5",
            "EladRoffle1",
            "EladYannyLo1",
            "HarelHeat1",
            "ImroAllGood1",
            "ImroEizeMehem2",
            "LordVerity1",
            "MyPC",
            "NatiHeat1",
            "OmerOneMoreTime",
            "OmerRecordedEverything",
            "OmerScari1",
            "PhoneCallStereoMad",
            "PhoneCallTamarMit",
            "RealTekLeft",
            "RealTekRight",
            "SectorsTry2",
            "UltrakillYou",
            "VerityFull2",
            "WrongAndStupid",
            "AvivChaintrish1",
            "AvivOpusTry1",
            "EladEizeMehemAndHaverim1",
            "EladOpusTry2",
            "HarelOpusTry1",
            "ImroOpusV1",
            "ImroPeepChipSpedTry1",
            "NatiHeatBloop1",
            "NatiOpusTry2",
            "OmerMiAmar2",
            "OmerOpusTry1",
            "TamarMitkash",
            "TamarMitkashREAL",
            "TamarMitkashV2",
            "UsingSoundboardTry1",

        ],
        "rarity_probabilities": {
            "Common": 57.6,
            "Rare": 25,
            "Epic": 15,
            "Legendary": 5,
            "Opus": 0.4,
        },
        "artwork": "assets/artworks/AgendaPack1.png",
    },
}

















