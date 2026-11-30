#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate the 1642 doctrine system.

HOI4 1.14 moved doctrines out of the technology tree into ``common/doctrines``:
a folder holds mutually exclusive *grand doctrines*, each grand doctrine holds
*tracks*, each track is a slot for a *subdoctrine*, and each subdoctrine hands
out *rewards* as mastery accrues.  Older ``doctrine = yes`` technologies no
longer render at all, which is why the mod used to ship two dead doctrine tabs.

This script writes:

    common/doctrines/folders/00_kernow_folders.txt
    common/doctrines/grand_doctrines/kernow_land.txt
    common/doctrines/grand_doctrines/kernow_naval.txt
    common/doctrines/tracks/kernow_tracks.txt
    common/doctrines/subdoctrines/kernow_land_subdoctrines.txt
    common/doctrines/subdoctrines/kernow_naval_subdoctrines.txt
    localisation/english/kernow_doctrines_l_english.yml
    interface/kernow_doctrines.gfx

The content is a table below so that the validator can re-read what was
generated and cross-check every reference.  Run it with no arguments:

    python3 tools/gen_doctrines.py
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Modifiers the doctrine files are allowed to use.  Everything here is either a
# documented country modifier or a category-scoped unit modifier; the generator
# and validate.py both police the list so a typo cannot ship silently.
COUNTRY_MODIFIERS = {
    # army
    "army_attack_factor", "army_defence_factor", "army_org_factor",
    "army_morale_factor", "army_speed_factor", "cavalry_attack_factor",
    "cavalry_defence_factor", "planning_speed", "max_planning",
    "dig_in_speed_factor", "max_dig_in_factor", "land_reinforce_rate",
    "supply_consumption_factor", "org_loss_at_low_org_factor",
    "experience_gain_army_factor", "recon_factor", "attrition",
    # navy
    "navy_org_factor", "naval_morale_factor", "navy_screen_attack_factor",
    "naval_coordination", "navy_max_range_factor", "navy_visibility",
    "naval_retreat_chance", "positioning", "spotting_chance",
    "screening_efficiency", "repair_speed_factor",
}
# NOTE: inside a category_* = { } reward the 1.20 engine accepts soft_attack and
# hard_attack but not the bare "attack", and "defense" spelled American; the
# British "defence" is only valid inside a terrain block.
UNIT_MODIFIERS = {
    "soft_attack", "defense", "breakthrough", "hard_attack",
    "max_organisation", "max_strength",
}
UNIT_CATEGORIES = {
    "category_all_infantry", "category_cavalry", "category_artillery",
}
EQUIPMENT_TYPES = {
    "screen_ship", "capital_ship", "carrier", "submarine", "transport",
}

# --------------------------------------------------------------------------
# folders
# --------------------------------------------------------------------------
FOLDERS = [
    {
        "id": "land",
        "name_key": "KW_LAND_DOCTRINE_FOLDER",
        "text": "Land Doctrine",
        "ledger": "army",
        "ledger_gfx": "GFX_land_doctrine_folder_icon",
        "tab_gfx": "GFX_landdoctrine_tab_large",
        "color_frame": 1,
        "sound": "ui_doctrine_tab_land",
        "icon": "kw_bg_land",
        "desc": "How the war is to be fought in the field: posts, motion, or the new model.",
    },
    {
        "id": "naval",
        "name_key": "KW_NAVAL_DOCTRINE_FOLDER",
        "text": "Naval Doctrine",
        "ledger": "navy",
        "ledger_gfx": "GFX_naval_doctrine_folder_icon",
        "tab_gfx": "GFX_navaldoctrine_tab_large",
        "color_frame": 2,
        "sound": "ui_doctrine_tab_naval",
        "icon": "kw_bg_naval",
        "desc": "How the Narrow Seas are to be held: squadron, convoy, or letters of marque.",
    },
]

