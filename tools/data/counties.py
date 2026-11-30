# -*- coding: utf-8 -*-
"""
Kernow: 1642 -- master settlement table.

One entry per historic county (state), plus the Isle of Man.
Coordinates are the county town, used both as the Voronoi seed for the
county's territory on the generated map and as the seed for its first province.

pop_k   = estimated population in thousands, c.1642
provs   = number of provinces the county is cut into
infra   = infrastructure 1-4 (period roads: 1 = moorland track, 4 = Thames valley)
terrain = dominant terrain class
res     = state resources. Resource *types* are relocalised (see docs/MAP.md):
          steel=iron, aluminium=copper, tungsten=saltpetre, chromium=tin,
          oil=timber, rubber=hemp
vps     = list of (town, value) for the county town, then (town, lat, lon, value)
          for extra victory points
owner   = country tag holding the state at the 1642 start
"""

# tag ownership at 22 August 1642 (see docs/COUNTRIES.md for the faction scheme)
# ENG = Parliament, ROY = Royalist England, SCO = Covenanters,
# IRE = Confederate Ireland, ULS = Ulster Protestant (Laggan), IRL = Ormond Royalists

ENGLAND = [
    ("Bedfordshire", "Bedford", 52.14, -0.47, 45, 2, 3, "plains", {"steel": 1}, [("Bedford", 2)], "ENG"),
    ("Berkshire", "Reading", 51.45, -0.97, 60, 2, 3, "plains", {}, [("Reading", 2), ("Windsor", 51.48, -0.60, 2)], "ENG"),
    ("Buckinghamshire", "Aylesbury", 51.82, -0.81, 75, 3, 3, "plains", {}, [("Aylesbury", 2)], "ENG"),
    ("Cambridgeshire", "Cambridge", 52.21, 0.12, 70, 3, 3, "plains", {}, [("Cambridge", 2), ("Ely", 52.40, 0.26, 1)], "ENG"),
    ("Cheshire", "Chester", 53.19, -2.89, 70, 3, 3, "plains", {"steel": 1}, [("Chester", 3), ("Nantwich", 53.07, -2.52, 1)], "ROY"),
    ("Cornwall", "Truro", 50.26, -5.05, 90, 4, 1, "hills", {"chromium": 6}, [("Truro", 2), ("Penzance", 50.12, -5.54, 1)], "ROY"),
    ("Cumberland", "Carlisle", 54.89, -2.94, 45, 3, 1, "hills", {"steel": 2}, [("Carlisle", 2)], "ROY"),
    ("Derbyshire", "Derby", 52.92, -1.48, 70, 3, 2, "hills", {"steel": 1}, [("Derby", 2)], "ENG"),
    ("Devon", "Exeter", 50.72, -3.53, 200, 5, 2, "hills", {"chromium": 3}, [("Exeter", 3), ("Plymouth", 50.37, -4.14, 3), ("Barnstaple", 51.08, -4.06, 1)], "ROY"),
    ("Dorset", "Dorchester", 50.71, -2.44, 70, 3, 2, "plains", {}, [("Dorchester", 2), ("Poole", 50.72, -2.00, 1), ("Lyme Regis", 50.73, -2.93, 1)], "ROY"),
    ("Durham", "Durham", 54.78, -1.58, 50, 3, 2, "hills", {"steel": 2}, [("Durham", 2), ("Sunderland", 54.91, -1.38, 1)], "ROY"),
    ("Essex", "Chelmsford", 51.73, 0.48, 130, 4, 3, "plains", {"steel": 1, "tungsten": 2}, [("Chelmsford", 2), ("Colchester", 51.89, 0.90, 2)], "ENG"),
    ("Gloucestershire", "Gloucester", 51.87, -2.24, 130, 4, 3, "plains", {"steel": 3}, [("Gloucester", 3), ("Bristol", 51.45, -2.59, 4), ("Cirencester", 51.72, -1.97, 1)], "ENG"),
    ("Hampshire", "Winchester", 51.06, -1.31, 110, 4, 3, "plains", {}, [("Winchester", 3), ("Portsmouth", 50.80, -1.09, 3), ("Southampton", 50.90, -1.40, 2)], "ENG"),
    ("Herefordshire", "Hereford", 52.06, -2.72, 55, 2, 2, "plains", {"steel": 1}, [("Hereford", 2)], "ROY"),
    ("Hertfordshire", "Hertford", 51.80, -0.08, 60, 2, 3, "plains", {}, [("Hertford", 1), ("St Albans", 51.75, -0.34, 1)], "ENG"),
    ("Huntingdonshire", "Huntingdon", 52.33, -0.18, 30, 2, 2, "plains", {}, [("Huntingdon", 1)], "ENG"),
    ("Kent", "Maidstone", 51.27, 0.52, 180, 4, 3, "plains", {}, [("Maidstone", 2), ("Canterbury", 51.28, 1.08, 2), ("Dover", 51.13, 1.31, 3), ("Chatham", 51.38, 0.53, 2)], "ENG"),
    ("Lancashire", "Lancaster", 54.05, -2.80, 120, 4, 2, "hills", {"steel": 1}, [("Lancaster", 2), ("Liverpool", 53.41, -2.98, 2), ("Manchester", 53.48, -2.24, 2), ("Preston", 53.76, -2.70, 1)], "ROY"),
    ("Leicestershire", "Leicester", 52.63, -1.13, 80, 3, 3, "plains", {}, [("Leicester", 2)], "ENG"),
    ("Lincolnshire", "Lincoln", 53.23, -0.54, 130, 5, 2, "plains", {"steel": 1, "tungsten": 1}, [("Lincoln", 2), ("Boston", 52.98, -0.03, 1), ("Grimsby", 53.57, -0.08, 1)], "ENG"),
    ("Middlesex", "London", 51.51, -0.13, 300, 5, 4, "plains", {"tungsten": 4}, [("London", 6), ("Westminster", 51.50, -0.14, 3), ("Tottenham", 51.59, -0.07, 1)], "ENG"),
    ("Monmouthshire", "Monmouth", 51.81, -2.72, 40, 3, 2, "hills", {"steel": 2}, [("Monmouth", 2), ("Newport", 51.59, -2.99, 1)], "ROY"),
    ("Norfolk", "Norwich", 52.63, 1.30, 180, 5, 3, "plains", {"rubber": 2, "tungsten": 2}, [("Norwich", 3), ("Yarmouth", 52.61, 1.73, 2), ("King's Lynn", 52.75, 0.40, 1)], "ENG"),
    ("Northamptonshire", "Northampton", 52.24, -0.89, 90, 3, 3, "plains", {}, [("Northampton", 2)], "ENG"),
    ("Northumberland", "Alnwick", 55.41, -1.71, 45, 3, 1, "hills", {"steel": 2}, [("Alnwick", 1), ("Newcastle", 54.97, -1.61, 3), ("Berwick", 55.77, -2.01, 2)], "ROY"),
    ("Nottinghamshire", "Nottingham", 52.95, -1.15, 70, 3, 2, "plains", {"steel": 1}, [("Nottingham", 3), ("Newark", 53.08, -0.81, 2)], "ROY"),
    ("Oxfordshire", "Oxford", 51.75, -1.26, 80, 3, 3, "plains", {}, [("Oxford", 3)], "ROY"),
    ("Rutland", "Oakham", 52.67, -0.73, 12, 2, 2, "plains", {}, [("Oakham", 1)], "ROY"),
    ("Shropshire", "Shrewsbury", 52.71, -2.75, 90, 3, 2, "hills", {"steel": 2}, [("Shrewsbury", 3), ("Ludlow", 52.37, -2.72, 1)], "ROY"),
    ("Somerset", "Taunton", 51.02, -3.10, 180, 4, 2, "hills", {"tungsten": 2, "rubber": 1}, [("Taunton", 2), ("Bath", 51.38, -2.36, 2), ("Bridgwater", 51.13, -3.00, 1)], "ROY"),
    ("Staffordshire", "Stafford", 52.80, -2.12, 90, 3, 2, "hills", {"steel": 3}, [("Stafford", 2), ("Lichfield", 52.68, -1.83, 1)], "ROY"),
    ("Suffolk", "Ipswich", 52.06, 1.16, 160, 4, 3, "plains", {"rubber": 2}, [("Ipswich", 2), ("Bury St Edmunds", 52.24, 0.71, 2)], "ENG"),
    ("Surrey", "Guildford", 51.24, -0.57, 100, 3, 3, "plains", {}, [("Guildford", 2), ("Southwark", 51.50, -0.09, 2)], "ENG"),
    ("Sussex", "Lewes", 50.87, 0.01, 90, 4, 2, "plains", {"steel": 2, "oil": 1}, [("Lewes", 2), ("Chichester", 50.84, -0.78, 1), ("Rye", 50.95, 0.73, 1)], "ENG"),
    ("Warwickshire", "Warwick", 52.28, -1.59, 80, 3, 3, "plains", {}, [("Warwick", 2), ("Coventry", 52.41, -1.51, 2), ("Birmingham", 52.48, -1.90, 1)], "ENG"),
    ("Westmorland", "Kendal", 54.33, -2.75, 25, 2, 1, "hills", {}, [("Kendal", 1)], "ROY"),
    ("Wiltshire", "Salisbury", 51.07, -1.80, 130, 4, 2, "plains", {}, [("Salisbury", 2), ("Devizes", 51.35, -1.99, 1)], "ENG"),
    ("Worcestershire", "Worcester", 52.19, -2.22, 80, 3, 2, "plains", {"steel": 1}, [("Worcester", 2)], "ROY"),
    # Yorkshire: the largest county in England, split into its three historic ridings
    ("North Riding of Yorkshire", "Northallerton", 54.34, -1.43, 120, 4, 2, "hills", {}, [("Northallerton", 1), ("York", 53.96, -1.08, 4), ("Scarborough", 54.28, -0.40, 1)], "ROY"),
    ("East Riding of Yorkshire", "Beverley", 53.84, -0.43, 90, 3, 2, "plains", {}, [("Beverley", 1), ("Hull", 53.74, -0.33, 3)], "ROY"),
    ("West Riding of Yorkshire", "Wakefield", 53.68, -1.50, 190, 5, 2, "hills", {"steel": 2}, [("Wakefield", 2), ("Leeds", 53.80, -1.55, 2), ("Sheffield", 53.38, -1.47, 1)], "ENG"),
]

