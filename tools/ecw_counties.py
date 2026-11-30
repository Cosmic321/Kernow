#!/usr/bin/env python3
"""
ECW 1642 - historic county dataset for the British Isles.

One entry per county as it existed in 1642:

    40 English counties   ( Monmouthshire counted as English, as it was legally )
    12 Welsh counties
    33 Scottish counties  ( Ross & Cromarty merged: Cromarty was a separate
                            sheriffdom but is carried as a province of Ross-shire,
                            which is the standard "33 counties" convention )
    32 Irish counties     ( including Londonderry / Coleraine )

`pop` is an estimated total population c.1642, `manpower` is derived from it in
build_map.py (see docs/STAGE1_MAP.md for the method and sources).

Province DSL:  "Name:terrain:victory_points", comma separated.
Terrain: plains | hills | forest | marsh | mountain
Victory points: 0 = none, otherwise HOI4 victory-point value (1-20).
"""

# ---------------------------------------------------------------------------
# Country tags used in stage 1 (fleshed out in stage 2)
ROY = "ROY"   # Royalist - Charles I at Oxford
PAR = "PAR"   # Parliamentarian - Long Parliament at Westminster
SCO = "SCO"   # Scottish Covenanters - Committee of Estates at Edinburgh
CFE = "CFE"   # Irish Confederate Catholics - Confederation of Kilkenny
ULS = "ULS"   # Protestant Ulster / Scots settler holdouts
ORM = "ORM"   # Royalist Lord Lieutenant (Ormond) and the Pale garrisons

CONTINENT = {"england": 1, "wales": 2, "scotland": 3, "ireland": 4}


def c(key, name, region, lon, lat, pop, owner, cat, infra, provinces,
      res=None, supplies=None, note=""):
    return dict(key=key, name=name, region=region, lon=lon, lat=lat, pop=pop,
                owner=owner, category=cat, infra=infra, provinces=provinces,
                res=res or {}, supplies=supplies, note=note)


