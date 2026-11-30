"""Real portraits for the Kernow characters.

Every entry points at a public-domain painting or engraving of the historical
person, with the crop box (fractions of the source image) that frames the head
and shoulders, and the credit that is reproduced in ``docs/ART_CREDITS.md``.

``tools/make_portraits.py`` cuts ``gfx/leaders/kernow/<id>.tga`` (156 x 210)
from these sources; ``tools/build_characters.py`` leaves any character listed
here alone and only paints a placeholder for the ones that are not.

The raw source images are *not* committed (they live in ``image-search/``,
which is gitignored) — only the 156 x 210 TGA that ships.
"""

# id: (source file in image-search/, crop box (x0, y0, x1, y1) in fractions,
#      credit line)
PORTRAITS = {
    "ROY_charles_i": (
        "charles-i-portrait-van-dyck-national-por-1.jpg",
        (0.05, 0.00, 0.41, 0.86),
        "Anthony van Dyck, *Equestrian Portrait of Charles I* (detail), c. 1637–38, "
        "National Gallery, London",
    ),
    "ENG_cromwell": (
        "oliver-cromwell-portrait-samuel-cooper-m-1.jpg",
        (0.14, 0.13, 0.76, 0.87),
        "Samuel Cooper, unfinished miniature of Oliver Cromwell, 1656",
    ),
    "ROY_rupert": (
        "prince-rupert-of-the-rhine-portrait-van--1.jpg",
        (0.33, 0.02, 0.68, 0.31),
        "Anthony van Dyck, *Portrait of Prince Rupert of the Rhine*, c. 1637",
    ),
    "SCT_montrose": (
        "james-graham-marquess-of-montrose-portra-3.jpg",
        (0.28, 0.15, 0.73, 0.65),
        "after William Dobson, *James Graham, 1st Marquess of Montrose*, c. 1640",
    ),
    "ROY_bevill_grenville": (
        "sir-bevil-grenville-portrait-painting-ro-1.jpg",
        (0.225, 0.13, 0.65, 0.55),
        "17th-century engraving of *Sir Bevil Grenville*, National Portrait Gallery "
        "(NPG D34929)",
    ),
    "ENG_essex": (
        "robert-devereux-3rd-earl-of-essex-portra-3.jpg",
        (0.29, 0.22, 0.71, 0.67),
        "English school, *Robert Devereux, 3rd Earl of Essex*, 17th century",
    ),
    "ENG_fairfax": (
        "thomas-fairfax-lord-fairfax-portrait-pai-2.jpg",
        (0.20, 0.18, 0.80, 0.76),
        "William Faithorne, engraving of *Thomas, Lord Fairfax*, 17th century",
    ),
    "ENG_pym": (
        "john-pym-portrait-painting-parliamentari-3.jpg",
        (0.26, 0.05, 0.84, 0.67),
        "George Glover, engraving of *John Pym*, 17th century",
    ),
    "ROY_hopton": (
        "ralph-hopton-portrait-painting-royalist--3.jpg",
        (0.28, 0.05, 0.72, 0.40),
        "English school, *Ralph Hopton, 1st Baron Hopton of Stratton*, 17th century",
    ),
    "ROY_newcastle": (
        "william-cavendish-earl-of-newcastle-port-2.jpg",
        (0.22, 0.02, 0.78, 0.63),
        "after Anthony van Dyck, *William Cavendish, Duke of Newcastle*, 17th century",
    ),
    "ROY_henrietta_maria": (
        "henrietta-maria-queen-portrait-van-dyck--3.jpg",
        (0.33, 0.12, 0.66, 0.40),
        "Anthony van Dyck, *Queen Henrietta Maria*, 1635",
    ),
    "ROY_maurice": (
        "prince-maurice-count-palatine-portrait-p-1.jpg",
        (0.18, 0.10, 0.72, 0.79),
        "Gerrit van Honthorst, *Maurice, Prince Palatine*, 1656",
    ),
    "ROY_goring": (
        "george-goring-lord-goring-portrait-paint-1.jpg",
        (0.32, 0.05, 0.78, 0.67),
        "English school, engraving of *George Goring, Lord Goring*, 17th century",
    ),
    "ENG_waller": (
        "william-waller-parliamentary-general-por-1.jpg",
        (0.35, 0.22, 0.80, 0.74),
        "English school, *Sir William Waller*, 17th century",
    ),
    "ENG_ireton": (
        "henry-ireton-portrait-painting-1640s-3.jpg",
        (0.42, 0.12, 0.82, 0.53),
        "Robert Walker, *Colonel Henry Ireton*, 17th century",
    ),
    "SCO_argyll": (
        "archibald-campbell-marquess-of-argyll-po-1.jpg",
        (0.20, 0.10, 0.80, 0.69),
        "follower of David Scougall, *Archibald Campbell, 1st Marquess of Argyll*, "
        "17th century, University of St Andrews",
    ),
    "SCO_leven": (
        "alexander-leslie-earl-of-leven-portrait--3.jpg",
        (0.18, 0.03, 0.62, 0.49),
        "after Alexander Cooper, *Alexander Leslie, 1st Earl of Leven*, 17th century",
    ),
    "SCO_david_leslie": (
        "david-leslie-lord-newark-portrait-painti-2.jpg",
        (0.35, 0.06, 0.90, 0.78),
        "19th-century engraving of *David Leslie, 1st Lord Newark*",
    ),
    "IRE_oneill": (
        "owen-roe-o-neill-portrait-painting-irish-1.jpg",
        (0.18, 0.05, 0.72, 0.69),
        "17th-century engraving of *Owen Roe O'Neill*",
    ),
    "IRL_inchiquin": (
        "murrough-o-brien-earl-of-inchiquin-portr-2.jpg",
        (0.30, 0.05, 0.70, 0.55),
        "*Murrough O'Brien, 1st Earl of Inchiquin*, 17th century",
    ),
    "ENG_warwick": (
        "robert-rich-earl-of-warwick-admiral-port-1.jpg",
        (0.26, 0.06, 0.63, 0.36),
        "Anthony van Dyck, *Robert Rich, 2nd Earl of Warwick*, c. 1637, "
        "Metropolitan Museum of Art",
    ),
    "ENG_skippon": (
        "philip-skippon-sergeant-major-general-po-2.jpg",
        (0.34, 0.22, 0.77, 0.70),
        "17th-century engraving of *Philip Skippon*, National Portrait Gallery",
    ),
}
