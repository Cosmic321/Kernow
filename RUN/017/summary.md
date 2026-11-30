## Run 17

* outcome: **exited** after 26 s
* 7504 log lines, 541 distinct errors, 0 new this run
* 0 error(s) naming a Kernow file

last file the engine read before dying:

    LastRead: session_persistence/equipment_designs/equipment_designs.txt (1)

errors on a file we already stubbed - the stub lost the mount race, so a same-name override is not enough here:

    [06:56:40][no_game_date]: Invalid trigger 'is_literally_china' in common/military_industrial_organization/organizations/00_generic_organization.txt line : 37
    [06:56:40][no_game_date]: Error: "Unknown trigger-type: is_literally_china, near line: 37" in file: "common/military_industrial_organization/organizations/00_ge
    [06:56:40][no_game_date]: Invalid trigger 'is_literally_china' in common/military_industrial_organization/organizations/CHI_organization.txt line : 17
    [06:56:40][no_game_date]: Error: "Unknown trigger-type: is_literally_china, near line: 17" in file: "common/military_industrial_organization/organizations/CHI_o
    [06:56:40][no_game_date]: Invalid trigger 'is_literally_china_not_prc' in common/military_industrial_organization/organizations/CHI_organization.txt line : 61
    [06:56:40][no_game_date]: Error: "Unknown trigger-type: is_literally_china_not_prc, near line: 61" in file: "common/military_industrial_organization/organizatio
    [06:56:40][no_game_date]: Invalid trigger 'wuw_HUN_does_not_have_trianon' in common/military_industrial_organization/organizations/ENG_organization.txt line : 1
    [06:56:40][no_game_date]: Error: "Unknown trigger-type: wuw_HUN_does_not_have_trianon, near line: 1024" in file: "common/military_industrial_organization/organi
    [06:56:40][no_game_date]: Invalid trigger 'NOR_AAT' in common/military_industrial_organization/organizations/GER_organization.txt line : 33
    [06:56:40][no_game_date]: Error: "Unknown trigger-type: NOR_AAT, near line: 33" in file: "common/military_industrial_organization/organizations/GER_organization

no new error signatures: the crash is not a script error the log reports - compare runs/ between runs and check meta.yml above.