# --------------------------------------------------------------------------
# tracks: one slot each, filled by a subdoctrine
# --------------------------------------------------------------------------
TRACKS = [
    # --- land, war of posts
    dict(id="kw_posts_foot", name="Foot of the Garrison", icon="kw_icon_foot",
         bg="kw_bg_land", categories=["category_all_infantry"], multiplier=1.0,
         text="Garrison foot: trained bands, town companies and the shire musters."),
    dict(id="kw_posts_horse", name="Horse of the Outposts", icon="kw_icon_horse",
         bg="kw_bg_land", categories=["category_cavalry"], multiplier=1.5,
         text="Horse kept for patrols, escorts and the watching of fords and roads."),
    dict(id="kw_posts_ordnance", name="Works and Batteries", icon="kw_icon_ordnance",
         bg="kw_bg_land", categories=["category_artillery"], multiplier=2.0,
         text="Guns in batteries and the earthworks that shelter them."),
    # --- land, war of motion
    dict(id="kw_motion_foot", name="The Marching Foot", icon="kw_icon_foot",
         bg="kw_bg_land", categories=["category_all_infantry"], multiplier=1.0,
         text="Foot that can cover ground: commanded musketeers and flying columns."),
    dict(id="kw_motion_horse", name="The Charge", icon="kw_icon_horse",
         bg="kw_bg_land", categories=["category_cavalry"], multiplier=1.5,
         text="Cavalry trained to go in at the trot and break the enemy's horse."),
    dict(id="kw_motion_ordnance", name="Galloper Guns", icon="kw_icon_ordnance",
         bg="kw_bg_land", categories=["category_artillery"], multiplier=2.0,
         text="Light guns with good teams, moving with the horse."),
    # --- land, new model
    dict(id="kw_model_foot", name="The Trained Regiment", icon="kw_icon_foot",
         bg="kw_bg_land", categories=["category_all_infantry"], multiplier=1.0,
         text="Uniform drill, printed orders and sergeants who have read them."),
    dict(id="kw_model_horse", name="The Regular Troop", icon="kw_icon_horse",
         bg="kw_bg_land", categories=["category_cavalry"], multiplier=1.5,
         text="Paid and permanent troops of horse, kept up winter and summer."),
    dict(id="kw_model_ordnance", name="The Ordnance Train", icon="kw_icon_ordnance",
         bg="kw_bg_land", categories=["category_artillery"], multiplier=2.0,
         text="A train of guns, carriages, powder and spare teams that keeps the field."),
    # --- naval
    dict(id="kw_seas_screens", name="The Cruising Frigate", icon="kw_icon_screens",
         bg="kw_bg_naval", equipment=["screen_ship"], multiplier=1.0,
         text="Frigates on station, looking out and running down what they find."),
    dict(id="kw_seas_operations", name="Convoy and Blockade", icon="kw_icon_operations",
         bg="kw_bg_naval", equipment=["screen_ship"], multiplier=1.0,
         text="Escorting the colliers and the cloth fleet, and shutting up enemy ports."),
    dict(id="kw_marque_screens", name="The Privateer", icon="kw_icon_screens",
         bg="kw_bg_naval", equipment=["screen_ship"], multiplier=1.0,
         text="Armed merchantmen and frigates cruising on commission for prize money."),
    dict(id="kw_marque_operations", name="Prize and Plunder", icon="kw_icon_operations",
         bg="kw_bg_naval", equipment=["screen_ship"], multiplier=1.0,
         text="Raiding the coast, ransoming towns and selling the captures in the courts."),
]

# --------------------------------------------------------------------------
# grand doctrines
# --------------------------------------------------------------------------
GRAND_DOCTRINES = [
    dict(
        id="kw_war_of_posts", folder="land", name="The War of Posts",
        icon="kw_gd_war_of_posts", xp=60, xp_type="army",
        text="Hold the towns, the crossings and the great houses, and let the enemy "
             "break his army against walls. The war of the cautious council: Oxford "
             "and Westminster both think in garrisons, and neither will risk the field "
             "army it cannot replace.",
        effects={"max_dig_in_factor": 0.15, "dig_in_speed_factor": 0.20,
                 "army_defence_factor": 0.05, "supply_consumption_factor": -0.05},
        # one milestone per track, in track order (foot, horse, ordnance): the
        # engine pairs milestone[i] with track[i] and refuses the doctrine outright
        # if the two lists differ in length.
        milestones=[
            {"land_reinforce_rate": 0.01, "dig_in_speed_factor": 0.05},
            {"army_defence_factor": 0.05, "max_dig_in_factor": 0.05},
            {"category_artillery": {"defense": 0.10},
             "org_loss_at_low_org_factor": -0.05},
        ],
        tracks=["kw_posts_foot", "kw_posts_horse", "kw_posts_ordnance"],
        ai={"ROY": 40, "IRL": 30, "SCO": 20, "ULS": 20},
    ),
    dict(
        id="kw_war_of_motion", folder="land", name="The War of Motion",
        icon="kw_gd_war_of_motion", xp=60, xp_type="army",
        text="March fast, fall on the quarter that is not ready, and never sit still "
             "long enough to be besieged. Rupert's war: a handful of good horse and "
             "good boots are worth more than a fortress full of corn.",
        effects={"army_speed_factor": 0.08, "cavalry_attack_factor": 0.15,
                 "cavalry_defence_factor": 0.05, "planning_speed": 0.10,
                 "army_morale_factor": 0.03},
        milestones=[
            {"planning_speed": 0.05, "max_planning": 0.05},
            {"category_cavalry": {"breakthrough": 0.10},
             "army_morale_factor": 0.03},
            {"army_speed_factor": 0.03, "experience_gain_army_factor": 0.05},
        ],
        tracks=["kw_motion_foot", "kw_motion_horse", "kw_motion_ordnance"],
        ai={"ROY": 45, "SCT": 35, "IRE": 20},
    ),
    dict(
        id="kw_new_model", folder="land", name="The New Model",
        icon="kw_gd_new_model", xp=60, xp_type="army",
        text="One army, regularly paid, uniformly clothed and drilled to one book: "
             "the answer of the committee men to the ruin of local levies. Expensive, "
             "unpopular with the counties, and the finest instrument in the three "
             "kingdoms.",
        effects={"army_org_factor": 0.08, "land_reinforce_rate": 0.03,
                 "experience_gain_army_factor": 0.10, "army_morale_factor": 0.05},
        milestones=[
            {"category_all_infantry": {"max_organisation": 2}},
            {"army_morale_factor": 0.03, "org_loss_at_low_org_factor": -0.05},
            {"experience_gain_army_factor": 0.05, "planning_speed": 0.05},
        ],
        tracks=["kw_model_foot", "kw_model_horse", "kw_model_ordnance"],
        ai={"ENG": 50, "ULS": 25, "IRE": 20, "SCO": 20},
    ),
    dict(
        id="kw_narrow_seas", folder="naval", name="The Narrow Seas",
        icon="kw_gd_narrow_seas", xp=50, xp_type="navy",
        text="Hold the Channel and the Irish Sea with cruisers on station and convoys "
             "under escort. Whoever holds the Narrow Seas collects the customs, and "
             "whoever collects the customs can pay an army.",
        effects={"navy_org_factor": 0.08, "naval_morale_factor": 0.05,
                 "screening_efficiency": 0.05, "navy_screen_attack_factor": 0.05},
        milestones=[
            {"screening_efficiency": 0.05, "spotting_chance": 0.03},
            {"naval_morale_factor": 0.03, "repair_speed_factor": 0.10},
        ],
        tracks=["kw_seas_screens", "kw_seas_operations"],
        ai={"ENG": 55, "SCO": 20, "ULS": 15},
    ),
    dict(
        id="kw_letters_of_marque", folder="naval", name="Letters of Marque",
        icon="kw_gd_privateers", xp=50, xp_type="navy",
        text="Commission the merchants, sell the prizes and let the sea pay for the "
             "war. Cheap, deniable, and ruinous to the enemy's trade: the King's "
             "answer to a Parliament that owns the dockyards.",
        effects={"naval_retreat_chance": 0.08, "navy_screen_attack_factor": 0.10,
                 "spotting_chance": 0.05, "repair_speed_factor": 0.10},
        milestones=[
            {"navy_screen_attack_factor": 0.05, "spotting_chance": 0.03},
            {"naval_morale_factor": 0.03, "repair_speed_factor": 0.05},
        ],
        tracks=["kw_marque_screens", "kw_marque_operations"],
        ai={"ROY": 45, "IRE": 35, "SCT": 15},
    ),
]