WALES = [
    ("Anglesey", "Beaumaris", 53.26, -4.09, 15, 2, 1, "plains", {}, [("Beaumaris", 1)], "ROY"),
    ("Brecknockshire", "Brecon", 51.95, -3.39, 35, 3, 1, "hills", {}, [("Brecon", 1)], "ROY"),
    ("Cardiganshire", "Cardigan", 52.08, -4.66, 30, 3, 1, "hills", {}, [("Cardigan", 1)], "ROY"),
    ("Carmarthenshire", "Carmarthen", 51.86, -4.31, 45, 3, 1, "hills", {}, [("Carmarthen", 2)], "ROY"),
    ("Carnarvonshire", "Caernarfon", 53.14, -4.27, 25, 3, 1, "hills", {"oil": 1}, [("Caernarfon", 2)], "ROY"),
    ("Denbighshire", "Denbigh", 53.18, -3.42, 40, 3, 1, "hills", {"steel": 1}, [("Denbigh", 2), ("Wrexham", 53.05, -2.99, 1)], "ROY"),
    ("Flintshire", "Flint", 53.17, -3.13, 20, 2, 1, "hills", {}, [("Flint", 1)], "ROY"),
    ("Glamorganshire", "Cardiff", 51.48, -3.18, 55, 4, 2, "hills", {"steel": 3}, [("Cardiff", 2), ("Swansea", 51.62, -3.94, 2)], "ROY"),
    ("Merionethshire", "Dolgellau", 52.74, -3.88, 20, 3, 1, "hills", {"oil": 2}, [("Dolgellau", 1)], "ROY"),
    ("Montgomeryshire", "Montgomery", 52.56, -3.15, 30, 3, 1, "hills", {"oil": 1}, [("Montgomery", 1)], "ROY"),
    ("Pembrokeshire", "Pembroke", 51.67, -4.92, 40, 3, 1, "hills", {}, [("Pembroke", 2), ("Tenby", 51.67, -4.70, 1)], "ROY"),
    ("Radnorshire", "Presteigne", 52.27, -3.01, 18, 2, 1, "hills", {}, [("Presteigne", 1)], "ROY"),
]

