# -*- coding: utf-8 -*-
"""Characters of the Wars of the Three Kingdoms.

Fields: id, display name, tag, roles, skills, expire, note
skills = (skill, attack, defence, planning, logistics) on the 1-9 HOI4 scale;
17th-century commanders top out around 5-6, not 9.
roles: leader / general / admiral / advisor (a character can hold several).
"""

CHARACTERS = [
    dict(id="ROY_astley", name="Sir Jacob Astley", tag="ROY", roles=["general"], skills=[4, 4, 3, 3, 2]),
    dict(id="ROY_loughborough", name="Henry Hastings, Lord Loughborough", tag="ROY", roles=["general"], skills=[3, 2, 4, 3, 2]),
    dict(id="IRE_muskerry", name="Donough MacCarthy, Viscount Muskerry", tag="IRE", roles=["general"], skills=[3, 3, 3, 2, 2]),
    dict(id="ULS_montgomery", name="Hugh Montgomery, Viscount Montgomery", tag="ULS", roles=["general"], skills=[3, 4, 2, 3, 2]),
    # ---------------------------------------------------------------- Royalists
    dict(id="ROY_charles_i", name="Charles I", tag="ROY", roles=["leader", "general"],
         ideology="absolutist_royalist", skills=(2, 2, 3, 2, 2), expire="1649.1.30"),
    dict(id="ROY_rupert", name="Prince Rupert of the Rhine", tag="ROY", roles=["general", "advisor"],
         skills=(5, 6, 4, 4, 3)),
    dict(id="ROY_maurice", name="Prince Maurice", tag="ROY", roles=["general"], skills=(3, 4, 3, 3, 3)),
    dict(id="ROY_newcastle", name="William Cavendish, Earl of Newcastle", tag="ROY",
         roles=["general", "advisor"], skills=(3, 3, 4, 3, 3)),
    dict(id="ROY_hopton", name="Sir Ralph Hopton", tag="ROY", roles=["general"], skills=(4, 5, 4, 3, 3)),
    dict(id="ROY_goring", name="George Goring, Lord Goring", tag="ROY", roles=["general"],
         skills=(3, 4, 2, 2, 2)),
    dict(id="ROY_lindsey", name="Robert Bertie, Earl of Lindsey", tag="ROY", roles=["general"],
         skills=(2, 2, 3, 2, 2), expire="1642.10.24"),
    dict(id="ROY_derby", name="James Stanley, Earl of Derby", tag="ROY", roles=["general"],
         skills=(2, 3, 2, 2, 3)),
    dict(id="ROY_ormond", name="James Butler, Marquess of Ormond", tag="IRL", roles=["leader", "general"],
         ideology="absolutist_royalist", skills=(4, 4, 5, 4, 4)),
    dict(id="ROY_pennington", name="Sir John Pennington", tag="ROY", roles=["admiral"],
         skills=(2, 3, 3, 2, 3)),
    dict(id="ROY_henrietta_maria", name="Henrietta Maria", tag="ROY", roles=["advisor"]),
    dict(id="ROY_digby", name="George Digby, Earl of Bristol", tag="ROY", roles=["advisor"]),
    dict(id="ROY_hyde", name="Edward Hyde", tag="ROY", roles=["advisor"]),

    # ------------------------------------------------- the Cornish army, 1643
    # The western royalist army was raised in Cornwall and led by Cornishment:
    # Grenville's foot at Stratton, Slanning's and Trevanion's regiments, and old
    # Sir John Arundell holding Pendennis to the last.
    dict(id="ROY_bevill_grenville", name="Sir Bevill Grenville", tag="ROY",
         roles=["general"], skills=(4, 4, 4, 3, 3), expire="1643.7.5"),
    dict(id="ROY_slanning", name="Sir Nicholas Slanning", tag="ROY",
         roles=["general"], skills=(3, 3, 3, 2, 2), expire="1643.7.26"),
    dict(id="ROY_trevanion", name="John Trevanion", tag="ROY",
         roles=["general"], skills=(3, 3, 3, 2, 2), expire="1643.7.26"),
    dict(id="ROY_arundell", name="Sir John Arundell of Terrice", tag="ROY",
         roles=["general"], skills=(2, 3, 4, 2, 2)),
    dict(id="ROY_grenville_r", name="Sir Richard Grenville", tag="ROY",
         roles=["general"], skills=(3, 4, 2, 2, 2)),
    dict(id="ROY_godolphin", name="Sir William Godolphin", tag="ROY",
         roles=["advisor"], advisor_slot="political_advisor",
         advisor_trait="kw_lord_treasurer"),

    # ------------------------------------------------------------ Parliament
    dict(id="ENG_pym", name="John Pym", tag="ENG", roles=["leader"],
         ideology="moderate_parliamentarian", expire="1643.12.8"),
    dict(id="ENG_essex", name="Robert Devereux, Earl of Essex", tag="ENG", roles=["general"],
         skills=(3, 3, 4, 3, 3), expire="1646.9.14"),
    dict(id="ENG_fairfax", name="Sir Thomas Fairfax", tag="ENG", roles=["general", "advisor"],
         skills=(5, 5, 5, 4, 4)),
    dict(id="ENG_cromwell", name="Oliver Cromwell", tag="ENG", roles=["general", "advisor"],
         skills=(5, 5, 4, 5, 4)),
    dict(id="ENG_manchester", name="Edward Montagu, Earl of Manchester", tag="ENG", roles=["general"],
         skills=(3, 2, 3, 3, 3)),
    dict(id="ENG_skippon", name="Philip Skippon", tag="ENG", roles=["general"], skills=(3, 4, 4, 3, 3)),
    dict(id="ENG_ireton", name="Henry Ireton", tag="ENG", roles=["general"], skills=(4, 4, 4, 4, 3)),
    dict(id="ENG_fairfax_snr", name="Ferdinando Fairfax, Lord Fairfax", tag="ENG", roles=["general"],
         skills=(3, 3, 3, 3, 2)),
    dict(id="ENG_waller", name="Sir William Waller", tag="ENG", roles=["general"], skills=(4, 4, 3, 3, 3)),
    dict(id="ENG_warwick", name="Robert Rich, Earl of Warwick", tag="ENG", roles=["admiral", "advisor"],
         skills=(4, 4, 4, 3, 4)),
    dict(id="ENG_batten", name="William Batten", tag="ENG", roles=["admiral"], skills=(3, 3, 3, 2, 3)),
    dict(id="ENG_holles", name="Denzil Holles", tag="ENG", roles=["advisor"]),
    dict(id="ENG_vane", name="Henry Vane the Younger", tag="ENG", roles=["advisor"]),
    dict(id="ENG_lilburne", name="John Lilburne", tag="ENG", roles=["advisor"]),

    # -------------------------------------------------------------- Scotland
    dict(id="SCO_argyll", name="Archibald Campbell, Marquess of Argyll", tag="SCO",
         roles=["leader", "advisor"], ideology="covenanter", expire="1661.5.27"),
    dict(id="SCO_leven", name="Alexander Leslie, Earl of Leven", tag="SCO", roles=["general"],
         skills=(5, 4, 5, 4, 4)),
    dict(id="SCO_david_leslie", name="David Leslie", tag="SCO", roles=["general"],
         skills=(4, 5, 4, 4, 3)),
    dict(id="SCO_baillie", name="William Baillie", tag="SCO", roles=["general"], skills=(3, 3, 4, 3, 3)),
    dict(id="SCO_hamilton", name="James Hamilton, Duke of Hamilton", tag="SCO", roles=["advisor"],
         expire="1649.3.9"),
    dict(id="SCT_montrose", name="James Graham, Marquess of Montrose", tag="SCT",
         roles=["leader", "general"], ideology="absolutist_royalist", skills=(5, 5, 5, 4, 3),
         expire="1650.5.21"),
    dict(id="SCT_macolla", name="Alasdair Mac Colla", tag="SCT", roles=["general"],
         skills=(4, 5, 3, 2, 2)),
    dict(id="SCT_aboyne", name="George Gordon, Marquess of Huntly", tag="SCT", roles=["advisor"]),

    # ---------------------------------------------------------------- Ireland
    dict(id="IRE_oneill", name="Owen Roe O'Neill", tag="IRE", roles=["general", "advisor"],
         skills=(5, 5, 4, 4, 3), expire="1649.11.6"),
    dict(id="IRE_preston", name="Thomas Preston, Viscount Tara", tag="IRE", roles=["general"],
         skills=(3, 3, 4, 3, 3)),
    dict(id="IRE_barry", name="Garret Barry", tag="IRE", roles=["general"], skills=(2, 2, 3, 2, 2)),
    dict(id="IRE_bellings", name="Richard Bellings", tag="IRE", roles=["leader", "advisor"],
         ideology="catholic_confederate"),
    dict(id="IRE_rinuccini", name="Giovanni Battista Rinuccini", tag="IRE", roles=["advisor"]),
    dict(id="IRL_inchiquin", name="Murrough O'Brien, Earl of Inchiquin", tag="IRL", roles=["general"],
         skills=(4, 4, 4, 3, 3)),
    dict(id="ULS_stewart_r", name="Sir Robert Stewart", tag="ULS", roles=["leader", "general"],
         ideology="covenanter", skills=(3, 3, 4, 3, 3)),
    dict(id="ULS_stewart_w", name="Sir William Stewart", tag="ULS", roles=["general"],
         skills=(2, 2, 3, 2, 2)),
    dict(id="ULS_monro", name="Robert Monro", tag="ULS", roles=["general"], skills=(3, 3, 4, 3, 3)),
]