# --------------------------------------------------------------------------
# subdoctrines: slot into one or more tracks
# --------------------------------------------------------------------------
SUBDOCTRINES = [
    # ---------------- land: war of posts
    dict(id="kw_shire_musters", tracks=["kw_posts_foot"], name="Shire Musters",
         icon="kw_icon_foot", xp=30, xp_type="army",
         text="The trained bands of the county, mustered at the shire town, exercised "
              "once a month and paid for by the county rate.",
         effects={"category_all_infantry": {"defense": 0.05}},
         rewards=[
             ("kw_reward_county_levies", {"category_all_infantry": {"defense": 0.05}}),
             ("kw_reward_watch_and_ward", {"dig_in_speed_factor": 0.05}),
             ("kw_reward_paid_musters", {"army_org_factor": 0.03}),
         ]),
    dict(id="kw_standing_garrisons", tracks=["kw_posts_foot"], name="Standing Garrisons",
         icon="kw_icon_foot", xp=30, xp_type="army",
         text="A permanent company in every walled town, with its own magazine, its own "
              "pay and orders to hold the place to the last.",
         effects={"max_dig_in_factor": 0.10},
         rewards=[
             ("kw_reward_garrison_estates", {"supply_consumption_factor": -0.03}),
             ("kw_reward_town_works", {"max_dig_in_factor": 0.05}),
             ("kw_reward_half_pay", {"land_reinforce_rate": 0.01}),
         ]),
    dict(id="kw_outpost_troops", tracks=["kw_posts_horse"], name="Outpost Troops",
         icon="kw_icon_horse", xp=30, xp_type="army",
         text="Small parties of horse on every road and ford, watching, warning and "
              "bringing in prisoners to be questioned.",
         effects={"cavalry_defence_factor": 0.05, "recon_factor": 0.05},
         rewards=[
             ("kw_reward_videttes", {"recon_factor": 0.05}),
             ("kw_reward_forage_parties", {"supply_consumption_factor": -0.02}),
             ("kw_reward_standing_patrols", {"cavalry_defence_factor": 0.05}),
         ]),
    dict(id="kw_county_horse", tracks=["kw_posts_horse"], name="County Horse",
         icon="kw_icon_horse", xp=30, xp_type="army",
         text="Gentlemen and their tenants mounted at their own charge: brave, "
              "ill-disciplined and unwilling to go far from home.",
         effects={"cavalry_attack_factor": 0.05},
         rewards=[
             ("kw_reward_gentlemen_troopers", {"cavalry_attack_factor": 0.05}),
             ("kw_reward_remounts", {"cavalry_defence_factor": 0.03}),
             ("kw_reward_corn_and_forage", {"supply_consumption_factor": -0.02}),
         ]),
    dict(id="kw_battery_works", tracks=["kw_posts_ordnance"], name="Batteries and Works",
         icon="kw_icon_ordnance", xp=30, xp_type="army",
         text="Gun platforms, embrasures and the gabions that let a battery fire all "
              "day without being knocked to pieces.",
         effects={"category_artillery": {"soft_attack": 0.10}},
         rewards=[
             ("kw_reward_gun_pits", {"category_artillery": {"soft_attack": 0.05}}),
             ("kw_reward_platforms", {"category_artillery": {"defense": 0.05}}),
             ("kw_reward_powder_mills", {"supply_consumption_factor": -0.03}),
         ]),
    dict(id="kw_saps_and_mines", tracks=["kw_posts_ordnance"], name="Saps and Mines",
         icon="kw_icon_ordnance", xp=30, xp_type="army",
         text="Approaches dug by night, galleries under the counterscarp and powder "
              "in the mine: the slow artillery of the siege line.",
         effects={"dig_in_speed_factor": 0.05,
                  "category_artillery": {"soft_attack": 0.05}},
         rewards=[
             ("kw_reward_approaches", {"category_artillery": {"soft_attack": 0.05}}),
             ("kw_reward_petards", {"category_artillery": {"breakthrough": 0.05}}),
             ("kw_reward_mine_galleries", {"org_loss_at_low_org_factor": -0.03}),
         ]),
    # ---------------- land: war of motion
    dict(id="kw_light_foot", tracks=["kw_motion_foot"], name="Light Foot",
         icon="kw_icon_foot", xp=30, xp_type="army",
         text="Commanded musketeers who go on ahead, line the hedges and hold the "
              "bridge until the battalions come up.",
         effects={"army_speed_factor": 0.03,
                  "category_all_infantry": {"breakthrough": 0.05}},
         rewards=[
             ("kw_reward_commanded_party", {"category_all_infantry": {"breakthrough": 0.05}}),
             ("kw_reward_light_arms", {"category_all_infantry": {"soft_attack": 0.03}}),
             ("kw_reward_marching_order", {"army_speed_factor": 0.02}),
         ]),
    dict(id="kw_flying_column", tracks=["kw_motion_foot"], name="Flying Column",
         icon="kw_icon_foot", xp=30, xp_type="army",
         text="A mixed force of horse, dragoons and foot that can be gone before dawn "
              "and be forty miles off by nightfall.",
         effects={"army_speed_factor": 0.03, "planning_speed": 0.05},
         rewards=[
             ("kw_reward_composite_columns", {"army_speed_factor": 0.02}),
             ("kw_reward_horse_logistics", {"supply_consumption_factor": -0.03}),
             ("kw_reward_sudden_march", {"planning_speed": 0.05}),
         ]),
    dict(id="kw_the_charge", tracks=["kw_motion_horse"], name="The Charge",
         icon="kw_icon_horse", xp=40, xp_type="army",
         text="Knee to knee at the trot, swords out, straight through the enemy's horse "
              "and then wheel and come again: the doctrine of the King's cavalry.",
         effects={"cavalry_attack_factor": 0.10},
         rewards=[
             ("kw_reward_sword_and_pistol", {"cavalry_attack_factor": 0.05}),
             ("kw_reward_knee_to_knee",
              {"cavalry_attack_factor": 0.03,
               "category_cavalry": {"breakthrough": 0.05}}),
             ("kw_reward_rally_and_return", {"cavalry_defence_factor": 0.05}),
         ]),
    dict(id="kw_harquebusiers", tracks=["kw_motion_horse"], name="Harquebusiers",
         icon="kw_icon_horse", xp=30, xp_type="army",
         text="Horse that fight on foot with carbine and case of pistols: slower than "
              "the charge and far more useful in a hedge country.",
         effects={"category_cavalry": {"soft_attack": 0.10}},
         rewards=[
             ("kw_reward_carbines", {"category_cavalry": {"soft_attack": 0.05}}),
             ("kw_reward_caracole", {"category_cavalry": {"defense": 0.05}}),
             ("kw_reward_troop_drill", {"cavalry_defence_factor": 0.03}),
         ]),
    dict(id="kw_galloper_guns", tracks=["kw_motion_ordnance"], name="Galloper Guns",
         icon="kw_icon_ordnance", xp=30, xp_type="army",
         text="Light drakes limbered to fast teams, galloping with the horse and "
              "unlimbering where the line breaks.",
         effects={"army_speed_factor": 0.03,
                  "category_artillery": {"soft_attack": 0.05}},
         rewards=[
             ("kw_reward_light_carriages", {"army_speed_factor": 0.02}),
             ("kw_reward_draught_horses", {"supply_consumption_factor": -0.03}),
             ("kw_reward_swift_battery", {"category_artillery": {"soft_attack": 0.05}}),
         ]),
    dict(id="kw_flying_battery", tracks=["kw_motion_ordnance"], name="The Flying Battery",
         icon="kw_icon_ordnance", xp=30, xp_type="army",
         text="A battery kept together as a unit and pushed to the point of decision, "
              "rather than parcelled out among the battalions.",
         effects={"category_artillery": {"breakthrough": 0.10}},
         rewards=[
             ("kw_reward_screw_guns", {"category_artillery": {"breakthrough": 0.05}}),
             ("kw_reward_battery_drill", {"planning_speed": 0.05}),
             ("kw_reward_spare_teams", {"land_reinforce_rate": 0.01}),
         ]),
    # ---------------- land: the new model
    dict(id="kw_regimental_drill", tracks=["kw_model_foot"], name="Regimental Drill",
         icon="kw_icon_foot", xp=40, xp_type="army",
         text="One printed exercise for the whole army, taught by sergeants who have "
              "been taught it themselves, and rehearsed until it is second nature.",
         effects={"category_all_infantry": {"max_organisation": 2}},
         rewards=[
             ("kw_reward_printed_orders",
              {"category_all_infantry": {"max_organisation": 1}}),
             ("kw_reward_sergeants_files", {"army_org_factor": 0.03}),
             ("kw_reward_weekly_exercise", {"experience_gain_army_factor": 0.05}),
         ]),
    dict(id="kw_uniform_regiments", tracks=["kw_model_foot"], name="Uniform Regiments",
         icon="kw_icon_foot", xp=30, xp_type="army",
         text="Coat and conduct money, a new colour for every regiment, and pay on the "
              "day it is due: the cheapest discipline there is.",
         effects={"army_morale_factor": 0.03, "land_reinforce_rate": 0.01},
         rewards=[
             ("kw_reward_coat_and_conduct", {"supply_consumption_factor": -0.03}),
             ("kw_reward_new_colours", {"army_morale_factor": 0.03}),
             ("kw_reward_regular_pay", {"land_reinforce_rate": 0.01}),
         ]),
    dict(id="kw_regular_troop", tracks=["kw_model_horse"], name="The Regular Troop",
         icon="kw_icon_horse", xp=40, xp_type="army",
         text="Troops of horse kept under arms through the winter on regular pay, "
              "rather than disbanded each autumn and raised again each spring.",
         effects={"cavalry_defence_factor": 0.05, "army_org_factor": 0.02},
         rewards=[
             ("kw_reward_troop_rolls", {"army_org_factor": 0.02}),
             ("kw_reward_horse_pay", {"land_reinforce_rate": 0.01}),
             ("kw_reward_squadron_drill", {"cavalry_attack_factor": 0.05}),
         ]),
    dict(id="kw_life_guard", tracks=["kw_model_horse"], name="The Life Guard",
         icon="kw_icon_horse", xp=30, xp_type="army",
         text="A household regiment of gentlemen and picked troopers, kept about the "
              "person of the general and used as the last reserve.",
         effects={"category_cavalry": {"max_organisation": 1}},
         rewards=[
             ("kw_reward_household_troops", {"category_cavalry": {"defense": 0.05}}),
             ("kw_reward_gentlemen_pensioners", {"army_morale_factor": 0.02}),
             ("kw_reward_guards_pay", {"experience_gain_army_factor": 0.05}),
         ]),
    dict(id="kw_ordnance_train", tracks=["kw_model_ordnance"], name="The Ordnance Train",
         icon="kw_icon_ordnance", xp=30, xp_type="army",
         text="Wagons, teams, spare carriages and a store of powder that moves with the "
              "army instead of waiting for it at the next county town.",
         effects={"supply_consumption_factor": -0.05},
         rewards=[
             ("kw_reward_train_wagons", {"supply_consumption_factor": -0.03}),
             ("kw_reward_gun_foundry", {"category_artillery": {"soft_attack": 0.05}}),
             ("kw_reward_spare_carriages", {"land_reinforce_rate": 0.01}),
         ]),
    dict(id="kw_siege_train", tracks=["kw_model_ordnance"], name="The Siege Train",
         icon="kw_icon_ordnance", xp=30, xp_type="army",
         text="Culverins, demi-cannon and great mortars with their own gunners, "
              "dragged from siege to siege and never sent home.",
         effects={"category_artillery": {"soft_attack": 0.05, "breakthrough": 0.05}},
         rewards=[
             ("kw_reward_great_mortars", {"category_artillery": {"soft_attack": 0.05}}),
             ("kw_reward_bombardier_companies",
              {"category_artillery": {"breakthrough": 0.05}}),
             ("kw_reward_shot_and_powder", {"supply_consumption_factor": -0.02}),
         ]),
    # ---------------- naval: the narrow seas
    dict(id="kw_cruising_orders", tracks=["kw_seas_screens"], name="Cruising Orders",
         icon="kw_icon_screens", xp=25, xp_type="navy",
         text="Frigates kept at sea on named stations with written orders, so that a "
              "sail reported off the Lizard is known in London in three days.",
         effects={"navy_org_factor": 0.03, "spotting_chance": 0.05},
         rewards=[
             ("kw_reward_lookout_frigates", {"spotting_chance": 0.05}),
             ("kw_reward_cruising_stations", {"navy_max_range_factor": 0.05}),
             ("kw_reward_signal_books", {"naval_coordination": 0.03}),
         ]),
    dict(id="kw_close_blockade", tracks=["kw_seas_screens"], name="Close Blockade",
         icon="kw_icon_screens", xp=25, xp_type="navy",
         text="Squadrons lying off the enemy's own harbours, close enough to count his "
              "masts and stop his colliers coming out.",
         effects={"navy_screen_attack_factor": 0.05, "naval_retreat_chance": 0.05},
         rewards=[
             ("kw_reward_blockade_stations",
              {"navy_screen_attack_factor": 0.05}),
             ("kw_reward_inshore_squadrons", {"naval_retreat_chance": 0.03}),
             ("kw_reward_prize_money", {"repair_speed_factor": 0.10}),
         ]),
    dict(id="kw_convoy_duty", tracks=["kw_seas_operations"], name="Convoy Duty",
         icon="kw_icon_operations", xp=25, xp_type="navy",
         text="Colliers, cloth ships and the Irish packets sailed in company under "
              "escort, and no captain to leave the convoy for a chase.",
         effects={"screening_efficiency": 0.05, "naval_morale_factor": 0.03},
         rewards=[
             ("kw_reward_convoy_escort", {"screening_efficiency": 0.05}),
             ("kw_reward_merchant_protection", {"naval_morale_factor": 0.02}),
             ("kw_reward_pressed_crews", {"repair_speed_factor": 0.05}),
         ]),
    dict(id="kw_winter_guard", tracks=["kw_seas_operations"], name="The Winter Guard",
         icon="kw_icon_operations", xp=25, xp_type="navy",
         text="A squadron kept at sea through the winter, when the enemy lays up, with "
              "dockyard hands and spare stores at the Nore and at Kinsale.",
         effects={"navy_org_factor": 0.03, "navy_visibility": -0.05},
         rewards=[
             ("kw_reward_winter_stations", {"navy_visibility": -0.05}),
             ("kw_reward_dockyard_repairs", {"repair_speed_factor": 0.10}),
             ("kw_reward_sick_berths", {"navy_org_factor": 0.02}),
         ]),
    # ---------------- naval: letters of marque
    dict(id="kw_marque_commissions", tracks=["kw_marque_screens"],
         name="Commissions of Marque", icon="kw_icon_screens", xp=25, xp_type="navy",
         text="Armed merchantmen licensed by the Admiralty to take what they can of the "
              "enemy's shipping, on a bond and a share for the Lord Admiral.",
         effects={"navy_screen_attack_factor": 0.05, "spotting_chance": 0.05},
         rewards=[
             ("kw_reward_commissions", {"navy_screen_attack_factor": 0.05}),
             ("kw_reward_admiralty_courts", {"repair_speed_factor": 0.05}),
             ("kw_reward_armed_merchantmen", {"navy_org_factor": 0.02}),
         ]),
    dict(id="kw_fire_ships", tracks=["kw_marque_screens"], name="Fire Ships",
         icon="kw_icon_screens", xp=25, xp_type="navy",
         text="Old hulls stuffed with pitch and powder, run down on the enemy at anchor "
              "with the wind behind them: the cheapest way to break a fleet.",
         effects={"navy_screen_attack_factor": 0.05, "naval_retreat_chance": 0.05},
         rewards=[
             ("kw_reward_hellburners", {"navy_screen_attack_factor": 0.05}),
             ("kw_reward_boarding_parties", {"naval_morale_factor": 0.03}),
             ("kw_reward_chain_shot", {"screening_efficiency": 0.03}),
         ]),
    dict(id="kw_raid_the_coasts", tracks=["kw_marque_operations"],
         name="Raid the Coasts", icon="kw_icon_operations", xp=25, xp_type="navy",
         text="Landings on the enemy's coast for cattle, plate and ransom; a war that "
              "pays for itself and terrifies the county committees.",
         effects={"spotting_chance": 0.05, "naval_morale_factor": 0.03},
         rewards=[
             ("kw_reward_coastal_raids", {"spotting_chance": 0.03}),
             ("kw_reward_plunder", {"repair_speed_factor": 0.05}),
             ("kw_reward_ransom", {"naval_morale_factor": 0.02}),
         ]),
    dict(id="kw_sailors_pay", tracks=["kw_marque_operations"],
         name="Sailors' Pay", icon="kw_icon_operations", xp=25, xp_type="navy",
         text="Prize money paid promptly and honestly, and pressed men given their "
              "share: the only sure way to keep a crew at sea for a second cruise.",
         effects={"navy_org_factor": 0.03, "repair_speed_factor": 0.05},
         rewards=[
             ("kw_reward_prompt_prize_money", {"navy_org_factor": 0.02}),
             ("kw_reward_ship_keepers", {"repair_speed_factor": 0.05}),
             ("kw_reward_volunteer_crews", {"naval_morale_factor": 0.02}),
         ]),
]