SCOTLAND = [
    ("Aberdeenshire", "Aberdeen", 57.15, -2.09, 60, 4, 2, "hills", {}, [("Aberdeen", 3)], "SCT"),
    ("Angus", "Forfar", 56.64, -2.89, 55, 3, 2, "hills", {}, [("Forfar", 1), ("Dundee", 56.46, -2.97, 2), ("Montrose", 56.71, -2.47, 1)], "SCO"),
    ("Argyllshire", "Inveraray", 56.23, -5.07, 30, 4, 1, "hills", {"oil": 2}, [("Inveraray", 1), ("Campbeltown", 55.42, -5.61, 1)], "SCO"),
    ("Ayrshire", "Ayr", 55.46, -4.63, 55, 3, 2, "hills", {}, [("Ayr", 2)], "SCO"),
    ("Banffshire", "Banff", 57.66, -2.52, 25, 2, 1, "hills", {}, [("Banff", 1)], "SCO"),
    ("Berwickshire", "Duns", 55.78, -2.34, 20, 2, 2, "hills", {}, [("Duns", 1)], "SCO"),
    ("Buteshire", "Rothesay", 55.83, -5.06, 8, 2, 1, "hills", {}, [("Rothesay", 1)], "SCO"),
    ("Caithness", "Wick", 58.44, -3.09, 12, 2, 1, "hills", {}, [("Wick", 1)], "SCO"),
    ("Clackmannanshire", "Alloa", 56.11, -3.79, 8, 2, 2, "hills", {}, [("Alloa", 1)], "SCO"),
    ("Dumbartonshire", "Dumbarton", 55.94, -4.57, 15, 2, 2, "hills", {}, [("Dumbarton", 1)], "SCO"),
    ("Dumfriesshire", "Dumfries", 55.07, -3.61, 30, 3, 2, "hills", {}, [("Dumfries", 2)], "SCO"),
    ("Edinburghshire", "Edinburgh", 55.95, -3.19, 60, 3, 3, "hills", {}, [("Edinburgh", 5), ("Leith", 55.98, -3.17, 2)], "SCO"),
    ("Elginshire", "Elgin", 57.65, -3.31, 25, 3, 1, "hills", {}, [("Elgin", 1)], "SCO"),
    ("Fifeshire", "Cupar", 56.32, -3.01, 50, 3, 2, "hills", {"steel": 1}, [("Cupar", 1), ("St Andrews", 56.34, -2.80, 1), ("Kirkcaldy", 56.11, -3.16, 1)], "SCO"),
    ("North Inverness-shire", "Inverness", 57.48, -4.22, 20, 4, 1, "hills", {"oil": 3}, [("Inverness", 2)], "SCO"),
    ("South Inverness-shire", "Fort William", 56.82, -5.11, 20, 4, 1, "hills", {"oil": 2}, [("Fort William", 1)], "SCO"),
    ("Kincardineshire", "Stonehaven", 56.96, -2.21, 20, 2, 1, "hills", {}, [("Stonehaven", 1)], "SCO"),
    ("Kinross-shire", "Kinross", 56.20, -3.42, 5, 2, 1, "hills", {}, [("Kinross", 1)], "SCO"),
    ("Kirkcudbrightshire", "Kirkcudbright", 54.84, -4.05, 20, 3, 1, "hills", {}, [("Kirkcudbright", 1)], "SCO"),
    ("Lanarkshire", "Lanark", 55.67, -3.78, 60, 4, 2, "hills", {"steel": 2}, [("Lanark", 1), ("Glasgow", 55.86, -4.25, 3)], "SCO"),
    ("Linlithgowshire", "Linlithgow", 55.98, -3.61, 15, 2, 2, "hills", {}, [("Linlithgow", 1)], "SCO"),
    ("Haddingtonshire", "Haddington", 55.96, -2.78, 25, 2, 2, "plains", {}, [("Haddington", 1), ("Dunbar", 56.00, -2.52, 1)], "SCO"),
    ("Nairnshire", "Nairn", 57.59, -3.87, 5, 2, 1, "hills", {}, [("Nairn", 1)], "SCO"),
    ("Orkney", "Kirkwall", 58.98, -2.96, 8, 2, 1, "hills", {}, [("Kirkwall", 1)], "SCO"),
    ("Peeblesshire", "Peebles", 55.65, -3.19, 8, 2, 1, "hills", {}, [("Peebles", 1)], "SCO"),
    ("Perthshire", "Perth", 56.40, -3.44, 45, 4, 2, "hills", {"steel": 1}, [("Perth", 2)], "SCO"),
    ("Renfrewshire", "Renfrew", 55.88, -4.39, 25, 2, 2, "hills", {}, [("Renfrew", 2), ("Paisley", 55.85, -4.42, 1)], "SCO"),
    ("Ross-shire", "Dingwall", 57.60, -4.43, 25, 3, 1, "hills", {"oil": 2}, [("Dingwall", 1), ("Stornoway", 58.21, -6.39, 1)], "SCO"),
    ("Roxburghshire", "Jedburgh", 55.48, -2.55, 25, 3, 1, "hills", {}, [("Jedburgh", 1)], "SCO"),
    ("Selkirkshire", "Selkirk", 55.55, -2.84, 6, 2, 1, "hills", {}, [("Selkirk", 1)], "SCO"),
    ("Stirlingshire", "Stirling", 56.12, -3.94, 20, 3, 2, "hills", {}, [("Stirling", 3)], "SCO"),
    ("Sutherland", "Dornoch", 57.88, -4.03, 15, 3, 1, "hills", {"oil": 1}, [("Dornoch", 1)], "SCO"),
    ("Wigtownshire", "Wigtown", 54.87, -4.44, 15, 3, 1, "hills", {}, [("Wigtown", 1)], "SCO"),
    ("Shetland", "Lerwick", 60.15, -1.15, 6, 2, 1, "hills", {}, [("Lerwick", 1)], "SCO"),
]

