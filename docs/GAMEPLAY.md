# Kernow: a player's guide

*The Wars of the Three Kingdoms, 1642.* England, Scotland and Ireland have come
apart. Parliament holds London, the fleet and the south-east; the King holds
Oxford, the north and the west; the Covenanters have an army at the border and a
claim on the government of two kingdoms; and in Ireland a Confederation meets at
Kilkenny while the settlers of Ulster and the Pale hold on behind their walls.

This is a guide for playing it. The build notes are in `docs/STAGES.md`, the
installation instructions in `docs/INSTALL.md`, and the bug log in
`docs/BUGCHECK.md`.

---

## Starting a game

Two bookmarks:

| Bookmark | Date | What you are starting |
|---|---|---|
| **1640** | 1 November 1640 | The Long Parliament meets; the Bishops' Wars are about to begin. A slower start with time to build. |
| **1642** | 22 August 1642 | The King raises his standard at Nottingham. War is declared within days. |

Seven playable tags:

| Tag | Country | Government | Starting army | Fleet |
|---|---|---|---|---|
| **ENG** | Parliamentary England | moderate parliamentarian | 27 regiments | 6 frigates at Portsmouth |
| **ROY** | Royalist England | absolutist royalist | 27 regiments | 3 at Exeter |
| **SCO** | Covenanter Scotland | covenanter | 8 regiments | 3 in the Forth |
| **SCT** | Royalist Scotland (Aberdeenshire) | absolutist royalist | 5 regiments | 2 at Aberdeen |
| **IRE** | Confederate Ireland | catholic confederate | 8 regiments | 2 at Galway |
| **IRL** | Royalist Ireland (the Pale) | absolutist royalist | 5 regiments | 2 in Dublin Bay |
| **ULS** | Ulster Protestants | covenanter | 5 regiments | 2 at Carrickfergus |

Every regiment musters in the county that really raised it, so the map tells you
where your army comes from. The three small tags — the Pale, Ulster and
Montrose — are mobilised almost to the limit of their manpower from day one;
Parliament and the King have larger pools but a longer war ahead.

---

## What you are trying to do

There is no single victory screen: the mod is about the settlement. In practice
you win by making your settlement happen before the others make theirs:

* **Parliament** — survive 1642–43, build the New Model, win the field, then
  choose between a Presbyterian settlement, an Independent one, the Commonwealth
  and the Protectorate.
* **The King** — hold the north and the west, take London or force a treaty at
  Oxford, and keep the Scots out of it.
* **The Covenanters** — keep the Kirk's authority over the settlement of all
  three kingdoms, and decide between the Kirk party and the Engagers.
* **Montrose** — raise the Highlands, win the "year of miracles", and hand the
  King a kingdom in the north.
* **The Confederation** — hold Ireland, keep the General Assembly sovereign, and
  choose between the Church and toleration.
* **Ormond's Pale** — survive between the Confederates and the English, and keep
  the King's cause alive in Ireland.
* **Ulster** — hold the settler heartland, and choose between the Covenant and
  the Parliament.

Wars begin by date (see the timeline below), not by decision, so you will be at
war whether you like it or not.

---

## The systems you will use

### Focuses
Each tag has its own tree of 34–61 focuses, four branches deep, with mutually
exclusive choices at the turning points (negotiated settlement vs conquest, kirk
party vs Engagers, church vs toleration, King vs Pope). Most focuses pay out a
country event with two or three options, so the tree is a conversation about what
your war is for, not a list of bonuses.

### Doctrines
The army and navy tabs carry period doctrines, not the 1944 ones:

* **The War of Posts** — garrisons, entrenchments, supply. Cautious and cheap.
* **The War of Motion** — marches, raids, the charge. Rupert's war.
* **The New Model** — one paid, drilled army. Expensive and decisive.
* **The Narrow Seas** — cruisers on station and convoys under escort.
* **Letters of Marque** — privateers, fire ships and prize money.

Grand doctrines cost 60 army (or 50 navy) experience, subdoctrines 25–40, and
you start with 25 army and 10 navy experience so the first choice is available on
day one. Each grand doctrine has three tracks (foot, horse, ordnance — or two at
sea); put a subdoctrine in each track and its rewards unlock as mastery accrues
from fighting with that arm. **Mastery only accrues from units of the right
category**, so a horse track filled with a horse subdoctrine rewards you for
fighting with cavalry, not with foot.