# sprite definitions: our own art only; icons reused across items
SPRITES = {
    "kw_gd_war_of_posts": "gfx/interface/doctrines/kw_gd_war_of_posts.dds",
    "kw_gd_war_of_motion": "gfx/interface/doctrines/kw_gd_war_of_motion.dds",
    "kw_gd_new_model": "gfx/interface/doctrines/kw_gd_new_model.dds",
    "kw_gd_narrow_seas": "gfx/interface/doctrines/kw_gd_narrow_seas.dds",
    "kw_gd_privateers": "gfx/interface/doctrines/kw_gd_privateers.dds",
    "kw_icon_foot": "gfx/interface/doctrines/kw_icon_foot.dds",
    "kw_icon_horse": "gfx/interface/doctrines/kw_icon_horse.dds",
    "kw_icon_ordnance": "gfx/interface/doctrines/kw_icon_ordnance.dds",
    "kw_icon_screens": "gfx/interface/doctrines/kw_icon_screens.dds",
    "kw_icon_operations": "gfx/interface/doctrines/kw_icon_operations.dds",
    "kw_bg_land": "gfx/interface/doctrines/kw_bg_land.dds",
    "kw_bg_naval": "gfx/interface/doctrines/kw_bg_naval.dds",
}

FOLDER_TAIL = "\n"