# --------------------------------------------------------------- cabinets
# Advisors: a character can sit in one cabinet slot.  The trait is what the man
# actually does while employed (see common/country_leader/00_kernow_advisor_traits.txt).
NEW_ADVISORS = [
    dict(id="ENG_st_john", name="Oliver St John", tag="ENG", roles=["advisor"],
         advisor_slot="political_advisor", advisor_trait="kw_settlement_man"),
    dict(id="ENG_hesilrige", name="Sir Arthur Hesilrige", tag="ENG", roles=["advisor"],
         advisor_slot="political_advisor", advisor_trait="kw_lord_treasurer"),
    dict(id="ENG_peters", name="Hugh Peter", tag="ENG", roles=["advisor"],
         advisor_slot="theorist", advisor_trait="kw_theorist_scripture"),
    dict(id="SCO_warriston", name="Archibald Johnston of Wariston", tag="SCO",
         roles=["advisor"], advisor_slot="political_advisor",
         advisor_trait="kw_covenant_lawyer"),
    dict(id="SCO_loudoun", name="John Campbell, Earl of Loudoun", tag="SCO",
         roles=["advisor"], advisor_slot="political_advisor",
         advisor_trait="kw_lord_chancellor"),
    dict(id="SCO_rutherford", name="Samuel Rutherford", tag="SCO", roles=["advisor"],
         advisor_slot="theorist", advisor_trait="kw_theorist_scripture"),
    dict(id="SCT_airlie", name="James Ogilvy, Earl of Airlie", tag="SCT",
         roles=["advisor"], advisor_slot="political_advisor",
         advisor_trait="kw_highland_chief"),
    dict(id="SCT_wishart", name="George Wishart", tag="SCT", roles=["advisor"],
         advisor_slot="theorist", advisor_trait="kw_theorist_highland"),
    dict(id="IRE_mountgarret", name="Richard Butler, Viscount Mountgarret", tag="IRE",
         roles=["advisor"], advisor_slot="political_advisor",
         advisor_trait="kw_supreme_council"),
    dict(id="IRE_walsh", name="Peter Walsh", tag="IRE", roles=["advisor"],
         advisor_slot="theorist", advisor_trait="kw_theorist_scripture"),
    dict(id="IRL_antrim", name="Randal MacDonnell, Marquess of Antrim", tag="IRL",
         roles=["advisor"], advisor_slot="political_advisor",
         advisor_trait="kw_court_intriguer"),
    dict(id="IRL_taaffe", name="Theobald Taaffe, Viscount Taaffe", tag="IRL",
         roles=["general", "advisor"], skills=(3, 3, 4, 3, 3),
         advisor_slot="army_chief", advisor_trait="kw_army_chief_field"),
    dict(id="IRL_tichborne", name="Sir Henry Tichborne", tag="IRL", roles=["advisor"],
         advisor_slot="army_chief", advisor_trait="kw_army_chief_siege"),
    dict(id="ULS_mervyn", name="Audley Mervyn", tag="ULS", roles=["advisor"],
         advisor_slot="political_advisor", advisor_trait="kw_settlement_man"),
    dict(id="ULS_leslie", name="Henry Leslie, Bishop of Down", tag="ULS",
         roles=["advisor"], advisor_slot="theorist",
         advisor_trait="kw_theorist_scripture"),
]