COUNTIES = [
    # ---------------------------------------------------------------- ENGLAND
    c("bedfordshire", "Bedfordshire", "england", -0.45, 52.05, 60000, PAR, "town", 2,
      "Bedford:plains:3, Ampthill:hills:1, Biggleswade:plains:0, Leighton Buzzard:plains:0"),
    c("berkshire", "Berkshire", "england", -0.95, 51.45, 70000, PAR, "town", 2,
      "Reading:plains:3, Windsor:plains:2, Abingdon:plains:1, Newbury:plains:1"),
    c("buckinghamshire", "Buckinghamshire", "england", -0.75, 51.75, 90000, PAR, "small", 2,
      "Aylesbury:plains:2, Buckingham:plains:1, High Wycombe:hills:1, Marlow:plains:0"),
    c("cambridgeshire", "Cambridgeshire", "england", 0.10, 52.30, 85000, PAR, "small", 2,
      "Cambridge:plains:3, Ely:marsh:2, Royston:plains:1, Wisbech:marsh:1"),
    c("cheshire", "Cheshire", "england", -2.55, 53.20, 100000, ROY, "town", 2,
      "Chester:plains:4, Nantwich:plains:1, Macclesfield:hills:1, Northwich:plains:0",
      res={"steel": 2}),
    c("cornwall", "Cornwall", "england", -4.65, 50.40, 100000, ROY, "small", 1,
      "Truro:hills:2, Launceston:hills:1, Penzance:hills:1, Bodmin:hills:1, Falmouth:hills:0",
      res={"tungsten": 4, "aluminium": 1}),
    c("cumberland", "Cumberland", "england", -3.05, 54.70, 55000, ROY, "small", 1,
      "Carlisle:plains:3, Penrith:hills:1, Cockermouth:hills:1, Ravenglass:hills:0",
      res={"steel": 2, "aluminium": 1}),
    c("derbyshire", "Derbyshire", "england", -1.50, 53.15, 90000, ROY, "small", 1,
      "Derby:plains:3, Chesterfield:hills:1, Ashbourne:hills:0, Bakewell:hills:0",
      res={"steel": 3}),
    c("devon", "Devon", "england", -3.75, 50.75, 220000, ROY, "town", 2,
      "Exeter:plains:5, Plymouth:plains:4, Barnstaple:plains:1, Totnes:plains:1, Tiverton:plains:1",
      res={"tungsten": 2}),
    c("dorset", "Dorset", "england", -2.40, 50.80, 85000, ROY, "small", 1,
      "Dorchester:plains:2, Poole:plains:2, Sherborne:plains:1, Bridport:plains:0"),
    c("durham", "County Durham", "england", -1.80, 54.70, 60000, ROY, "small", 1,
      "Durham:plains:3, Sunderland:plains:2, Gateshead:plains:2, Barnard Castle:hills:1",
      res={"steel": 1}),
    c("essex", "Essex", "england", 0.55, 51.80, 130000, PAR, "town", 2,
      "Colchester:plains:3, Chelmsford:plains:2, Harwich:plains:1, Saffron Walden:plains:0"),
    c("gloucestershire", "Gloucestershire", "england", -2.25, 51.80, 140000, ROY, "city", 2,
      "Gloucester:plains:4, Bristol:plains:8, Cirencester:plains:2, Tewkesbury:plains:1",
      res={"steel": 3}),
    c("hampshire", "Hampshire", "england", -1.30, 51.05, 130000, PAR, "town", 2,
      "Winchester:plains:3, Southampton:plains:4, Portsmouth:plains:4, Basingstoke:plains:1, Newport (Wight):plains:1"),
    c("herefordshire", "Herefordshire", "england", -2.75, 52.05, 60000, ROY, "small", 1,
      "Hereford:plains:3, Leominster:plains:1, Ledbury:plains:0"),
    c("hertfordshire", "Hertfordshire", "england", -0.25, 51.80, 80000, PAR, "small", 2,
      "Hertford:plains:2, St Albans:plains:2, Hitchin:plains:1, Barnet:plains:0"),
    c("huntingdonshire", "Huntingdonshire", "england", -0.25, 52.40, 35000, PAR, "small", 1,
      "Huntingdon:plains:2, St Neots:plains:1, Ramsey:marsh:0"),
    c("kent", "Kent", "england", 0.75, 51.25, 190000, PAR, "city", 3,
      "Canterbury:plains:4, Maidstone:plains:3, Dover:plains:3, Rochester:plains:2, Deal:plains:1",
      res={"steel": 1}),
    c("lancashire", "Lancashire", "england", -2.50, 53.60, 150000, ROY, "town", 2,
      "Lancaster:plains:3, Manchester:plains:3, Liverpool:plains:2, Preston:plains:2, Wigan:plains:1"),
    c("leicestershire", "Leicestershire", "england", -1.15, 52.65, 90000, PAR, "small", 2,
      "Leicester:plains:3, Loughborough:plains:1, Market Harborough:plains:0"),
    c("lincolnshire", "Lincolnshire", "england", -0.35, 53.10, 170000, PAR, "town", 2,
      "Lincoln:plains:4, Boston:marsh:2, Stamford:plains:1, Grantham:plains:1, Louth:plains:0, Grimsby:marsh:1"),
    c("middlesex", "Middlesex", "england", -0.30, 51.55, 300000, PAR, "large_city", 3,
      "London:plains:20, Westminster:plains:8, Brentford:plains:1, Harrow:plains:0"),
    c("monmouthshire", "Monmouthshire", "england", -2.85, 51.70, 40000, ROY, "small", 1,
      "Monmouth:hills:2, Newport:plains:2, Chepstow:hills:1", res={"steel": 2}),
    c("norfolk", "Norfolk", "england", 1.00, 52.65, 170000, PAR, "city", 2,
      "Norwich:plains:6, Great Yarmouth:plains:2, King's Lynn:marsh:2, Thetford:plains:1"),
    c("northamptonshire", "Northamptonshire", "england", -0.85, 52.25, 100000, PAR, "town", 2,
      "Northampton:plains:3, Peterborough:plains:2, Daventry:plains:1, Oundle:plains:0"),
    c("northumberland", "Northumberland", "england", -2.10, 55.20, 50000, ROY, "small", 1,
      "Newcastle:plains:5, Berwick-upon-Tweed:plains:3, Alnwick:plains:2, Hexham:hills:1",
      res={"steel": 1}),
    c("nottinghamshire", "Nottinghamshire", "england", -1.00, 53.15, 70000, ROY, "small", 1,
      "Nottingham:plains:3, Newark:plains:2, Worksop:hills:0"),
    c("oxfordshire", "Oxfordshire", "england", -1.30, 51.80, 85000, ROY, "city", 2,
      "Oxford:plains:10, Banbury:plains:1, Woodstock:plains:1, Henley:plains:0"),
    c("rutland", "Rutland", "england", -0.65, 52.65, 18000, PAR, "small", 1,
      "Oakham:hills:1, Uppingham:hills:0"),
    c("shropshire", "Shropshire", "england", -2.70, 52.65, 85000, ROY, "small", 1,
      "Shrewsbury:plains:3, Ludlow:hills:2, Bridgnorth:hills:1, Newport (Shropshire):plains:0",
      res={"steel": 1}),
    c("somerset", "Somerset", "england", -3.20, 51.10, 180000, ROY, "town", 2,
      "Taunton:plains:2, Bath:plains:3, Wells:plains:2, Bridgwater:marsh:1, Glastonbury:marsh:1"),
    c("staffordshire", "Staffordshire", "england", -2.10, 52.85, 100000, ROY, "small", 1,
      "Stafford:plains:2, Lichfield:plains:2, Wolverhampton:plains:1, Tamworth:plains:1",
      res={"steel": 3}),
    c("suffolk", "Suffolk", "england", 1.00, 52.25, 145000, PAR, "town", 2,
      "Ipswich:plains:3, Bury St Edmunds:plains:2, Lowestoft:plains:1, Sudbury:plains:1"),
    c("surrey", "Surrey", "england", -0.45, 51.30, 130000, PAR, "town", 2,
      "Southwark:plains:4, Guildford:plains:2, Kingston:plains:2, Croydon:plains:1"),
    c("sussex", "Sussex", "england", 0.00, 50.95, 115000, PAR, "small", 2,
      "Chichester:plains:3, Lewes:plains:2, Hastings:plains:2, Rye:plains:1, Horsham:plains:0"),
    c("warwickshire", "Warwickshire", "england", -1.55, 52.30, 90000, PAR, "town", 2,
      "Warwick:plains:3, Coventry:plains:4, Birmingham:plains:1, Stratford:plains:1"),
    c("westmorland", "Westmorland", "england", -2.60, 54.45, 30000, ROY, "small", 1,
      "Kendal:hills:2, Appleby:hills:1"),
    c("wiltshire", "Wiltshire", "england", -1.95, 51.35, 145000, ROY, "town", 2,
      "Salisbury:plains:3, Devizes:plains:2, Marlborough:plains:1, Swindon:plains:0"),
    c("worcestershire", "Worcestershire", "england", -2.15, 52.20, 80000, ROY, "small", 2,
      "Worcester:plains:3, Kidderminster:plains:1, Evesham:plains:1"),
    c("yorkshire", "Yorkshire", "england", -1.30, 54.05, 450000, ROY, "city", 2,
      "York:plains:10, Hull:plains:5, Leeds:plains:2, Sheffield:hills:2, Scarborough:plains:2, Ripon:hills:1, Richmond:hills:1, Skipton:hills:0",
      res={"steel": 4}),

    # ------------------------------------------------------------------ WALES
    c("anglesey", "Anglesey", "wales", -4.35, 53.30, 15000, ROY, "small", 1,
      "Beaumaris:plains:1, Holyhead:plains:1", res={"aluminium": 2}),
    c("brecknockshire", "Brecknockshire", "wales", -3.45, 51.95, 22000, ROY, "small", 1,
      "Brecon:hills:2, Builth:hills:0"),
    c("caernarvonshire", "Caernarvonshire", "wales", -4.15, 53.10, 22000, ROY, "small", 1,
      "Caernarvon:hills:2, Bangor:hills:1, Pwllheli:hills:0"),
    c("cardiganshire", "Cardiganshire", "wales", -4.05, 52.25, 19000, ROY, "small", 1,
      "Cardigan:hills:1, Aberystwyth:hills:1", res={"aluminium": 1}),
    c("carmarthenshire", "Carmarthenshire", "wales", -4.15, 51.85, 28000, ROY, "small", 1,
      "Carmarthen:plains:2, Llanelli:plains:1"),
    c("denbighshire", "Denbighshire", "wales", -3.35, 53.05, 26000, ROY, "small", 1,
      "Denbigh:hills:2, Wrexham:hills:2"),
    c("flintshire", "Flintshire", "wales", -3.20, 53.15, 14000, ROY, "small", 1,
      "Flint:plains:1, Holywell:plains:1", res={"steel": 1}),
    c("glamorgan", "Glamorgan", "wales", -3.55, 51.60, 33000, ROY, "small", 1,
      "Cardiff:plains:3, Swansea:plains:2, Cowbridge:plains:1", res={"steel": 2}),
    c("merionethshire", "Merionethshire", "wales", -3.75, 52.75, 12000, ROY, "pastoral", 1,
      "Harlech:mountain:1, Dolgellau:mountain:0"),
    c("montgomeryshire", "Montgomeryshire", "wales", -3.35, 52.55, 19000, ROY, "small", 1,
      "Montgomery:hills:2, Welshpool:hills:1"),
    c("pembrokeshire", "Pembrokeshire", "wales", -4.85, 51.80, 27000, ROY, "small", 1,
      "Pembroke:plains:3, Haverfordwest:plains:2, Tenby:plains:1"),
    c("radnorshire", "Radnorshire", "wales", -3.20, 52.25, 11000, ROY, "pastoral", 1,
      "Presteigne:hills:1, New Radnor:hills:0"),

    # --------------------------------------------------------------- SCOTLAND
    c("aberdeenshire", "Aberdeenshire", "scotland", -2.40, 57.25, 70000, SCO, "town", 1,
      "Aberdeen:hills:5, Fraserburgh:hills:1, Peterhead:hills:1, Inverurie:hills:0"),
    c("angus", "Angus", "scotland", -2.90, 56.65, 55000, SCO, "town", 1,
      "Dundee:hills:5, Montrose:hills:2, Forfar:hills:1"),
    c("argyllshire", "Argyllshire", "scotland", -5.55, 56.25, 35000, SCO, "pastoral", 1,
      "Inveraray:mountain:2, Campbeltown:mountain:1, Oban:mountain:1"),
    c("ayrshire", "Ayrshire", "scotland", -4.55, 55.50, 55000, SCO, "small", 1,
      "Ayr:plains:3, Irvine:plains:1, Kilmarnock:plains:1"),
    c("banffshire", "Banffshire", "scotland", -3.00, 57.55, 25000, SCO, "pastoral", 1,
      "Banff:hills:1, Keith:hills:1"),
    c("berwickshire", "Berwickshire", "scotland", -2.35, 55.75, 25000, SCO, "small", 1,
      "Duns:plains:1, Eyemouth:plains:1"),
    c("buteshire", "Buteshire", "scotland", -5.05, 55.75, 8000, SCO, "small_island", 1,
      "Rothesay:hills:1"),
    c("caithness", "Caithness", "scotland", -3.45, 58.45, 15000, SCO, "pastoral", 1,
      "Wick:hills:1, Thurso:hills:0"),
    c("clackmannanshire", "Clackmannanshire", "scotland", -3.75, 56.10, 8000, SCO, "small", 1,
      "Alloa:plains:1"),
    c("dumbartonshire", "Dunbartonshire", "scotland", -4.55, 55.95, 18000, SCO, "small", 1,
      "Dumbarton:plains:2, Helensburgh:plains:0"),
    c("dumfriesshire", "Dumfriesshire", "scotland", -3.45, 55.15, 35000, SCO, "small", 1,
      "Dumfries:plains:3, Annan:plains:1, Sanquhar:hills:0"),
    c("edinburghshire", "Edinburghshire", "scotland", -3.15, 55.85, 70000, SCO, "city", 2,
      "Edinburgh:plains:10, Leith:plains:2, Dalkeith:plains:1"),
    c("elginshire", "Elginshire", "scotland", -3.25, 57.55, 25000, SCO, "small", 1,
      "Elgin:hills:2, Forres:hills:1"),
    c("fifeshire", "Fifeshire", "scotland", -3.15, 56.25, 60000, SCO, "town", 1,
      "St Andrews:plains:3, Kirkcaldy:plains:2, Dunfermline:plains:2, Cupar:plains:1"),
    c("haddingtonshire", "Haddingtonshire", "scotland", -2.70, 55.95, 30000, SCO, "small", 1,
      "Haddington:plains:2, Dunbar:plains:2"),
    c("inverness-shire", "Inverness-shire", "scotland", -4.60, 57.30, 45000, SCO, "pastoral", 1,
      "Inverness:mountain:3, Fort William:mountain:1, Kingussie:mountain:0, Portree:mountain:1"),
    c("kincardineshire", "Kincardineshire", "scotland", -2.45, 56.95, 22000, SCO, "small", 1,
      "Stonehaven:hills:1, Banchory:hills:0"),
    c("kinross-shire", "Kinross-shire", "scotland", -3.45, 56.20, 6000, SCO, "pastoral", 1,
      "Kinross:plains:1"),
    c("kirkcudbrightshire", "Kirkcudbrightshire", "scotland", -4.05, 54.90, 25000, SCO, "pastoral", 1,
      "Kirkcudbright:plains:1, Castle Douglas:plains:0"),
    c("lanarkshire", "Lanarkshire", "scotland", -3.85, 55.60, 75000, SCO, "town", 1,
      "Glasgow:plains:5, Lanark:plains:1, Hamilton:plains:1", res={"steel": 2}),
    c("linlithgowshire", "Linlithgowshire", "scotland", -3.60, 55.95, 22000, SCO, "small", 1,
      "Linlithgow:plains:1, Bo'ness:plains:1"),
    c("nairnshire", "Nairnshire", "scotland", -3.75, 57.55, 8000, SCO, "pastoral", 1,
      "Nairn:hills:1"),
    c("orkney", "Orkney", "scotland", -3.00, 59.00, 14000, SCO, "small_island", 1,
      "Kirkwall:hills:1, Stromness:hills:0"),
    c("peeblesshire", "Peeblesshire", "scotland", -3.25, 55.65, 12000, SCO, "pastoral", 1,
      "Peebles:hills:1"),
    c("perthshire", "Perthshire", "scotland", -4.00, 56.55, 60000, SCO, "town", 1,
      "Perth:plains:4, Dunblane:plains:1, Crieff:hills:1, Blair Atholl:mountain:0"),
    c("renfrewshire", "Renfrewshire", "scotland", -4.60, 55.85, 25000, SCO, "small", 1,
      "Paisley:plains:3, Renfrew:plains:1, Greenock:plains:1"),
    c("ross-shire", "Ross-shire", "scotland", -4.65, 57.75, 30000, SCO, "pastoral", 1,
      "Dingwall:hills:2, Cromarty:hills:1, Stornoway:hills:1"),
    c("roxburghshire", "Roxburghshire", "scotland", -2.75, 55.45, 30000, SCO, "small", 1,
      "Jedburgh:hills:2, Hawick:hills:1, Kelso:hills:1"),
    c("selkirkshire", "Selkirkshire", "scotland", -3.00, 55.50, 10000, SCO, "pastoral", 1,
      "Selkirk:hills:1"),
    c("stirlingshire", "Stirlingshire", "scotland", -4.10, 56.05, 25000, SCO, "small", 1,
      "Stirling:plains:4, Falkirk:plains:1"),
    c("sutherland", "Sutherland", "scotland", -4.35, 58.25, 15000, SCO, "pastoral", 1,
      "Dornoch:mountain:1, Golspie:mountain:0"),
    c("wigtownshire", "Wigtownshire", "scotland", -4.55, 54.85, 22000, SCO, "pastoral", 1,
      "Wigtown:plains:1, Stranraer:plains:1"),
    c("shetland", "Shetland", "scotland", -1.20, 60.35, 12000, SCO, "small_island", 1,
      "Lerwick:hills:1, Scalloway:hills:0"),

    # ---------------------------------------------------------------- IRELAND
    c("antrim", "County Antrim", "ireland", -6.10, 54.85, 80000, ULS, "town", 1,
      "Carrickfergus:plains:3, Belfast:plains:3, Lisburn:plains:1, Ballymena:plains:1"),
    c("armagh", "County Armagh", "ireland", -6.45, 54.40, 40000, ULS, "small", 1,
      "Armagh:plains:3, Lurgan:plains:1"),
    c("carlow", "County Carlow", "ireland", -6.85, 52.75, 25000, CFE, "small", 1,
      "Carlow:plains:2, Leighlinbridge:plains:0"),
    c("cavan", "County Cavan", "ireland", -7.35, 53.95, 50000, CFE, "small", 1,
      "Cavan:plains:2, Belturbet:marsh:1"),
    c("clare", "County Clare", "ireland", -9.00, 52.90, 40000, CFE, "small", 1,
      "Ennis:plains:2, Kilrush:plains:1"),
    c("cork", "County Cork", "ireland", -8.60, 51.95, 150000, CFE, "city", 1,
      "Cork:plains:5, Youghal:plains:2, Kinsale:plains:2, Bandon:plains:2, Mallow:plains:1"),
    c("donegal", "County Donegal", "ireland", -8.00, 54.85, 50000, CFE, "small", 1,
      "Donegal:hills:2, Letterkenny:hills:2, Ballyshannon:hills:1"),
    c("down", "County Down", "ireland", -5.95, 54.35, 55000, ULS, "small", 1,
      "Downpatrick:plains:2, Newry:plains:2, Newtownards:plains:1"),
    c("dublin", "County Dublin", "ireland", -6.25, 53.35, 75000, ORM, "city", 2,
      "Dublin:plains:10, Swords:plains:1, Rathfarnham:plains:1"),
    c("fermanagh", "County Fermanagh", "ireland", -7.60, 54.35, 28000, ULS, "small", 1,
      "Enniskillen:marsh:2, Lisnaskea:marsh:0"),
    c("galway", "County Galway", "ireland", -8.65, 53.35, 60000, CFE, "small", 1,
      "Galway:plains:4, Tuam:plains:1, Ballinasloe:marsh:1, Clifden:mountain:1"),
    c("kerry", "County Kerry", "ireland", -9.60, 52.20, 55000, CFE, "small", 1,
      "Tralee:plains:2, Dingle:plains:1, Killarney:mountain:1, Listowel:plains:1"),
    c("kildare", "County Kildare", "ireland", -6.85, 53.20, 45000, ORM, "small", 1,
      "Naas:plains:2, Maynooth:plains:1, Athy:marsh:1"),
    c("kilkenny", "County Kilkenny", "ireland", -7.25, 52.60, 60000, CFE, "city", 1,
      "Kilkenny:plains:8, Callan:plains:1, Thomastown:plains:1"),
    c("kings-county", "King's County", "ireland", -7.65, 53.15, 45000, CFE, "small", 1,
      "Birr:plains:2, Tullamore:marsh:2"),
    c("leitrim", "County Leitrim", "ireland", -8.00, 54.10, 28000, CFE, "pastoral", 1,
      "Carrick-on-Shannon:hills:2, Manorhamilton:hills:1"),
    c("limerick", "County Limerick", "ireland", -8.65, 52.55, 70000, CFE, "city", 1,
      "Limerick:plains:5, Kilmallock:plains:1, Newcastle West:hills:1"),
    c("longford", "County Longford", "ireland", -7.75, 53.70, 32000, CFE, "small", 1,
      "Longford:marsh:2, Granard:marsh:1"),
    c("louth", "County Louth", "ireland", -6.50, 53.90, 40000, ORM, "small", 1,
      "Drogheda:plains:3, Dundalk:plains:3, Ardee:plains:1"),
    c("mayo", "County Mayo", "ireland", -9.20, 53.85, 60000, CFE, "pastoral", 1,
      "Castlebar:marsh:2, Westport:mountain:1, Ballina:marsh:1"),
    c("meath", "County Meath", "ireland", -6.70, 53.60, 55000, ORM, "small", 1,
      "Trim:plains:3, Navan:plains:2, Kells:plains:1"),
    c("monaghan", "County Monaghan", "ireland", -6.95, 54.25, 40000, CFE, "small", 1,
      "Monaghan:hills:2, Clones:hills:1"),
    c("queens-county", "Queen's County", "ireland", -7.35, 52.95, 45000, CFE, "small", 1,
      "Maryborough:plains:2, Portarlington:marsh:1"),
    c("roscommon", "County Roscommon", "ireland", -8.20, 53.65, 45000, CFE, "small", 1,
      "Roscommon:plains:2, Boyle:hills:1"),
    c("sligo", "County Sligo", "ireland", -8.50, 54.15, 32000, CFE, "small", 1,
      "Sligo:plains:3, Ballymote:hills:1"),
    c("tipperary", "County Tipperary", "ireland", -7.85, 52.55, 95000, CFE, "town", 1,
      "Clonmel:plains:3, Cashel:plains:2, Thurles:plains:2, Tipperary:plains:2"),
    c("tyrone", "County Tyrone", "ireland", -7.05, 54.55, 45000, CFE, "small", 1,
      "Dungannon:hills:2, Omagh:hills:2, Strabane:hills:1"),
    c("waterford", "County Waterford", "ireland", -7.60, 52.20, 55000, CFE, "small", 1,
      "Waterford:plains:4, Dungarvan:plains:2, Lismore:plains:1"),
    c("westmeath", "County Westmeath", "ireland", -7.55, 53.55, 45000, CFE, "small", 1,
      "Athlone:plains:3, Mullingar:marsh:2"),
    c("wexford", "County Wexford", "ireland", -6.55, 52.40, 55000, CFE, "small", 1,
      "Wexford:plains:3, Enniscorthy:plains:2, New Ross:plains:2"),
    c("wicklow", "County Wicklow", "ireland", -6.30, 52.95, 35000, ORM, "small", 1,
      "Wicklow:plains:2, Arklow:plains:1, Bray:plains:0"),
    c("londonderry", "County Londonderry", "ireland", -6.85, 54.95, 45000, ULS, "small", 1,
      "Derry:plains:5, Coleraine:plains:2, Limavady:plains:1"),
]