def ind(n):
    return "\t" * n


def effect_lines(effects, level):
    """Render a modifier dict, allowing one level of category scoping."""
    out = []
    for key, value in effects.items():
        if isinstance(value, dict):
            out.append(f"{ind(level)}{key} = {{")
            for k2, v2 in value.items():
                out.append(f"{ind(level + 1)}{k2} = {v2}")
            out.append(f"{ind(level)}}}")
        else:
            out.append(f"{ind(level)}{key} = {value}")
    return out


def check_content():
    """Fail the build on typos or dangling references before writing anything."""
    problems = []
    track_ids = {t["id"] for t in TRACKS}
    folder_ids = {f["id"] for f in FOLDERS}
    if len(track_ids) != len(TRACKS):
        problems.append("duplicate track id")
    seen_rewards = set()
    for gd in GRAND_DOCTRINES:
        if gd["folder"] not in folder_ids:
            problems.append(f"{gd['id']}: unknown folder {gd['folder']}")
        for t in gd["tracks"]:
            if t not in track_ids:
                problems.append(f"{gd['id']}: unknown track {t}")
        if len(set(gd["tracks"])) != len(gd["tracks"]):
            problems.append(f"{gd['id']}: track used twice")
        # the engine's own words: 'Grand doctrine X has mismatched number of tracks
        # and milestones'.  milestone[i] is the reward for completing track[i], so
        # a shorter or longer list makes the doctrine unloadable.
        if len(gd["milestones"]) != len(gd["tracks"]):
            problems.append(f"{gd['id']}: {len(gd['tracks'])} tracks but "
                            f"{len(gd['milestones'])} milestones")
        for block in [gd["effects"]] + gd["milestones"]:
            for k, v in block.items():
                if isinstance(v, dict):
                    for k2 in v:
                        if k2 not in UNIT_MODIFIERS:
                            problems.append(f"{gd['id']}: bad unit modifier {k2}")
                    if k not in UNIT_CATEGORIES:
                        problems.append(f"{gd['id']}: bad unit category {k}")
                elif k not in COUNTRY_MODIFIERS:
                    problems.append(f"{gd['id']}: unknown modifier {k}")
    for sd in SUBDOCTRINES:
        for t in sd["tracks"]:
            if t not in track_ids:
                problems.append(f"{sd['id']}: unknown track {t}")
        blocks = [sd["effects"]] + [r[1] for r in sd["rewards"]]
        for block in blocks:
            for k, v in block.items():
                if isinstance(v, dict):
                    for k2 in v:
                        if k2 not in UNIT_MODIFIERS:
                            problems.append(f"{sd['id']}: bad unit modifier {k2}")
                    if k not in UNIT_CATEGORIES:
                        problems.append(f"{sd['id']}: bad unit category {k}")
                elif k not in COUNTRY_MODIFIERS:
                    problems.append(f"{sd['id']}: unknown modifier {k}")
        if not sd["rewards"]:
            problems.append(f"{sd['id']}: no rewards")
        for key, _ in sd["rewards"]:
            if key in seen_rewards:
                problems.append(f"duplicate reward key {key}")
            seen_rewards.add(key)
        if sd["icon"] not in SPRITES:
            problems.append(f"{sd['id']}: missing sprite {sd['icon']}")
    for t in TRACKS:
        if t["icon"] not in SPRITES or t["bg"] not in SPRITES:
            problems.append(f"{t['id']}: missing sprite")
        for c in t.get("categories", []):
            if c not in UNIT_CATEGORIES:
                problems.append(f"{t['id']}: bad category {c}")
        for e in t.get("equipment", []):
            if e not in EQUIPMENT_TYPES:
                problems.append(f"{t['id']}: bad equipment type {e}")
        if not t.get("categories") and not t.get("equipment"):
            problems.append(f"{t['id']}: no mastery source")
    for gd in GRAND_DOCTRINES:
        if gd["icon"] not in SPRITES:
            problems.append(f"{gd['id']}: missing sprite {gd['icon']}")
    for t in TRACKS:
        if not any(t["id"] in sd["tracks"] for sd in SUBDOCTRINES):
            problems.append(f"{t['id']}: no subdoctrine fills this track")
    return problems