# Existing characters who also hold a cabinet post.  Generals and admirals can
# be chiefs as well as commanders, which is how the period worked.
ADVISOR_ASSIGNMENTS = {
    "ROY_rupert": ("army_chief", "kw_army_chief_field"),
    "ROY_newcastle": ("theorist", "kw_theorist_manege"),
    "ROY_henrietta_maria": ("political_advisor", "kw_court_intriguer"),
    "ROY_digby": ("political_advisor", "kw_war_party"),
    "ROY_hyde": ("political_advisor", "kw_settlement_man"),
    "ROY_pennington": ("navy_chief", "kw_navy_chief_convoy"),
    "ROY_astley": ("high_command", "kw_hc_field_general"),
    "ENG_fairfax": ("high_command", "kw_hc_new_model"),
    "ENG_cromwell": ("army_chief", "kw_army_chief_drill"),
    "ENG_warwick": ("navy_chief", "kw_navy_chief_squadron"),
    "ENG_holles": ("political_advisor", "kw_peace_party"),
    "ENG_vane": ("political_advisor", "kw_committee_fixer"),
    "ENG_lilburne": ("political_advisor", "kw_leveller_agitator"),
    "SCO_hamilton": ("political_advisor", "kw_engager"),
    "SCO_david_leslie": ("army_chief", "kw_army_chief_field"),
    "SCO_leven": ("high_command", "kw_hc_new_model"),
    "SCT_aboyne": ("political_advisor", "kw_highland_chief"),
    "SCT_macolla": ("army_chief", "kw_army_chief_highland"),
    "IRE_rinuccini": ("political_advisor", "kw_papal_envoy"),
    "IRE_oneill": ("army_chief", "kw_army_chief_irregular"),
    "IRE_muskerry": ("high_command", "kw_hc_field_general"),
    "ULS_monro": ("army_chief", "kw_army_chief_drill"),
    "ULS_montgomery": ("high_command", "kw_hc_field_general"),
}

