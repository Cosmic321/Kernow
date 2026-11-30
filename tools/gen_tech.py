# -*- coding: utf-8 -*-
"""Generates the 1642 technology tree.

Design notes (see docs/tech_gui_anchors.txt):
  * the technology screen draws one gridbox per ROOT technology id, so the mod
    reuses vanilla root ids (infantry_weapons, gw_artillery, gwtank, ...) and the
    vanilla interface file draws the period trees without editing any .gui;
  * vanilla technology files that define tanks, aircraft and 1944 doctrines are
    overwritten with empty `technologies = { }` blocks, which is the only way a
    mod can delete a technology;
  * all effects here are country-level modifiers; equipment unlocking is wired up
    in Stage 5 when the period equipment archetypes exist.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (id, x, y, parents, name, desc, modifiers)
TREES = {}

TREES["infantry"] = ("infantry_folder", [
 ("infantry_weapons", 1, 0, [], "The Pike and Shot",
  "A battalion of pikes in the centre and musketeers on the wings, the formation every army of the war is built on.",
  ["army_org_factor = 0.02"]),
 ("kw_pike_drill", 0, 2, ["infantry_weapons"], "Pike Drill",
  "The pike is cheapest and most reliable infantry weapon of the age; drill makes it steady.",
  ["max_dig_in_factor = 0.10", "army_morale_factor = 0.02"]),
 ("kw_shot_drill", 2, 2, ["infantry_weapons"], "Shot Drill",
  "Countermarch, firing by ranks and the discipline to reload under fire.",
  ["army_org_factor = 0.03"]),
 ("kw_battalion", 1, 4, ["kw_pike_drill", "kw_shot_drill"], "The Battalion",
  "Pikes and shot brigaded together under one colonel instead of hired separately by contract.",
  ["army_org_factor = 0.04", "planning_speed = 0.05"]),
 ("kw_drill_and_discipline", 1, 6, ["kw_battalion"], "Drill and Discipline",
  "The new exercise of arms, printed in English and beaten into the ranks all winter.",
  ["army_morale_factor = 0.05", "planning_speed = 0.10"]),
 ("kw_veteran_regiments", 1, 8, ["kw_drill_and_discipline"], "Veteran Regiments",
  "Regiments that have stood in the line and lived keep their officers and their reputation.",
  ["military_experience_gain_factor = 0.15", "army_org_factor = 0.03"]),
 ("support_weapons", 4, 0, [], "Small Arms",
  "Matchlocks, firelocks and the swords and pistols of the horse.",
  ["military_experience_gain_factor = 0.05"]),
 ("kw_matchlock", 4, 2, ["support_weapons"], "The Matchlock",
  "The standard musket of 1642: heavy, slow to load, and deadly at thirty paces.",
  ["army_org_factor = 0.02"]),
 ("kw_flintlock", 4, 4, ["kw_matchlock"], "The Firelock",
  "Wheellock and snaphance locks, cheaper to keep and quicker to fire than a smouldering match.",
  ["army_morale_factor = 0.03", "military_experience_gain_factor = 0.05"]),
 ("kw_bayonet", 4, 6, ["kw_flintlock"], "The Plug Bayonet",
  "A blade rammed into the muzzle turns a musketeer into a pikeman, and retires the pike.",
  ["army_org_factor = 0.05"]),
 ("tech_mountaineers", 7, 0, [], "Highland Warfare",
  "War in the hills: small columns, forced marches and the charge.",
  ["planning_speed = 0.05"]),
 ("kw_clan_levy", 7, 2, ["tech_mountaineers"], "Clan Levies",
  "The chief's word raises his name; the men serve for plunder and for their chief.",
  ["army_morale_factor = 0.03"]),
 ("kw_highland_charge", 7, 4, ["kw_clan_levy"], "The Highland Charge",
  "One volley at close range, then the broadsword and the targe at the run.",
  ["army_org_factor = 0.03", "military_experience_gain_factor = 0.10"]),
 ("marines", 9, 0, [], "Seaborne Raids",
  "Soldiers put ashore from ships, to burn a magazine or take a port.",
  ["naval_speed_factor = 0.05"]),
 ("kw_amphibious_raid", 9, 2, ["marines"], "Amphibious Raids",
  "Boats, pilots and a landing place chosen by a local guide.",
  ["naval_speed_factor = 0.05"]),
 ("kw_combined_operations", 9, 4, ["kw_amphibious_raid"], "Combined Operations",
  "Fleet and army acting on one plan, as at Plymouth and in the Western Design.",
  ["naval_speed_factor", "planning_speed = 0.05"]),
])

TREES["support"] = ("support_folder", [
 ("tech_support", 0, 0, [], "Engineers",
  "Sappers, miners and the officers who know how to trace a line of works.",
  ["max_dig_in_factor = 0.05"]),
 ("kw_field_works", 0, 2, ["tech_support"], "Field Works",
  "Shovels, gabions and fascines: the spade wins more sieges than the gun.",
  ["max_dig_in_factor = 0.10"]),
 ("kw_siege_lines", 0, 4, ["kw_field_works"], "Lines of Circumvallation",
  "A line of works around a town, and a second facing the relieving army.",
  ["dig_in_speed_factor = 0.25", "max_dig_in_factor = 0.10"]),
 ("kw_sap_and_mine", 0, 6, ["kw_siege_lines"], "Saps and Mines",
  "Approaches dug under fire, and powder laid under a bastion.",
  ["dig_in_speed_factor = 0.20"]),
 ("motorised_infantry", 3, 0, [], "Logistics",
  "An army marches on its bread, its beer and its horses.",
  ["supply_consumption_factor = -0.05"]),
 ("kw_pack_train", 3, 2, ["motorised_infantry"], "Pack Trains",
  "Mules and pack saddles for country where no cart can go.",
  ["supply_consumption_factor = -0.05"]),
 ("kw_commissariat", 3, 4, ["kw_pack_train"], "The Commissariat",
  "Commissaries, contracts and magazines: the difference between an army and a rabble.",
  ["supply_consumption_factor = -0.05", "army_morale_factor = 0.02"]),
 ("kw_living_off_the_country", 3, 6, ["kw_commissariat"], "Living off the Country",
  "Quarters, contributions and free quarter, paid for by the county.",
  ["supply_consumption_factor = -0.05"]),
 ("basic_train", 6, 0, [], "The Baggage Train",
  "Carts, oxen and the long tail that follows every army.",
  ["supply_consumption_factor = -0.03"]),
 ("kw_baggage_train", 6, 2, ["basic_train"], "Organised Baggage",
  "A march order and a place for the baggage, instead of a rout at the first alarm.",
  ["supply_consumption_factor = -0.05", "planning_speed = 0.05"]),
 ("kw_artillery_train", 6, 4, ["kw_baggage_train", "kw_ordnance_train"], "The Artillery Train",
  "Ox teams, gins and spare carriages to move heavy guns on bad roads.",
  ["supply_consumption_factor = -0.05", "planning_speed = 0.05"]),
])

TREES["artillery"] = ("artillery_folder", [
 ("gw_artillery", 0, 0, [], "Ordnance",
  "The gun foundries of the Weald and the Low Countries supply the armies of the war.",
  ["max_dig_in_factor = 0.05"]),
 ("kw_culverin", 0, 2, ["gw_artillery"], "The Culverin",
  "A long, heavy piece for battering walls and for the field.",
  ["army_org_factor = 0.02"]),
 ("kw_saker", 2, 2, ["gw_artillery"], "The Saker",
  "A lighter demi-culverin that can keep up with the foot.",
  ["army_org_factor = 0.02"]),
 ("kw_field_battery", 1, 4, ["kw_culverin", "kw_saker"], "Field Batteries",
  "Guns brigaded and served by trained crews, not hired gunners with their own pieces.",
  ["army_org_factor = 0.03", "planning_speed = 0.05"]),
 ("kw_siege_mortar", 0, 6, ["kw_culverin"], "Siege Mortars",
  "High-angle fire over a wall, and fireballs into a town.",
  ["max_dig_in_factor = 0.05"]),
 ("kw_bombard", 2, 6, ["kw_saker"], "The Bombard",
  "A great iron piece that throws a stone or iron ball at a wall for a week.",
  ["military_experience_gain_factor = 0.05"]),
 ("kw_ordnance_train", 1, 8, ["kw_field_battery", "kw_siege_mortar"], "The Ordnance Train",
  "A professional train of guns, carriages, crews and spare powder under one master of ordnance.",
  ["army_org_factor = 0.04"]),
])

TREES["armor"] = ("armour_folder", [
 ("gwtank", 0, 0, [], "The Horse",
  "Cavalry is the arm that decides battles and the arm that ruins armies in a pursuit.",
  ["army_org_factor = 0.02"]),
 ("kw_cuirassiers", 0, 2, ["gwtank"], "Cuirassiers",
  "Armoured horse with sword and pistol, kept in hand until the moment.",
  ["army_org_factor = 0.03"]),
 ("kw_dragoons", 2, 2, ["gwtank"], "Dragoons",
  "Musketeers who ride to the fight and then line the hedges on foot.",
  ["planning_speed = 0.05"]),
 ("kw_scouts", 4, 2, ["gwtank"], "Scouts and Foragers",
  "Light horse for the outposts, the vedettes and the intelligence of an army.",
  ["planning_speed = 0.10"]),
 ("kw_cavalry_charge", 1, 4, ["kw_cuirassiers"], "The Charge",
  "One squadron of disciplined horse can break a wing, and then a battle.",
  ["army_morale_factor = 0.03", "military_experience_gain_factor = 0.05"]),
 ("kw_mounted_infantry", 3, 4, ["kw_dragoons"], "Mounted Infantry",
  "Whole regiments moved by horse and fighting on foot, the cheapest mobility of the war.",
  ["planning_speed = 0.05", "supply_consumption_factor = -0.03"]),
 ("kw_horse_artillery", 4, 4, ["kw_scouts"], "Galloper Guns",
  "Light pieces hauled by horse teams to keep pace with cavalry.",
  ["planning_speed = 0.05"]),
])

TREES["electronic"] = ("electronics_folder", [
 ("radio", 0, 0, [], "Signals",
  "Letters, posts, beacons and the riders who carry an order from London to York.",
  ["planning_speed = 0.05"]),
 ("kw_scouts_and_patrols", 0, 2, ["radio"], "Scouts and Patrols",
  "A screen of horse and a chain of posts along the march.",
  ["planning_speed = 0.05"]),
 ("kw_ciphers", 2, 2, ["radio"], "Ciphers and Posts",
  "Ciphers, the post office and the interception of letters.",
  ["research_speed_factor = 0.02"]),
 ("kw_field_intelligence", 1, 4, ["kw_scouts_and_patrols", "kw_ciphers"], "Field Intelligence",
  "Intelligence officers at headquarters, and the reading of the other side's letters.",
  ["planning_speed = 0.10"]),
 ("electronic_mechanical_engineering", 5, 0, [], "Natural Philosophy",
  "The new learning: experiment, mathematics and the printing press.",
  ["research_speed_factor = 0.03"]),
 ("kw_gunfoundry", 5, 2, ["electronic_mechanical_engineering"], "The Gunfoundry",
  "Cast-iron and brass ordnance from the Weald, Sweden and the Low Countries.",
  ["research_speed_factor = 0.02"]),
 ("kw_ballistics", 5, 4, ["kw_gunfoundry"], "Ballistics",
  "Range tables, windage and the mathematics of the gun.",
  ["research_speed_factor = 0.03", "military_experience_gain_factor = 0.05"]),
 ("kw_engineering_science", 5, 6, ["kw_ballistics"], "Engineering Science",
  "The fortification literature of Vauban's teachers, read in English.",
  ["research_speed_factor = 0.03", "construction_speed_factor = 0.05"]),
])

TREES["industry"] = ("industry_folder", [
 ("construction1", 0, 0, [], "Works",
  "Masons, carpenters and the works of fortification and bridging.",
  ["construction_speed_factor = 0.05"]),
 ("kw_fortification", 0, 2, ["construction1"], "Fortification",
  "Earthworks, palisades and the old walled town brought up to the new standard.",
  ["max_dig_in_factor = 0.05"]),
 ("kw_bastion", 2, 2, ["construction1"], "The Bastion",
  "Angled bastions with flanking fire, the answer to the gun.",
  ["max_dig_in_factor = 0.10"]),
 ("kw_trace_italienne", 1, 4, ["kw_fortification", "kw_bastion"], "The Italian Trace",
  "Low, thick, angular works: the fortification of the Netherlands taught to England.",
  ["max_dig_in_factor = 0.10", "dig_in_speed_factor = 0.20"]),
 ("kw_roads_and_bridges", 4, 2, ["construction1"], "Roads and Bridges",
  "Bridge trains, causeways and the repair of the great roads.",
  ["construction_speed_factor = 0.05", "supply_consumption_factor = -0.03"]),
 ("basic_machine_tools", 7, 0, [], "Manufactures",
  "Water-powered works: the forge, the mill and the workshop.",
  ["industrial_capacity_factory = 0.05"]),
 ("kw_weapon_works", 7, 2, ["basic_machine_tools"], "Weapon Works",
  "Regimental armourers and the forges of Birmingham and the Weald.",
  ["industrial_capacity_factory = 0.05"]),
 ("kw_powder_mills", 9, 2, ["basic_machine_tools"], "Powder Mills",
  "Corning, grinding and the supply of powder without which no army can fight.",
  ["production_speed_buildings_factor = 0.05"]),
 ("kw_clothing", 7, 4, ["kw_weapon_works"], "Clothing and Shoe Works",
  "Coats, breeches and shoes: the things that actually kill an army in winter.",
  ["production_speed_buildings_factor = 0.05", "army_morale_factor = 0.02"]),
 ("fuel_silos", 12, 0, [], "Magazines",
  "Storehouses, magazines and the safe keeping of powder and bread.",
  ["supply_consumption_factor = -0.03"]),
 ("kw_storehouses", 12, 2, ["fuel_silos"], "Storehouses",
  "A magazine in every county town, and a garrison to hold it.",
  ["supply_consumption_factor = -0.05"]),
 ("kw_remount_depots", 12, 4, ["kw_storehouses"], "Remount Depots",
  "Horse fairs, remounts and the supply of the cavalry.",
  ["supply_consumption_factor = -0.03", "planning_speed = 0.05"]),
])

TREES["doctrine"] = ("land_doctrine_folder", [
 ("grand_battleplan", 0, 0, [], "The Dutch Brigade",
  "The Dutch school of Maurice and Vere: small battalions, deep ranks and the drill book.",
  ["army_org_factor = 0.02"]),
 ("kw_dutch_drill", 0, 2, ["grand_battleplan"], "The Exercise of Arms",
  "The printed exercise, practised by every company until the motions are automatic.",
  ["army_morale_factor = 0.03"]),
 ("kw_brigade", 1, 4, ["kw_dutch_drill"], "The Brigade",
  "Battalions brigaded under one commander, with their own guns and horse.",
  ["army_org_factor = 0.03", "planning_speed = 0.05"]),
 ("mobile_warfare", 4, 0, [], "The Swedish Discipline",
  "Gustavus's way: shallower ranks, more muskets, and aggression at every level.",
  ["army_org_factor = 0.02"]),
 ("kw_shallow_ranks", 4, 2, ["mobile_warfare"], "Shallow Ranks",
  "Six deep instead of ten: more fire from the same frontage.",
  ["military_experience_gain_factor = 0.05"]),
 ("kw_combined_arms", 5, 4, ["kw_shallow_ranks", "kw_brigade"], "Combined Arms",
  "Horse, foot and guns fighting as one command, and the training to do it.",
  ["army_org_factor = 0.03", "planning_speed = 0.10"]),
 ("superior_firepower", 8, 0, [], "Fire Discipline",
  "The battalion that fires by ranks, together, at the word, beats one that fires at will.",
  ["army_morale_factor = 0.02"]),
 ("kw_volley", 8, 2, ["superior_firepower"], "Volley Fire",
  "Three ranks firing at once into the smoke, then the countermarch.",
  ["army_org_factor = 0.03"]),
 ("kw_fire_and_movement", 9, 4, ["kw_volley"], "Fire and Movement",
  "Half the battalion fires while the other half moves; the drill that wins a hedge line.",
  ["planning_speed = 0.10"]),
 ("mass_assault", 12, 0, [], "The Highland Way",
  "War as the clans fight it: speed, surprise and the charge delivered at the run.",
  ["army_morale_factor = 0.02"]),
 ("kw_clan_warfare", 12, 2, ["mass_assault"], "Clan Warfare",
  "Small columns, night marches and the target chosen by a local guide.",
  ["planning_speed = 0.05"]),
 ("kw_the_charge_doctrine", 13, 4, ["kw_clan_warfare"], "The Decisive Charge",
  "Everything staked on one rush at the right moment, before the enemy can fire twice.",
  ["army_org_factor = 0.02", "military_experience_gain_factor = 0.10"]),
])

TREES["siege"] = ("air_techs_folder", [
 ("early_fighter", 0, 0, [], "Siegecraft",
  "The art of the siege: approaches, trenches, mines and the storming party.",
  ["max_dig_in_factor = 0.05"]),
 ("kw_approaches", 0, 2, ["early_fighter"], "Approaches",
  "Saps and trenches zig-zagged towards a wall, out of the line of the flanking guns.",
  ["dig_in_speed_factor = 0.15"]),
 ("kw_trenches", 2, 2, ["early_fighter"], "Trenches and Gabions",
  "Gabions, fascines and the trench that lets a battery live under the wall.",
  ["max_dig_in_factor = 0.10"]),
 ("kw_mining", 1, 4, ["kw_approaches", "kw_trenches"], "Mines and Petards",
  "Powder under a bastion, and a petard on a gate.",
  ["dig_in_speed_factor = 0.20"]),
 ("kw_circumvallation", 1, 6, ["kw_mining"], "Circumvallation",
  "A line of works turned outward against the relieving army while the siege goes on.",
  ["max_dig_in_factor = 0.10", "army_morale_factor = 0.02"]),
 ("kw_storming", 3, 4, ["kw_trenches"], "Storming Parties",
  "Volunteers for the breach, with grenades, axes and a promise of the town.",
  ["military_experience_gain_factor = 0.10"]),
 ("early_bomber", 5, 0, [], "Siege Ordnance",
  "The heavy pieces of a siege train and the science of beating a wall down.",
  ["army_org_factor = 0.02"]),
 ("kw_bombardment", 5, 2, ["early_bomber"], "Bombardment",
  "Batteries laid against one face, firing in relays until the wall comes down.",
  ["military_experience_gain_factor = 0.05"]),
 ("kw_great_mortars", 5, 4, ["kw_bombardment"], "Great Mortars",
  "Thirteen-inch mortars throwing fireballs over a wall into the streets.",
  ["max_dig_in_factor = 0.05"]),
])

TREES["naval"] = ("mtgnavalfolder", [
 ("early_ship_hull_light", 0, 0, [], "Frigates and Pinnaces",
  "The small, fast, weatherly ships that do the work of this war at sea.",
  ["naval_speed_factor = 0.05"]),
 ("kw_frigate_squadron", 0, 2, ["early_ship_hull_light"], "Frigate Squadrons",
  "Squadrons cruising for prizes, convoys and intelligence.",
  ["naval_speed_factor = 0.05"]),
 ("kw_fire_ships", 2, 2, ["early_ship_hull_light"], "Fire Ships",
  "Old hulls filled with powder and pitch, and a crew that must be paid well.",
  ["naval_speed_factor = 0.05"]),
 ("kw_convoy_escort", 1, 4, ["kw_frigate_squadron", "kw_fire_ships"], "Convoy and Escort",
  "Protected convoys, escorted colliers and the victualling of armies overseas.",
  ["supply_consumption_factor = -0.03"]),
 ("early_ship_hull_cruiser", 6, 0, [], "Great Ships",
  "The second and third rates that carry the weight of a fleet.",
  ["naval_speed_factor = 0.05"]),
 ("kw_second_rate", 6, 2, ["early_ship_hull_cruiser"], "Second Rates",
  "Ninety guns and three decks, the backbone of a fleet action.",
  ["naval_speed_factor = 0.05"]),
 ("kw_first_rate", 6, 4, ["kw_second_rate"], "First Rates",
  "The great ships of the line, the Sovereign and her sisters.",
  ["naval_speed_factor = 0.05"]),
 ("basic_battery", 10, 0, [], "Naval Ordnance",
  "Broadside guns, their carriages and their crews.",
  ["naval_speed_factor = 0.05"]),
 ("kw_broadside", 10, 2, ["basic_battery"], "The Broadside",
  "Firing by divisions, into the hull, at pistol range.",
  ["naval_speed_factor = 0.05"]),
 ("mtg_transport", 12, 0, [], "Transports and Victualling",
  "The transport service that carries an army to Ireland or to Scotland.",
  ["supply_consumption_factor = -0.03"]),
 ("kw_transport_service", 12, 2, ["mtg_transport"], "The Transport Service",
  "Hired transports, masters, pilots and a plan for landing.",
  ["supply_consumption_factor = -0.03"]),
])

# Vanilla files replaced with an empty technologies block: this is the only way a
# mod can delete a technology from the game.
BLANK = [
    "air_techs", "bba_air_techs", "air_doctrine", "bba_air_doctrine",
    "land_doctrine", "naval_doctrine", "naval", "MTG_naval_Support",
    "anti_air", "anti_tank", "anti_tank_tech", "ballistic_missiles", "nuclear",
    "rocketry", "special_projects_tech", "engineering", "electronic",
    "motorised", "motorised_tech", "special_forces_tech", "bba_special_forces",
]

CATEGORIES = """	light_air
	medium_air
	heavy_air
	armor
	cat_light_armor
	cat_medium_armor
	cat_heavy_armor
	artillery
	cat_anti_tank
	cat_anti_air
	naval_air
	infantry_weapons
	motorized_equipment
	cat_mechanized_equipment
	naval_equipment
	rocketry
	nuclear
	industry
	electronics
	cat_fortification
	land_doctrine
	air_doctrine
	naval_doctrine
	jet_technology
	synth_resources
	encryption_tech
	decryption_tech
	computing_tech
	radar_tech
	infantry_tech
	marine_tech
	construction_tech
	excavation_tech
	air_equipment
	support_tech
	para_tech
	engineers_tech
	recon_tech
	mountaineers_tech
	rangers_tech_cat
	military_police_tech
	hospital_tech
	logistics_tech
	signal_company_tech
	maintenance_company_tech
	naval_mines
	concentrated_industry_category
	dispersed_industry_category
	asw_tech
	cat_production
	cat_scout_plane
	train_tech
	cat_armored_cars
	cat_special_forces_generic