def write_folders():
    out = ["# Doctrine folders.  common/doctrines is replaced outright by the",
           "# descriptor, so these are the only folders in the game.", ""]
    for f in FOLDERS:
        out += [
            f"{f['id']} = {{",
            f"{ind(1)}allowed = {{",
            f"{ind(2)}always = yes",
            f"{ind(1)}}}",
            f'{ind(1)}name = "{f["name_key"]}"',
            f"{ind(1)}ledger = {f['ledger']}",
            f"{ind(1)}ledger_gfx = {f['ledger_gfx']}",
            f"{ind(1)}tab_gfx = {f['tab_gfx']}",
            f"{ind(1)}color_frame = {f['color_frame']}",
            f"{ind(1)}sound = {f['sound']}",
            "}",
            "",
        ]
    return "\n".join(out)


def write_grand(folder):
    out = []
    for gd in GRAND_DOCTRINES:
        if gd["folder"] != folder:
            continue
        out += [
            f"{gd['id']} = {{",
            f"{ind(1)}folder = {gd['folder']}",
            "",
            f"{ind(1)}name = KW_GD_{gd['id'][3:].upper()}",
            f"{ind(1)}description = KW_GD_{gd['id'][3:].upper()}_DESC",
            f"{ind(1)}icon = GFX_{gd['icon']}",
            f"{ind(1)}available = {{",
            f"{ind(2)}always = yes",
            f"{ind(1)}}}",
            "",
            f"{ind(1)}xp_cost = {gd['xp']}",
            f"{ind(1)}xp_type = {gd['xp_type']}",
            "",
            f"{ind(1)}ai_will_do = {{",
            f"{ind(2)}base = 1",
        ]
        for tag, factor in gd["ai"].items():
            out += [
                f"{ind(2)}modifier = {{",
                f"{ind(3)}factor = {factor}",
                f"{ind(3)}original_tag = {tag}",
                f"{ind(2)}}}",
            ]
        out += [f"{ind(1)}}}", ""]
        out += effect_lines(gd["effects"], 1)
        out += ["", f"{ind(1)}tracks = {{"]
        for t in gd["tracks"]:
            out.append(f"{ind(2)}{t}")
        out += [
            f"{ind(1)}}}",
            f"{ind(1)}max_track_columns = {len(gd['tracks'])}",
            "",
            f"{ind(1)}milestones = {{",
        ]
        for ms in gd["milestones"]:
            out.append(f"{ind(2)}{{")
            out += effect_lines(ms, 3)
            out.append(f"{ind(2)}}}")
        out += [f"{ind(1)}}}", "}", ""]
    header = ("# Generated by tools/gen_doctrines.py -- do not edit by hand.\n"
              f"# {folder.title()} grand doctrines: mutually exclusive, bought with "
              f"{'army' if folder == 'land' else 'navy'} experience.\n\n")
    return header + "\n".join(out)


