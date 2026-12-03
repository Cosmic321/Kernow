version="0.8.0"
tags={
	"Alternative History"
	"Historical"
	"Map"
}
picture="thumbnail.png"
name="Kernow: The Wars of the Three Kingdoms"
supported_version="1.20.*"
path="mod/kernow"

# Kernow core.  The map, the 121 county states, the seven countries of 1642,
# their rulers and commanders, the five creeds and the two bookmarks - and
# nothing else.  Technologies, doctrines, units, equipment, laws, spirits and
# advisor traits are the base game's own.  The rest of the mod is in four
# optional add-ons under addons/ (see README.md), each a separate mod that
# needs this one.
#
# The folders below are replaced because their base-game content describes the
# world of 1936 - its countries, states, provinces, events, focus trees and
# decisions - which does not exist on this map.  replace_path is not
# recursive, and a DLC's copy of a file cannot be hidden by it, so
# common/on_actions also carries same-name blank copies of the DLC files.
replace_path="history/states"
replace_path="history/countries"
replace_path="history/units"
replace_path="history/provinces"
replace_path="common/country_tags"
replace_path="common/countries"
replace_path="common/characters"
replace_path="common/bookmarks"
replace_path="events"
replace_path="common/national_focus"
replace_path="common/focus_inlay_windows"
replace_path="common/decisions"
replace_path="common/on_actions"
replace_path="map/strategicregions"
replace_path="map/supplyareas"