"""

FOLDERS = """	infantry_folder = {
		ledger = army
	}
	support_folder = {
		ledger = army
	}
	artillery_folder = {
		ledger = army
	}
	armour_folder = {
		ledger = army
		available = {
			has_dlc_nsb = no
		}
	}
	nsb_armour_folder = {
		ledger = army
		available = {
			has_dlc_nsb = yes
		}
	}
	electronics_folder = {
		ledger = civilian
	}
	industry_folder = {
		ledger = civilian
	}
	mtgnavalfolder = {
		ledger = navy
	}
	mtgnavalsupportfolder = {
		ledger = navy
	}
	land_doctrine_folder = {
		ledger = army
		doctrine = yes
	}
	naval_doctrine_folder = {
		ledger = navy
		doctrine = yes
	}
	air_doctrine_folder = {
		ledger = air
		doctrine = yes
	}
	special_forces_doctrine_folder = {
		ledger = army
		doctrine = yes
	}
	air_techs_folder = {
		ledger = air
		available = { has_dlc_bba = no }
	}
	bba_air_techs_folder = {
		ledger = air
		available = { has_dlc_bba = yes }
	}
"""

FOLDER_OF_TREE = {
    "infantry": "infantry_folder", "support": "support_folder",
    "artillery": "artillery_folder", "armor": "armour_folder",
    "electronic": "electronics_folder", "industry": "industry_folder",
    "naval": "mtgnavalfolder",
}

CATEGORY_OF_TREE = {
    "infantry": "infantry_weapons", "support": "support_tech",
    "artillery": "artillery", "armor": "armor",
    "electronic": "electronics", "industry": "industry",
    "naval": "naval_equipment",
    "siege": "cat_fortification",
    "doctrine": "land_doctrine",
}

# What each technology unlocks (equipment archetypes and sub-units).
UNLOCKS = {
    "infantry_weapons": ["enable_equipments = { kw_matchlock_eq kw_pikes }",
                         "enable_subunits = { kw_pike_and_shot kw_trained_band }"],
    "kw_shot_drill": ["enable_subunits = { kw_musketeers }"],
    "kw_flintlock": ["enable_equipments = { kw_firelock_eq }"],
    "kw_bayonet": ["enable_equipments = { kw_flintlock_eq }"],
    "kw_clan_levy": ["enable_subunits = { kw_highlanders }"],
    "kw_amphibious_raid": ["enable_subunits = { kw_seaborne_raiders }"],
    "gwtank": ["enable_subunits = { kw_horse }", "enable_equipments = { kw_swords_and_pistols }"],
    "kw_dragoons": ["enable_subunits = { kw_dragoon_regiment }"],
    "gw_artillery": ["enable_equipments = { kw_culverin_eq }", "enable_subunits = { kw_ordnance }"],
    "kw_saker": ["enable_equipments = { kw_saker_eq }"],
    "kw_siege_mortar": ["enable_equipments = { kw_siege_mortar_eq }"],
    "motorised_infantry": ["enable_equipments = { kw_wagon }"],
    "early_ship_hull_light": ["enable_equipments = { ship_hull_light_1 ship_light_battery_1 light_ship_engine_1 }"],
}

TECH_INFO = {}

for tree, (folder, techs) in TREES.items():
    lines = ["technologies = {", ""]
    for (tid, x, y, parents, name, desc, mods) in techs:
        TECH_INFO[tid] = (name, desc, tree)
        lines.append("\t%s = {" % tid)
        for m in mods:
            lines.append("\t\t%s" % m)
        for extra in UNLOCKS.get(tid, []):
            lines.append("\t\t%s" % extra)
        if parents:
            lines.append("\t\tdependencies = {")
            for p in parents:
                lines.append("\t\t\t%s = 1" % p)
            lines.append("\t\t}")
        leads = [t[0] for t in techs if tid in t[3]]
        for child in leads:
            lines.append("\t\tpath = {")
            lines.append("\t\t\tleads_to_tech = %s" % child)
            lines.append("\t\t\tresearch_cost_coeff = 1")
            lines.append("\t\t}")
        if tree == "doctrine":
            lines.append("\t\tdoctrine = yes")
        lines.append("\t\tresearch_cost = 1.0")
        lines.append("\t\tstart_year = 1642")
        folders = [folder]
        if tree == "siege":
            folders = ["air_techs_folder", "bba_air_techs_folder"]
        for fname in folders:
            lines.append("\t\tfolder = {")
            lines.append("\t\t\tname = %s" % fname)
            lines.append("\t\t\tposition = { x = %d y = %d }" % (x, y))
            lines.append("\t\t}")
        lines.append("\t\tcategories = {")
        lines.append("\t\t\t%s" % CATEGORY_OF_TREE[tree])
        lines.append("\t\t}")
        lines.append("\t\tai_will_do = {")
        lines.append("\t\t\tfactor = 1")
        lines.append("\t\t}")
        lines.append("\t}")
        lines.append("")
    lines.append("}")
    fname = {"naval": "MTG_naval", "electronic": "electronic_mechanical_engineering"}.get(tree, tree)
    open(os.path.join(ROOT, "common", "technologies", "%s.txt" % fname), "w").write("\n".join(lines))

for name in BLANK:
    open(os.path.join(ROOT, "common", "technologies", "%s.txt" % name), "w").write(
        "technologies = {\n}\n")

open(os.path.join(ROOT, "common", "technology_tags", "00_technology.txt"), "w").write(
    "technology_categories = {\n" + CATEGORIES + "}\n\n"
    "technology_folders = {\n" + FOLDERS + "}\n")

loc = ["l_english:"]
for tid, (name, desc, tree) in TECH_INFO.items():
    loc.append(' %s:0 "%s"' % (tid, name))
    loc.append(' %s_desc:0 "%s"' % (tid, desc))
folder_loc = {
    "infantry_folder": ("Infantry", "Foot, muskets and the drill that makes them an army."),
    "support_folder": ("Support", "Engineers, logistics and the baggage of an army."),
    "artillery_folder": ("Ordnance", "Guns, mortars and the train that moves them."),
    "armour_folder": ("Horse", "Cavalry, dragoons and the charge."),
    "nsb_armour_folder": ("Horse", "Cavalry, dragoons and the charge."),
    "electronics_folder": ("Learning", "Signals, intelligence and natural philosophy."),
    "industry_folder": ("Industry", "Works, manufactures and magazines."),
    "mtgnavalfolder": ("Navy", "Ships, ordnance and the transport service."),
    "mtgnavalsupportfolder": ("Naval Support", "Support for the fleet."),
    "land_doctrine_folder": ("Drill", "Doctrine of the armies of the civil war."),
    "naval_doctrine_folder": ("Naval Doctrine", "Doctrine of the fleet."),
    "air_doctrine_folder": ("Doctrine", "Not used in the wars of the three kingdoms."),
    "air_techs_folder": ("Siegecraft", "Approaches, mines, batteries and the storming party."),
    "bba_air_techs_folder": ("Siegecraft", "Approaches, mines, batteries and the storming party."),
}
for fid, (name, desc) in folder_loc.items():
    loc.append(' %s:0 "%s"' % (fid, name))
    loc.append(' %s_desc:0 "%s"' % (fid, desc))

open(os.path.join(ROOT, "localisation", "english", "kernow_tech_l_english.yml"), "wb").write(
    b"\xef\xbb\xbf" + ("\n".join(loc) + "\n").encode())

print("techs: %d in %d files; %d blank overrides" % (len(TECH_INFO), len(TREES), len(BLANK)))