def write_tracks():
    out = ["# Generated by tools/gen_doctrines.py -- do not edit by hand.",
           "# A track is a slot: the subdoctrine put in it decides what mastery buys.",
           ""]
    for t in TRACKS:
        out += [
            f"{t['id']} = {{",
            f"{ind(1)}name = KW_TRACK_{t['id'][3:].upper()}",
            f'{ind(1)}background = "GFX_{t["bg"]}"',
            f'{ind(1)}icon = "GFX_{t["icon"]}"',
            f'{ind(1)}icon_frame = "GFX_doctrine_decor_'
            f'{"land" if t["bg"] == "kw_bg_land" else "naval"}"',
            f"{ind(1)}mastery = {{",
            f"{ind(2)}multiplier = {t['multiplier']}",
        ]
        if t.get("categories"):
            out.append(f"{ind(2)}categories = {{")
            for c in t["categories"]:
                out.append(f"{ind(3)}{c}")
            out.append(f"{ind(2)}}}")
        if t.get("equipment"):
            out.append(f"{ind(2)}equipment = {{")
            for e in t["equipment"]:
                out.append(f"{ind(3)}{e}")
            out.append(f"{ind(2)}}}")
        out += [f"{ind(1)}}}", "}", ""]
    return "\n".join(out)


def write_subdoctrines(folder):
    tracks_in_folder = {t["id"] for t in TRACKS
                        if t["bg"] == ("kw_bg_land" if folder == "land" else "kw_bg_naval")}
    out = ["# Generated by tools/gen_doctrines.py -- do not edit by hand.", ""]
    for sd in SUBDOCTRINES:
        if not set(sd["tracks"]) & tracks_in_folder:
            continue
        out += [
            f"{sd['id']} = {{",
            f"{ind(1)}track = {{",
        ]
        for t in sd["tracks"]:
            out.append(f"{ind(2)}{t}")
        out += [
            f"{ind(1)}}}",
            f"{ind(1)}name = KW_SD_{sd['id'][3:].upper()}",
            f"{ind(1)}description = KW_SD_{sd['id'][3:].upper()}_DESC",
            f"{ind(1)}icon = GFX_{sd['icon']}",
            "",
            f"{ind(1)}xp_cost = {sd['xp']}",
            f"{ind(1)}xp_type = {sd['xp_type']}",
            "",
            f"{ind(1)}available = {{",
            f"{ind(2)}always = yes",
            f"{ind(1)}}}",
            "",
            f"{ind(1)}ai_will_do = {{",
            f"{ind(2)}base = 1",
            f"{ind(1)}}}",
            "",
        ]
        out += effect_lines(sd["effects"], 1)
        out += ["", f"{ind(1)}rewards = {{"]
        for key, eff in sd["rewards"]:
            out.append(f"{ind(2)}{key} = {{")
            out += effect_lines(eff, 3)
            out.append(f"{ind(2)}}}")
        out += [f"{ind(1)}}}", "}", ""]
    return "\n".join(out)


