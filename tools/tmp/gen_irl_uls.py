# -*- coding: utf-8 -*-
"""Generates the Royalist Ireland (IRL) and Ulster Protestant (ULS) focus trees,
their localisation and their event files."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

PP = "add_political_power = %d"
def eff(pp=0, mp=0, stab=0, war=0, xp=0, idea=None, eq=None, flag=None, ev=None, extra=""):
    out = []
    if pp: out.append(PP % pp)
    if mp: out.append("add_manpower = %d" % mp)
    if stab: out.append("add_stability = %s" % stab)
    if war: out.append("add_war_support = %s" % war)
    if xp: out.append("army_experience = %d" % xp)
    if idea: out.append("add_ideas = %s" % idea)
    if eq: out.append("add_equipment_to_stockpile = { type = %s amount = %d }" % eq)
    if flag: out.append("set_country_flag = %s" % flag)
    if ev: out.append("country_event = { id = %s days = 5 }" % ev)
    if extra: out.append(extra)
    return "\n".join(out)

TREES = {}

ROOTS = {
 "IRL": ("the_viceroys_commission", "The Viceroy's Commission",
         "The King's commission to his Lord Lieutenant: treat, levy and command in Ireland."),
 "ULS": ("the_province_of_ulster", "The Province of Ulster",
         "The Scots and English settlements of Ulster: a province with its own army, kirk and quarrels."),
}
HEADS = ("the_dublin_government", "the_leinster_army", "the_confederate_war", "the_kings_war",
         "the_laggan", "the_irish_war", "the_covenant_bond", "the_parliament_alliance")

# ============================== IRL =====================================
IRL = [
 ("the_dublin_government", "The Dublin Government", "The lords justices and the Dublin administration govern what remains of English Ireland.", 2, 2, [], [], None,
  eff(pp=40, stab=0.05)),
 ("the_protestant_interest", "The Protestant Interest", "The Protestant interest of Ireland: the church, the planters and the Dublin garrison.", 0, 4, ["the_dublin_government"], [], None,
  eff(pp=40, stab=0.05, flag="irl_protestant_interest")),
 ("the_ormond_peace", "The Ormond Peace", "Ormond offers the Confederates a peace in the King's name: religion by connivance, and an army for England.", 4, 4, ["the_dublin_government"], [], "1643.9.15",
  eff(pp=50, war=0.05, ev="kernow_irl.2")),
 ("the_kings_commission", "The King's Commission", "A commission under the great seal authorises Ormond to treat, levy and command in Ireland.", 2, 6, ["the_protestant_interest", "the_ormond_peace"], [], None,
  eff(pp=50, mp=4000, stab=0.05)),
 ("the_land_settlement", "The Land Settlement", "A settlement of Irish lands that keeps the planters' estates and quiets the Old English.", 0, 8, ["the_kings_commission"], ["the_plantation_restored"], None,
  eff(stab=0.08, pp=40)),
 ("the_court_at_dublin", "The Court at Dublin", "Dublin castle becomes a small court: viceregal dinners, commissions and rivalries.", 4, 8, ["the_kings_commission"], [], None,
  eff(pp=60, stab=0.03)),
 ("a_royalist_ireland", "A Royalist Ireland", "Ireland held for the King, its Confederate armies turned to his service.", 2, 10, ["the_land_settlement", "the_court_at_dublin"], [], "1649.1.1",
  eff(pp=80, mp=6000, war=0.05, ev="kernow_irl.7")),
 ("the_lords_of_the_pale", "The Lords of the Pale", "The Old English lords of the Pale come in to the King's government on terms.", 2, 12, ["a_royalist_ireland"], [], None,
  eff(mp=5000, stab=0.05)),
 ("the_leinster_army", "The Leinster Army", "The Dublin government's own regiments: English, Old English and Protestant.", 9, 2, [], [], None,
  eff(mp=5000, xp=15, idea="kernow_ormond_authority")),
 ("the_dublin_regiments", "The Dublin Regiments", "Four regiments of foot and two of horse, paid out of the Dublin treasury.", 7, 4, ["the_leinster_army"], [], None,
  eff(mp=4000, eq=("infantry_equipment", 3000))),
 ("the_garrisons", "The Garrisons", "Dublin, Drogheda, Dundalk, Trim and Athlone: the garrison line that holds the Pale.", 11, 4, ["the_leinster_army"], [], None,
  eff(stab=0.05, mp=3000)),
 ("the_field_army", "The Field Army", "A field army to meet the Confederates in the open, if the money can be found.", 9, 6, ["the_dublin_regiments", "the_garrisons"], [], None,
  eff(xp=20, mp=4000)),
 ("the_marches", "The Marches", "The border war of raids, creaghts and burning: the marches of Meath and Kildare.", 7, 8, ["the_field_army"], ["the_artillery_train"], None,
  eff(xp=15, war=0.03)),
 ("the_artillery_train", "The Artillery Train", "Guns landed at Dublin and hauled by oxen: the only siege train in Ireland.", 11, 8, ["the_field_army"], ["the_marches"], None,
  eff(eq=("artillery_equipment", 40), xp=10)),
 ("the_last_army", "The Last Army", "The last royalist field army in Ireland, and the last chance of holding the Pale.", 9, 10, ["the_marches", "the_artillery_train"], [], None,
  eff(mp=6000, xp=25)),
 ("the_kings_regiments", "The King's Irish Regiments", "Regiments of the Dublin army sent to England, where the King needs them more.", 9, 12, ["the_last_army"], [], "1644.1.1",
  eff(mp=5000, war=0.05, ev="kernow_irl.5")),
 ("the_confederate_war", "The War with the Confederates", "The war in Ireland is a war of garrisons, fords and cattle, fought by small armies.", 16, 2, [], [], None,
  eff(war=0.05, xp=15)),
 ("the_cessation", "The Cessation of 1643", "A cessation of arms for one year, and the Confederate armies free to go to the King.", 14, 4, ["the_confederate_war"], ["the_cessation_broken"], "1643.9.15",
  eff(pp=60, war=0.03, ev="kernow_irl.2")),
 ("the_cessation_broken", "The Cessation Broken", "The cessation collapses and the war in Ireland resumes in earnest.", 18, 4, ["the_confederate_war"], ["the_cessation"], None,
  eff(war=0.08, mp=5000)),
 ("the_garrison_war", "The Garrison War", "Small garrisons, short sieges and long raids across the middle of Ireland.", 14, 6, ["the_cessation"], [], None,
  eff(xp=15, stab=0.03)),
 ("the_ulster_war", "The Ulster War", "The Scottish army in Ulster and the Confederate Ulster army fight their own war in the north.", 18, 6, ["the_cessation_broken"], [], None,
  eff(mp=4000, war=0.03)),
 ("the_sea_ports", "The Sea Ports", "Dublin, Drogheda, Wexford and Cork: whoever holds the ports holds Ireland's supply.", 16, 8, ["the_garrison_war", "the_ulster_war"], [], None,
  eff(stab=0.05, eq=("infantry_equipment", 3000))),
 ("the_confederate_peace", "A Peace with the Confederation", "A peace with the Confederation on terms the nuncio will hate and the Old English will accept.", 16, 10, ["the_sea_ports"], [], "1648.1.1",
  eff(pp=70, stab=0.08, ev="kernow_irl.6")),
 ("the_second_ormond_peace", "The Second Ormond Peace", "In 1649 Ormond concludes a peace with the Confederates and unites Ireland for the King.", 16, 12, ["the_confederate_peace"], [], "1649.1.1",
  eff(mp=8000, war=0.08, ev="kernow_irl.8")),
 ("the_kings_war", "The King's War in England", "Ireland's war is decided in England: the King needs Irish regiments more than he needs Ireland.", 22, 2, [], [], None,
  eff(pp=40, war=0.03)),
 ("the_irish_regiments_to_england", "Irish Regiments for England", "Regiments shipped from Ireland to Chester, Bristol and Wales.", 20, 4, ["the_kings_war"], [], "1643.11.1",
  eff(mp=6000, ev="kernow_irl.3")),
 ("the_plantation_restored", "The Plantation Restored", "The plantations of Ulster confirmed and extended: land for soldiers and Adventurers.", 24, 4, ["the_kings_war"], ["the_land_settlement"], None,
  eff(stab=0.05, pp=40)),
 ("the_london_peace", "Peace with the Parliament", "A peace with the Parliament in London, on the terms of 1646: no king, no bishops, no Irish army.", 20, 6, ["the_irish_regiments_to_england"], ["the_second_war"], None,
  eff(pp=60, stab=0.08, flag="irl_london_peace")),
 ("the_second_war", "The Second War", "No peace with the Parliament: Ireland fights for the King to the end.", 24, 6, ["the_plantation_restored"], ["the_london_peace"], None,
  eff(war=0.08, mp=5000, flag="irl_second_war")),
 ("the_cromwell_danger", "The Cromwell Danger", "The New Model Army is coming, and Ireland must be united or be conquered.", 22, 8, ["the_london_peace", "the_second_war"], [], "1649.8.1",
  eff(mp=7000, war=0.05, ev="kernow_irl.9")),
 ("the_restoration", "The Restoration", "A king again in England, and Ireland's loyalists claim their reward.", 22, 10, ["the_cromwell_danger"], [], "1650.1.1",
  eff(pp=80, stab=0.05)),
 ("the_reward_of_loyalty", "The Reward of Loyalty", "The loyalists of Ireland claim their reward: office, land and the King's thanks.", 24, 12, ["the_restoration"], [], None,
  eff(pp=60, stab=0.05, mp=4000)),
 ("the_royalist_settlement", "The Royalist Settlement", "Ireland settled on royalist terms: church, land and a viceroy.", 22, 12, ["the_restoration", "a_royalist_ireland"], [], None,
  eff(pp=100, stab=0.10, ev="kernow_irl.10")),
]

# ============================== ULS =====================================
ULS = [
 ("the_laggan", "The Laggan", "The Scots settlements of east Donegal and Tyrone: the Laggan, and the men it can raise.", 2, 2, [], [], None,
  eff(mp=5000, idea="kernow_laggan_army")),
 ("the_londonderry_garrison", "The Londonderry Garrison", "The city and its garrison hold the Foyle against the Confederate Ulster army.", 0, 4, ["the_laggan"], [], None,
  eff(stab=0.05, mp=3000)),
 ("the_monro_army", "Monro's Army", "Major-General Monro's Scottish army lands at Carrickfergus to hold Ulster for the Covenant.", 4, 4, ["the_laggan"], ["the_laggan_army"], "1642.4.1",
  eff(mp=6000, xp=15, idea="kernow_army_of_the_covenant")),
 ("the_laggan_army", "The Laggan Army", "The settler regiments of the Laggan: horse, foot and dragoons, unpaid and unbeaten.", 2, 6, ["the_londonderry_garrison"], ["the_monro_army"], None,
  eff(mp=5000, xp=20, flag="uls_laggan_army")),
 ("the_settler_parliament", "The Settler Parliament", "A council of the Ulster settlers at Belfast and Derry claims the government of the province.", 0, 8, ["the_laggan_army"], [], None,
  eff(pp=60, stab=0.05)),
 ("the_presbyterian_ulster", "A Presbyterian Ulster", "Ulster to be a Presbyterian province, its kirk established and its lands secured.", 4, 8, ["the_laggan_army"], ["the_independent_question"], None,
  eff(stab=0.08, pp=40, flag="uls_presbyterian")),
 ("a_protestant_ulster", "A Protestant Ulster", "A Protestant Ulster, planted, fortified and armed against everything Irish and Catholic.", 2, 10, ["the_settler_parliament", "the_presbyterian_ulster"], [], None,
  eff(mp=6000, stab=0.05, ev="kernow_uls.7")),
 ("the_protestant_kingdom", "The Protestant Kingdom", "Ulster as the model of a Protestant kingdom in Ireland, with its own army and its own church.", 2, 12, ["a_protestant_ulster"], [], "1652.1.1",
  eff(pp=90, stab=0.10, ev="kernow_uls.9")),
 ("the_irish_war", "The Irish War", "The war against the Confederate Irish in Ulster: a war of massacre, famine and revenge.", 9, 2, [], [], None,
  eff(war=0.08, xp=15)),
 ("the_garrison_line", "The Garrison Line", "Carrickfergus, Belfast, Coleraine, Derry, Enniskillen: a chain of garrisons across the north.", 7, 4, ["the_irish_war"], [], None,
  eff(stab=0.05, mp=3000)),
 ("the_independent_question", "The Independent Question", "The Independents in England and the Scots in Ulster: whose church will Ulster have?", 11, 4, ["the_irish_war"], ["the_presbyterian_ulster"], None,
  eff(pp=50, stab=0.03, flag="uls_independents")),
 ("the_raids", "The Raids", "Raiding into Cavan, Monaghan and Armagh for cattle, corn and prisoners.", 9, 6, ["the_garrison_line", "the_independent_question"], [], None,
  eff(mp=4000, xp=10)),
 ("benburb", "Benburb", "Owen Roe O'Neill destroys Monro's army at Benburb and the north is open to him.", 7, 8, ["the_raids"], [], "1646.6.1",
  eff(war=0.05, mp=4000, ev="kernow_uls.4")),
 ("the_reconquest", "The Reconquest", "A new army raised in Scotland and England to reconquer Ulster.", 11, 8, ["the_raids"], [], "1647.1.1",
  eff(mp=6000, xp=15, ev="kernow_uls.5")),
 ("the_ulster_army", "The Ulster Army", "The settler and Scottish regiments united under one command in the north.", 9, 10, ["benburb", "the_reconquest"], [], None,
  eff(mp=7000, xp=20, idea="kernow_laggan_army")),
 ("the_scots_break", "The Scots Break", "Monro's army broken and the Scottish interest in Ulster thrown back on the settlers.", 9, 12, ["the_ulster_army"], [], None,
  eff(war=0.05, pp=60, ev="kernow_uls.6")),
 ("the_covenant_bond", "The Covenant Bond", "Ulster's Scots swear the Covenant and bind the province to the Scottish kirk.", 16, 2, [], [], None,
  eff(stab=0.05, pp=40, idea="kernow_covenant_bond")),
 ("the_kirk", "The Kirk in Ulster", "Presbyteries, sessions and ministers: the kirk is the government of the Scots in Ulster.", 14, 4, ["the_covenant_bond"], [], None,
  eff(stab=0.08, pp=40, idea="kernow_kirk_authority")),
 ("the_scots_levies", "The Scots Levies", "Levies from Ayrshire, Renfrew and Galloway shipped to Ulster for the Covenant.", 18, 4, ["the_covenant_bond"], [], None,
  eff(mp=6000, xp=10)),
 ("the_general_assembly", "The General Assembly", "Ulster's kirk sends commissioners to the General Assembly in Edinburgh.", 16, 6, ["the_kirk", "the_scots_levies"], [], None,
  eff(pp=60, stab=0.05)),
 ("the_kirk_party", "The Kirk Party", "The radical kirk party of the west of Scotland, and Ulster's ministers with them.", 14, 8, ["the_general_assembly"], ["the_english_alliance"], None,
  eff(stab=0.05, pp=50, flag="uls_kirk_party")),
 ("the_english_alliance", "The English Alliance", "Ulster's future lies with the English Parliament, not with the Scottish kirk.", 18, 8, ["the_general_assembly"], ["the_kirk_party"], None,
  eff(mp=5000, pp=50, flag="uls_english_alliance")),
 ("the_scots_break_off", "The Scots Break Off", "The Scots and the English fall out, and Ulster must choose its friends again.", 16, 10, ["the_kirk_party", "the_english_alliance"], [], "1647.6.1",
  eff(pp=60, stab=0.05, ev="kernow_uls.8")),
 ("a_covenanted_ulster", "A Covenanted Ulster", "Ulster a covenanted province, its kirk established and its lands its own.", 16, 12, ["the_scots_break_off"], [], "1648.1.1",
  eff(pp=90, stab=0.10, mp=5000)),
 ("the_parliament_alliance", "The Parliament Alliance", "Ulster's Scots and settlers take the Parliament's pay and its terms.", 22, 2, [], [], None,
  eff(pp=40, war=0.03)),
 ("the_supply_from_england", "Supply from England", "Money, powder and clothes from the Parliament's Committee at Derby House.", 20, 4, ["the_parliament_alliance"], [], None,
  eff(eq=("infantry_equipment", 4000), mp=3000)),
 ("the_adventurers", "The Adventurers", "The Adventurers of 1642 who paid for the Irish war want their land in Ulster.", 24, 4, ["the_parliament_alliance"], [], None,
  eff(pp=50, stab=0.03)),
 ("the_new_model", "The New Model in Ulster", "The New Model Army's regiments in Ireland, and the order they bring.", 22, 6, ["the_supply_from_england", "the_adventurers"], [], "1649.6.1",
  eff(xp=25, mp=5000, ev="kernow_uls.10")),
 ("the_settlement_1652", "The Settlement of 1652", "The Cromwellian settlement: land for the army, and Ulster remade.", 20, 8, ["the_new_model"], ["the_plantation"], None,
  eff(stab=0.08, pp=60)),
 ("the_plantation", "The Plantation", "A new plantation of Ulster by soldiers and Adventurers, on confiscated land.", 24, 8, ["the_new_model"], ["the_settlement_1652"], None,
  eff(stab=0.05, mp=5000, flag="uls_plantation")),
 ("the_protestant_interest", "The Protestant Interest", "The Protestant interest of Ireland organised: church, army and land.", 22, 10, ["the_settlement_1652", "the_plantation"], [], None,
  eff(pp=80, stab=0.05)),
 ("the_committee", "The Committee at Derby House", "The Parliament's committee for Irish affairs pays, supplies and directs the war in Ulster.", 25, 4, ["the_parliament_alliance"], [], None,
  eff(pp=50, eq=("infantry_equipment", 3000))),
 ("the_kingdom_settled", "The Kingdom Settled", "Ulster settled, Protestant and armed, in a conquered kingdom.", 22, 12, ["the_protestant_interest", "the_protestant_kingdom"], [], "1653.1.1",
  eff(pp=100, stab=0.10, ev="kernow_uls.11")),
]

TAGGED = [("IRL", IRL, "irl_tree", "Royalist Ireland"), ("ULS", ULS, "uls_tree", "Ulster Protestants")]

for tag, spec, tree, name in TAGGED:
    ns = "kernow_%s" % tag.lower()
    short = tag.lower()
    body = ["focus_tree = {", "\tid = %s" % tree, "", "\tcountry = {", "\t\tfactor = 0",
            "\t\tmodifier = {", "\t\t\tadd = 10", "\t\t\ttag = %s" % tag, "\t\t}", "\t}", "", "\tdefault = no", ""]
    rid, rtitle, rdesc = ROOTS[tag]
    body += ["\tfocus = {", "\t\tid = %s_%s" % (tag, rid), "\t\ticon = GFX_goal_generic_political_pressure",
             "\t\tx = 12", "\t\ty = 0", "\t\tcost = 5", "\t\ttitle = %s_%s" % (tag, rid),
             "\t\tdesc = %s_%s_desc" % (tag, rid), "\t\tcompletion_reward = {",
             "\t\t\tadd_political_power = 25", "\t\t\tcountry_event = { id = %s.1 days = 5 }" % ns,
             "\t\t}", "\t}", ""]
    for (fid, title, desc, x, y, pre, mut, date, effects) in spec:
        if fid in HEADS:
            pre = [rid]
        body += ["\tfocus = {", "\t\tid = %s_%s" % (tag, fid), "\t\ticon = GFX_goal_generic_political_pressure",
                 "\t\tx = %d" % x, "\t\ty = %d" % y, "\t\tcost = %d" % (5 if not pre else 8 + 2 * len(pre)),
                 "\t\ttitle = %s_%s" % (tag, fid), "\t\tdesc = %s_%s_desc" % (tag, fid)]
        for p in pre:
            body.append("\t\tprerequisite = { focus = %s_%s }" % (tag, p))
        for m in mut:
            body.append("\t\tmutually_exclusive = { focus = %s_%s }" % (tag, m))
        if date:
            body.append("\t\tavailable = { date > %s }" % date)
        body.append("\t\tcompletion_reward = {")
        for line in effects.split("\n"):
            body.append("\t\t\t" + line.strip())
        body += ["\t\t}", "\t}", ""]
    body.append("}")
    open(os.path.join(ROOT, "common", "national_focus", "%s.txt" % short), "w").write("\n".join(body))

    loc = ["l_english:"]
    loc.append(' %s_%s:0 "%s"' % (tag, rid, rtitle))
    loc.append(' %s_%s_desc:0 "%s"' % (tag, rid, rdesc))
    for (fid, title, desc, *_rest) in spec:
        loc.append(' %s_%s:0 "%s"' % (tag, fid, title))
        loc.append(' %s_%s_desc:0 "%s"' % (tag, fid, desc))
    open(os.path.join(ROOT, "localisation", "english", "kernow_%s_l_english.yml" % short), "wb").write(
        b"\xef\xbb\xbf" + ("\n".join(loc) + "\n").encode())

    events = [
     ("1", "The Province Takes Sides", "%s must decide where its loyalty lies in the war of the three kingdoms." % name,
      "Declare for the King", "Declare for the Parliament", eff(pp=50, war=0.05), eff(pp=50, stab=0.05)),
     ("2", "The Cessation", "A cessation of arms is agreed and the war pauses.",
      "Sign the cessation", "Fight on", eff(pp=60, stab=0.05), eff(war=0.08, mp=4000)),
     ("3", "Regiments for England", "Regiments are shipped to England, where the war is being decided.",
      "Send them", "Keep them at home", eff(mp=6000, war=0.03), eff(stab=0.05, mp=3000)),
     ("4", "Benburb", "Owen Roe O'Neill destroys a Scottish army at Benburb.",
      "Rally the garrisons", "Raise new regiments", eff(stab=0.05, mp=3000), eff(mp=6000, pp=40)),
     ("5", "A New Army", "A new army is raised for the reconquest of the province.",
      "March at once", "Wait for the harvest", eff(xp=25, war=0.05), eff(mp=5000, stab=0.05)),
     ("6", "The Scots Break", "The Scottish army in Ulster is broken and the settlers stand alone.",
      "Seize the moment", "Consolidate", eff(xp=30, mp=4000), eff(stab=0.08, pp=50)),
     ("7", "A Protestant Province", "The province is Protestant, armed and its own master.",
      "Rule through the kirk", "Rule through the army", eff(pp=70, stab=0.05), eff(mp=6000, war=0.03)),
     ("8", "The Scots Break Off", "The Scottish and English interests fall out, and the province must choose again.",
      "With the Scots", "With the English", eff(stab=0.05, pp=40), eff(mp=5000, pp=40)),
     ("9", "The Province Settled", "The settlement of the province is concluded.",
      "Reward the soldiers", "Reward the Adventurers", eff(mp=5000, stab=0.05), eff(pp=80, stab=0.08)),
     ("10", "The New Model", "The New Model Army's regiments arrive with the Parliament's commission.",
      "Accept the commission", "Resist", eff(mp=6000, xp=20), eff(war=0.05, xp=15)),
     ("11", "The Kingdom Settled", "The province takes its place in a settled kingdom.",
      "Accept the settlement", "Demand more", eff(stab=0.10, pp=80), eff(pp=40, mp=5000)),
    ]
    ev = ["add_namespace = %s" % ns, ""]
    eloc = []
    for num, title, desc, a, b, ea, eb in events:
        ev += ["# %s - %s" % (num, title), "country_event = {", "\tid = %s.%s" % (ns, num),
               "\ttitle = %s.%s.t" % (ns, num), "\tdesc = %s.%s.d" % (ns, num), "\tis_triggered_only = yes"]
        for k, txt, e in (("a", a, ea), ("b", b, eb)):
            ev += ["\toption = {", "\t\tname = %s.%s.%s" % (ns, num, k)]
            ev += ["\t\t" + l.strip() for l in e.split("\n")]
            ev += ["\t}"]
        ev += ["}", ""]
        eloc += [' %s.%s.t:0 "%s"' % (ns, num, title), ' %s.%s.d:0 "%s"' % (ns, num, desc),
                 ' %s.%s.a:0 "%s"' % (ns, num, a), ' %s.%s.b:0 "%s"' % (ns, num, b)]
    open(os.path.join(ROOT, "events", "kernow_%s_events.txt" % short), "w").write("\n".join(ev))
    open(os.path.join(ROOT, "localisation", "english", "kernow_%s_events_l_english.yml" % short), "wb").write(
        b"\xef\xbb\xbf" + ("l_english:\n" + "\n".join(eloc) + "\n").encode())
    print("%s: %d focuses, %d events" % (tag, len(spec), len(events)))