CHARACTERS.extend(NEW_ADVISORS)

for _c in CHARACTERS:
    if _c["id"] in ADVISOR_ASSIGNMENTS:
        _slot, _trait = ADVISOR_ASSIGNMENTS[_c["id"]]
        _c["advisor_slot"] = _slot
        _c["advisor_trait"] = _trait
        if "advisor" not in _c["roles"]:
            _c["roles"].append("advisor")

# Commander traits (common/unit_leader/kernow_traits.txt)
UNIT_TRAITS = {"ENG_essex": ["kw_trait_old_soldier"], "ENG_fairfax": ["kw_trait_ironside"], "ENG_cromwell": ["kw_trait_ironside", "kw_trait_psalm_singer"], "ENG_skippon": ["kw_trait_old_soldier", "kw_trait_psalm_singer"], "ENG_ireton": ["kw_trait_ironside"], "ENG_fairfax_snr": ["kw_trait_old_soldier"], "ENG_waller": ["kw_trait_ironside"], "ENG_warwick": ["kw_trait_sea_dog"], "ENG_batten": ["kw_trait_convoy_commander"], "ROY_rupert": ["kw_trait_cavalry_leader"], "ROY_maurice": ["kw_trait_cavalry_leader"], "ROY_newcastle": ["kw_trait_old_soldier"], "ROY_hopton": ["kw_trait_ironside"], "ROY_goring": ["kw_trait_cavalry_leader"], "ROY_lindsey": ["kw_trait_old_soldier"], "ROY_pennington": ["kw_trait_sea_dog"], "SCO_leven": ["kw_trait_old_soldier"], "SCO_david_leslie": ["kw_trait_cavalry_leader"], "SCO_baillie": ["kw_trait_old_soldier"], "SCT_montrose": ["kw_trait_charging_leader"], "SCT_macolla": ["kw_trait_charging_leader"], "IRE_oneill": ["kw_trait_charging_leader"], "IRE_preston": ["kw_trait_siege_master"], "IRE_barry": ["kw_trait_old_soldier"], "IRL_inchiquin": ["kw_trait_cavalry_leader"], "IRL_taaffe": ["kw_trait_old_soldier"], "ULS_stewart_r": ["kw_trait_old_soldier"], "ULS_stewart_w": ["kw_trait_siege_master"], "ULS_monro": ["kw_trait_old_soldier"], "ULS_montgomery": ["kw_trait_ironside"], "ENG_manchester": ["kw_trait_psalm_singer"], "IRE_muskerry": ["kw_trait_old_soldier"], "ROY_ormond": ["kw_trait_old_soldier"], "ROY_astley": ["kw_trait_old_soldier"], "ROY_loughborough": ["kw_trait_ironside"], "ROY_charles_i": ["kw_trait_royal_presence"], "ROY_derby": ["kw_trait_charging_leader"], "ROY_bevill_grenville": ["kw_trait_charging_leader"], "ROY_slanning": ["kw_trait_ironside"], "ROY_trevanion": ["kw_trait_old_soldier"], "ROY_arundell": ["kw_trait_siege_master"], "ROY_grenville_r": ["kw_trait_siege_master"]}

for _c in CHARACTERS:
    if _c["id"] in UNIT_TRAITS:
        _c["traits"] = UNIT_TRAITS[_c["id"]]