# Approximate county areas in km2 (statute county boundaries c.1642; island
# counties include their islands).  Used to size the county cells on the map so
# that Yorkshire is large and Rutland is small.
AREA_KM2 = {'bedfordshire': 1235, 'berkshire': 1877, 'buckinghamshire': 1940, 'cambridgeshire': 2034, 'cheshire': 2700, 'cornwall': 3563, 'cumberland': 3930, 'derbyshire': 2650, 'devon': 6711, 'dorset': 2650, 'durham': 2630, 'essex': 3900, 'gloucestershire': 3150, 'hampshire': 3770, 'herefordshire': 2200, 'hertfordshire': 1640, 'huntingdonshire': 950, 'kent': 3950, 'lancashire': 4800, 'leicestershire': 2100, 'lincolnshire': 6900, 'middlesex': 730, 'monmouthshire': 1400, 'norfolk': 5400, 'northamptonshire': 2600, 'northumberland': 5200, 'nottinghamshire': 2200, 'oxfordshire': 2000, 'rutland': 390, 'shropshire': 3400, 'somerset': 4250, 'staffordshire': 2900, 'suffolk': 3800, 'surrey': 1980, 'sussex': 3800, 'warwickshire': 2000, 'westmorland': 2030, 'wiltshire': 3500, 'worcestershire': 1900, 'yorkshire': 15000, 'anglesey': 720, 'brecknockshire': 1900, 'caernarvonshire': 1470, 'cardiganshire': 1800, 'carmarthenshire': 2400, 'denbighshire': 2500, 'flintshire': 660, 'glamorgan': 2100, 'merionethshire': 2000, 'montgomeryshire': 2100, 'pembrokeshire': 1600, 'radnorshire': 1200, 'aberdeenshire': 5100, 'angus': 2300, 'argyllshire': 8000, 'ayrshire': 2950, 'banffshire': 1700, 'berwickshire': 1030, 'buteshire': 570, 'caithness': 1800, 'clackmannanshire': 120, 'dumbartonshire': 700, 'dumfriesshire': 2700, 'edinburghshire': 900, 'elginshire': 1300, 'fifeshire': 2100, 'haddingtonshire': 700, 'inverness-shire': 11000, 'kincardineshire': 1000, 'kinross-shire': 200, 'kirkcudbrightshire': 2300, 'lanarkshire': 2300, 'linlithgowshire': 330, 'nairnshire': 520, 'orkney': 990, 'peeblesshire': 900, 'perthshire': 6900, 'renfrewshire': 800, 'ross-shire': 8000, 'roxburghshire': 1900, 'selkirkshire': 660, 'stirlingshire': 1100, 'sutherland': 5250, 'wigtownshire': 1500, 'shetland': 1470, 'antrim': 3050, 'armagh': 1250, 'carlow': 900, 'cavan': 1900, 'clare': 3400, 'cork': 7500, 'donegal': 4800, 'down': 2450, 'dublin': 920, 'fermanagh': 1850, 'galway': 6150, 'kerry': 4700, 'kildare': 1700, 'kilkenny': 2000, 'kings-county': 2000, 'leitrim': 1600, 'limerick': 2700, 'longford': 1100, 'louth': 820, 'mayo': 5600, 'meath': 2340, 'monaghan': 1300, 'queens-county': 1700, 'roscommon': 2500, 'sligo': 1800, 'tipperary': 4300, 'tyrone': 3150, 'waterford': 1850, 'westmeath': 1800, 'wexford': 2350, 'wicklow': 2000, 'londonderry': 2100}

for _c in COUNTIES:
    _c["area"] = AREA_KM2[_c["key"]]

# Counties whose state is split into sub-states, keyed by county key.
# Disabled by default so that the state count stays at 40/12/33/32 as specified;
# build_map.py --split-large enables it (Yorkshire -> ridings, etc.).
SPLIT_LARGE = {
    "yorkshire": [("North Riding", -1.20, 54.35), ("East Riding", -0.50, 53.90), ("West Riding", -1.75, 53.70)],
    "lincolnshire": [("Lindsey", -0.30, 53.40), ("Kesteven", -0.55, 52.95), ("Holland", -0.05, 52.90)],
    "inverness-shire": [("North", -4.30, 57.60), ("South", -5.00, 56.95)],
}

if __name__ == "__main__":
    from collections import Counter
    cnt = Counter(x["region"] for x in COUNTIES)
    print(cnt, "total", len(COUNTIES))
    print("population", sum(x["pop"] for x in COUNTIES))
    print("provinces", sum(len(x["provinces"].split(",")) for x in COUNTIES))
    dup = [k for k, v in Counter(x["key"] for x in COUNTIES).items() if v > 1]
    print("duplicate keys:", dup)
