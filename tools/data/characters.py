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