IRELAND = [
    ("County Antrim", "Carrickfergus", 54.71, -5.81, 60, 4, 2, "hills", {}, [("Carrickfergus", 3), ("Belfast", 54.60, -5.93, 2)], "ULS"),
    ("County Armagh", "Armagh", 54.35, -6.65, 35, 3, 1, "hills", {}, [("Armagh", 2)], "IRE"),
    ("County Carlow", "Carlow", 52.84, -6.93, 20, 2, 2, "plains", {}, [("Carlow", 1)], "IRE"),
    ("County Cavan", "Cavan", 53.99, -7.36, 45, 3, 1, "hills", {}, [("Cavan", 1)], "IRE"),
    ("County Clare", "Ennis", 52.84, -8.98, 40, 4, 1, "hills", {}, [("Ennis", 1)], "IRE"),
    ("County Cork", "Cork", 51.90, -8.47, 180, 6, 2, "hills", {}, [("Cork", 4), ("Kinsale", 51.71, -8.53, 2), ("Youghal", 51.95, -7.85, 1)], "IRE"),
    ("County Donegal", "Donegal", 54.65, -8.11, 45, 4, 1, "hills", {"oil": 2}, [("Donegal", 1)], "IRE"),
    ("County Down", "Downpatrick", 54.33, -5.72, 50, 4, 2, "plains", {}, [("Downpatrick", 2), ("Newry", 54.18, -6.34, 1)], "ULS"),
    ("County Dublin", "Dublin", 53.35, -6.26, 70, 3, 3, "plains", {}, [("Dublin", 5), ("Drogheda", 53.72, -6.35, 2)], "IRL"),
    ("County Fermanagh", "Enniskillen", 54.34, -7.63, 25, 3, 1, "hills", {}, [("Enniskillen", 2)], "IRE"),
    ("County Galway", "Galway", 53.27, -9.05, 100, 5, 1, "hills", {"oil": 2}, [("Galway", 3), ("Athenry", 53.30, -8.75, 1)], "IRE"),
    ("County Kerry", "Tralee", 52.27, -9.70, 60, 5, 1, "hills", {}, [("Tralee", 1)], "IRE"),
    ("County Kildare", "Naas", 53.22, -6.66, 30, 3, 2, "plains", {}, [("Naas", 1)], "IRL"),
    ("County Kilkenny", "Kilkenny", 52.65, -7.25, 50, 4, 2, "plains", {}, [("Kilkenny", 4)], "IRE"),
    ("King's County", "Philipstown", 53.27, -7.49, 35, 3, 1, "hills", {}, [("Philipstown", 1)], "IRE"),
    ("County Leitrim", "Carrick-on-Shannon", 53.95, -8.09, 25, 3, 1, "hills", {}, [("Carrick-on-Shannon", 1)], "IRE"),
    ("County Limerick", "Limerick", 52.66, -8.63, 70, 4, 2, "plains", {}, [("Limerick", 3)], "IRE"),
    ("County Longford", "Longford", 53.73, -7.80, 25, 2, 1, "plains", {}, [("Longford", 1)], "IRE"),
    ("County Louth", "Dundalk", 54.00, -6.41, 30, 2, 2, "plains", {}, [("Dundalk", 2)], "IRL"),
    ("County Mayo", "Castlebar", 53.86, -9.30, 80, 5, 1, "hills", {"oil": 2}, [("Castlebar", 1)], "IRE"),
    ("County Meath", "Trim", 53.55, -6.79, 45, 3, 2, "plains", {}, [("Trim", 2)], "IRL"),
    ("County Monaghan", "Monaghan", 54.25, -6.97, 35, 3, 1, "hills", {}, [("Monaghan", 1)], "IRE"),
    ("Queen's County", "Maryborough", 53.03, -7.30, 35, 3, 1, "hills", {}, [("Maryborough", 1)], "IRE"),
    ("County Roscommon", "Roscommon", 53.63, -8.19, 45, 4, 1, "plains", {}, [("Roscommon", 1)], "IRE"),
    ("County Sligo", "Sligo", 54.27, -8.47, 30, 3, 1, "hills", {}, [("Sligo", 2)], "IRE"),
    ("County Tipperary", "Cashel", 52.52, -7.89, 100, 6, 2, "plains", {}, [("Cashel", 2), ("Clonmel", 52.36, -7.70, 2)], "IRE"),
    ("County Tyrone", "Dungannon", 54.51, -6.77, 45, 4, 1, "hills", {}, [("Dungannon", 2)], "IRE"),
    ("County Waterford", "Waterford", 52.26, -7.11, 40, 3, 2, "plains", {}, [("Waterford", 3)], "IRE"),
    ("County Westmeath", "Mullingar", 53.53, -7.34, 30, 3, 1, "plains", {}, [("Mullingar", 1), ("Athlone", 53.42, -7.94, 2)], "IRE"),
    ("County Wexford", "Wexford", 52.34, -6.46, 55, 4, 2, "plains", {}, [("Wexford", 3)], "IRE"),
    ("County Wicklow", "Wicklow", 52.98, -6.05, 30, 3, 1, "hills", {"chromium": 1}, [("Wicklow", 1)], "IRL"),
    ("County Londonderry", "Derry", 55.00, -7.31, 30, 3, 1, "hills", {}, [("Derry", 3)], "ULS"),
    # Not one of the 32 counties, but a separate lordship and a real strategic prize
    ("Isle of Man", "Douglas", 54.15, -4.48, 10, 2, 1, "hills", {}, [("Douglas", 1), ("Castletown", 54.07, -4.65, 1)], "ROY"),
]