### Your cabinet
Advisors are characters, and each has a period trait that is the actual effect:
a *Settlement Man* adds political power and stability, an *Ironside* chief gives
drill and experience, a *Highland Chief* brings recruits. Political advisors cost
150 political power, chiefs 100. Generals and admirals can hold a cabinet post at
the same time as a command — Rupert is the King's army chief as well as his
cavalry commander.

### Commanders
All 37 commanders and admirals carry period traits: Cavalry Leader, Ironside,
Psalm Singer, Leads the Charge, Master of the Siege, Old Soldier, The King's
Person, Sea Dog, Convoy Commander. A trait of the wrong arm does nothing, so
check the man before you give him the squadron.

### Decisions
Twenty-two decisions, mostly per tag: call a fast, hold a council of war, appeal
for volunteers, impress seamen, read the articles of war; the City loan and
sequestration for Parliament; the commission of array and the Queen's purse for
the King; the Covenant, the Committee of Estates and the Highland levy for
Scotland; the General Assembly and an appeal to Rome for the Confederation; the
Pale garrison; the Laggan muster and the Scottish army for Ulster.

They cost 20–40 political power and 120–300 days of cooldown, and each pays in
the currency the tag actually lacks.

### Laws
Recruitment, economy and trade laws are relocalised to period terms, from *No
Standing Army* through *Trained Bands and Volunteers*, *County Levies*, *General
Muster*, *Press and Parish Levy* and *The Whole Kingdom in Arms* to *The Last
Levies*. Each tag starts on the laws that match its 1642 position — Parliament
on county levies, the King on trained bands, the Confederation on a general
muster and closed ports.

### War weariness
From 1644, any of the seven tags at war that is either past 1648 or below 45 %
stability takes a war-weariness spirit. Long wars rot from the inside: keep an
eye on stability, and on how much of your manpower pool your army already is.

### Ships and names
Frigates are built from the naval tree and named from period lists — Parliament's
*Constant Reformation*, the King's *Sovereign of the Seas*, the Laggan's
*Loyalty of Derry*. Do not reuse a name: the game deletes a ship whose name is
also on the country's list, which is why the lists are filtered against the
starting fleets.

---

## The historical timeline

The mod fires the war and the political turning points by date, so the shape of
the 1640s arrives whether or not you follow the historical script:

| Date | Event |
|---|---|
| 1640.11.1 | The Bishops' Wars — the Covenanters invade England |
| 1641.10.23 | The Irish Rebellion; the Confederation at war with England and the Pale |
| 1642.8.21 | The King raises his standard; Parliament, Ulster and the Pale go to war |
| 1643.8.17 | The Solemn League and Covenant |
| 1643.9.15 | The Cessation in Ireland |
| 1643.12.1 | The Treaty of Oxford |
| 1644.7.2 | Marston Moor (news) |
| 1644.8.1 | Montrose's rising; the Covenanters move against him |
| 1645.6.14 | Naseby (news) |
| 1647.12.26 | The Engagement |
| 1648.12.6 | Pride's Purge |
| 1649.1.30 | The Regicide |
| 1650–51 | Montrose's last rising, Dunbar, Worcester (news) |

Cosmetic tags appear when the settlement focuses are taken: the Commonwealth and
the Protectorate for Parliament, the Covenanted Kingdom, the Confederation of
Kilkenny, the Protestant Kingdom in Ulster and the King's Scotland for Montrose.

---

## Practical advice

* **Do not spend all your political power on advisors.** Decisions that give
  manpower and equipment are usually worth more in 1642 than a third minister.
* **Buy a grand doctrine early.** The starting experience is enough for one, and
  a doctrine compounds over a nine-year war.
* **Match your subdoctrines to your army.** Parliament's foot and the King's
  horse are the historical strengths; so are the tracks.
* **Watch the recruiting counties.** Regiments mustering in a county you have
  lost will not reinforce.
* **Scotland and Ulster are strong but small.** Montrose and the Laggan have
  manpower pools they can exhaust in a season.
* **The sea pays.** Whoever holds the Narrow Seas collects the customs, and the
  convoy and privateer doctrines are cheap.
* **The AI builds the armies of the period, not of 1936.** `common/ai_templates` is
  replaced outright, so the computer's divisions are mustered from the same nine
  sub-units you use: a pike-and-shot regiment is two battalions, a troop of horse
  is one, and a train of ordnance is a single gun. Montrose's army is handled
  separately and prefers Highland warbands and seaborne raiders. After 1644 the
  AI shifts towards shot-heavy regiments as firelocks spread, so a long war
  against the computer does get harder.
