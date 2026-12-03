name="Kernow: The Wars of the Three Kingdoms"
path="mod/kernow"
tags={
	"Alternative History"
	"Historical"
	"Map"
	"Gameplay"
}
picture="thumbnail.png"
version="0.6.10"
supported_version="1.20.*"

# Total conversion: these folders are replaced outright so that no vanilla 1936
# country, state, order of battle, focus tree, event or technology is loaded
# alongside the 1642 content.  gfx/loadingscreens is replaced because the
# frontend rotates every DDS in that folder - without it the base game's 126
# loading screens keep appearing between Kernow's five.
replace_path="history/states"
replace_path="history/countries"
replace_path="history/units"
replace_path="history/provinces"
replace_path="history/technologies"
replace_path="common/technologies"
replace_path="common/doctrines"
replace_path="common/doctrines/folders"
replace_path="common/doctrines/grand_doctrines"
replace_path="common/doctrines/tracks"
replace_path="common/doctrines/subdoctrines"
replace_path="common/doctrines/subdoctrines/land"
replace_path="common/doctrines/subdoctrines/naval"
replace_path="common/doctrines/subdoctrines/air"
replace_path="common/ideas"
replace_path="common/units/names_ships"
replace_path="common/national_focus"
replace_path="common/characters"
replace_path="common/countries"
replace_path="common/country_tags"
replace_path="common/ai_templates"
replace_path="common/bookmarks"
replace_path="events"
replace_path="gfx/loadingscreens"
replace_path="common/decisions"
replace_path="common/decisions/categories"
replace_path="common/country_leader"
replace_path="common/ai_navy"
replace_path="common/ai_faction_theaters"
replace_path="common/military_industrial_organization"
replace_path="common/military_industrial_organization/organizations"
replace_path="common/military_industrial_organization/policies"
replace_path="common/scorers"
replace_path="common/scripted_localisation"
replace_path="common/scripted_effects"
replace_path="common/scripted_triggers"
replace_path="common/on_actions"
replace_path="common/ai_strategy"
replace_path="common/ai_strategy_plans"
replace_path="map/strategicregions"
replace_path="map/supplyareas"
replace_path="common/focus_inlay_windows"
replace_path="common/ai_equipment"
replace_path="common/scripted_guis"
replace_path="common/peace_conference/ai_peace"

# Throughout: these folders hold 1936 content a 1642 conversion has no use for
# (ideas, decisions, MIOs, AI strategies, scripted triggers and effects), and the
# mod ships its own replacement or a placeholder file for each.
#
# Deliberately NOT replaced: databases the engine itself reads at start-up or
# during play - portraits, unit leader traits, autonomy states, operations,
# intelligence agencies and their upgrades, raids, balance of power, tech
# sharing, special projects, peace conference costs, faction templates and
# goals, collections, unit medals and the unit / division / operative /
# railway-gun name lists.  Their vanilla files mention 1936 tags and log errors
# for them, but an empty database is a crash, and an error line is not.
#
# replace_path is not recursive: it hides the files directly inside a folder,
# not its subfolders.  That is why the MIO organizations and the doctrine
# subfolders are listed on their own - left out, vanilla's MIOs loaded against
# a database the mod had half-blanked (1,600+ broken includes and trait
# parents) and vanilla subdoctrines loaded with no track to sit in.