REGIONS = [
    ("England: South East", "ENG"),
    ("England: South West", "ROY"),
    ("England: East Anglia", "ENG"),
    ("England: Midlands", "MIX"),
    ("England: North", "ROY"),
    ("Wales", "ROY"),
    ("Scotland: Lowlands", "SCO"),
    ("Scotland: Highlands", "SCO"),
    ("Ireland: Leinster", "MIX"),
    ("Ireland: Munster", "IRE"),
    ("Ireland: Connacht", "IRE"),
    ("Ireland: Ulster", "ULS"),
]

# Explicit region assignment per state name (strategic region grouping)
STATE_REGION = {
    "Bedfordshire": "England: South East", "Berkshire": "England: South East",
    "Buckinghamshire": "England: South East", "Hertfordshire": "England: South East",
    "Middlesex": "England: South East", "Surrey": "England: South East",
    "Kent": "England: South East", "Sussex": "England: South East",
    "Hampshire": "England: South East", "Oxfordshire": "England: South East",
    "Cornwall": "England: South West", "Devon": "England: South West",
    "Dorset": "England: South West", "Somerset": "England: South West",
    "Wiltshire": "England: South West", "Gloucestershire": "England: South West",
    "Cheshire": "England: North", "Cumberland": "England: North",
    "Durham": "England: North", "Lancashire": "England: North",
    "Northumberland": "England: North", "Westmorland": "England: North",
    "North Riding of Yorkshire": "England: North",
    "East Riding of Yorkshire": "England: North",
    "West Riding of Yorkshire": "England: North",
    "Cambridgeshire": "England: East Anglia", "Essex": "England: East Anglia",
    "Norfolk": "England: East Anglia", "Suffolk": "England: East Anglia",
    "Huntingdonshire": "England: East Anglia", "Lincolnshire": "England: East Anglia",
    "Bedfordshire ": "England: South East",
    "Derbyshire": "England: Midlands", "Herefordshire": "England: Midlands",
    "Leicestershire": "England: Midlands", "Northamptonshire": "England: Midlands",
    "Nottinghamshire": "England: Midlands", "Rutland": "England: Midlands",
    "Shropshire": "England: Midlands", "Staffordshire": "England: Midlands",
    "Warwickshire": "England: Midlands", "Worcestershire": "England: Midlands",
    "Monmouthshire": "Wales",
    "Anglesey": "Wales", "Brecknockshire": "Wales", "Cardiganshire": "Wales",
    "Carmarthenshire": "Wales", "Carnarvonshire": "Wales", "Denbighshire": "Wales",
    "Flintshire": "Wales", "Glamorganshire": "Wales", "Merionethshire": "Wales",
    "Montgomeryshire": "Wales", "Pembrokeshire": "Wales", "Radnorshire": "Wales",
    "Isle of Man": "England: North",
}

