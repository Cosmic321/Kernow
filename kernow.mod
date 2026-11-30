name="Kernow: The Wars of the Three Kingdoms"
path="mod/kernow"
tags={
	"Alternative History"
	"Historical"
	"Map"
	"Gameplay"
}
picture="thumbnail.png"
version="0.5.9"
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
replace_path="common/units/names"
replace_path="common/units/names_ships"
replace_path="common/units/names_divisions"
replace_path="common/national_focus"
replace_path="common/characters"
replace_path="common/countries"
replace_path="common/country_tags"
replace_path="common/ai_templates"
replace_path="common/bookmarks"
replace_path="events"
replace_path="gfx/loadingscreens"