def write_loc():
    lines = ['l_english:']
    for f in FOLDERS:
        lines.append(f' {f["name_key"]}:0 "{f["text"]}"')
        lines.append(f' {f["name_key"]}_DESC:0 "{f["desc"]}"')
    for gd in GRAND_DOCTRINES:
        key = f"KW_GD_{gd['id'][3:].upper()}"
        lines.append(f' {key}:0 "{gd["name"]}"')
        text = gd["text"].replace('"', '\\"')
        lines.append(f' {key}_DESC:0 "{text}"')
    for t in TRACKS:
        lines.append(f' KW_TRACK_{t["id"][3:].upper()}:0 "{t["name"]}"')
    for sd in SUBDOCTRINES:
        key = f"KW_SD_{sd['id'][3:].upper()}"
        lines.append(f' {key}:0 "{sd["name"]}"')
        text = sd["text"].replace('"', '\\"')
        lines.append(f' {key}_DESC:0 "{text}"')
        for rkey, _ in sd["rewards"]:
            pretty = rkey[len("kw_reward_"):].replace("_", " ").title()
            lines.append(f' {rkey}:0 "{pretty}"')
    return "\n".join(lines) + "\n"


def write_gfx():
    out = ["spriteTypes = {",
           "\t# Doctrine art.  Generated by tools/make_doctrine_art.py",
           "\t# from the emblems in art_src/doctrine (see .gitignore)."]
    for name, tex in SPRITES.items():
        out += [
            "\tspriteType = {",
            f'\t\tname = "GFX_{name}"',
            f'\t\ttexturefile = "{tex}"',
            "\t}",
        ]
    out.append("}")
    return "\n".join(out) + "\n"


def write(rel, text, bom=False):
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8-sig" if bom else "utf-8", newline="\n") as f:
        f.write(text)
    return rel


def main():
    problems = check_content()
    if problems:
        for p in problems:
            print("CONTENT ERROR:", p)
        return 1
    written = [
        write("common/doctrines/folders/00_kernow_folders.txt", write_folders()),
        write("common/doctrines/grand_doctrines/kernow_land.txt",
              write_grand("land")),
        write("common/doctrines/grand_doctrines/kernow_naval.txt",
              write_grand("naval")),
        write("common/doctrines/tracks/kernow_tracks.txt", write_tracks()),
        write("common/doctrines/subdoctrines/kernow_land_subdoctrines.txt",
              write_subdoctrines("land")),
        write("common/doctrines/subdoctrines/kernow_naval_subdoctrines.txt",
              write_subdoctrines("naval")),
        write("localisation/english/kernow_doctrines_l_english.yml", write_loc(),
              bom=True),
        write("interface/kernow_doctrines.gfx", write_gfx()),
    ]
    rewards = sum(len(s["rewards"]) for s in SUBDOCTRINES)
    print(f"doctrines: {len(FOLDERS)} folders, {len(GRAND_DOCTRINES)} grand doctrines, "
          f"{len(TRACKS)} tracks, {len(SUBDOCTRINES)} subdoctrines, {rewards} rewards")
    for w in written:
        print("  wrote", w)
    return 0


if __name__ == "__main__":
    sys.exit(main())