HIGHLAND_STATES = {
    "Argyllshire", "Banffshire", "Caithness", "North Inverness-shire",
    "South Inverness-shire", "Ross-shire", "Sutherland", "Aberdeenshire",
    "Perthshire", "Elginshire", "Nairnshire", "Kincardineshire",
}

for _name in [c[0] for c in SCOTLAND]:
    STATE_REGION.setdefault(_name, "Scotland: Highlands" if _name in HIGHLAND_STATES else "Scotland: Lowlands")

for _name in [c[0] for c in IRELAND]:
    if _name in STATE_REGION:
        continue
    if _name in ("County Antrim", "County Armagh", "County Down", "County Tyrone",
                 "County Fermanagh", "County Londonderry", "County Monaghan"):
        STATE_REGION.setdefault(_name, "Ireland: Ulster")
    elif _name in ("County Cork", "County Kerry", "County Limerick", "County Tipperary",
                   "County Waterford", "County Clare"):
        STATE_REGION.setdefault(_name, "Ireland: Munster")
    elif _name in ("County Galway", "County Mayo", "County Roscommon", "County Sligo",
                   "County Leitrim"):
        STATE_REGION.setdefault(_name, "Ireland: Connacht")
    else:
        STATE_REGION.setdefault(_name, "Ireland: Leinster")

ALL_COUNTIES = ENGLAND + WALES + SCOTLAND + IRELAND
