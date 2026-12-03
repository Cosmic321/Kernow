# Art credits

Every texture shipped in Kernow is either built from code (doctrine emblems, news
pictures, focus icons are drawn by `tools/make_doctrine_art.py` and the map is
painted by `tools/build_map.py`) or cut from a public-domain painting. **No
AI-generated or stock-licensed image is used anywhere in the mod.** The loading
screens in particular are real seventeenth-century and Victorian paintings of the
wars of the three kingdoms, not renders.

## Loading screens and the main menu

The six frontend pictures are stored at the size vanilla uses: 1920 × 1440, DXT1,
no mipmaps.

| File | Image | Artist / origin | Year | Notes |
|------|-------|-----------------|------|-------|
| `kernow_load_0.dds` | *The Battle of Edge Hill, 23 October 1642* | unattributed coloured engraving, Victorian illustrated-history plate | 19th c. | Engraved bird's-eye view of the first pitched battle of the war: the royal standard on Edge Hill, the village of Kineton and the parliamentary foot in the valley. |
| `kernow_load_1.dds` | *Cromwell at Dunbar* | Andrew Carrick Gow (1848–1920) | 1886 | Cromwell rides along the front of the Army of the Covenant the morning after Dunbar, 3 September 1650. |
| `kernow_load_2.dds` | *The Eve of the Battle of Edge Hill, 1642* | Charles Landseer (1799–1879) | 1845 | Charles I and Prince Rupert reading despatches beside the Queen's coach while the baggage is plundered — the painted companion to screen 0. |
| `kernow_load_3.dds` | *A cavalry melee* (traditionally titled *The Battle of Marston Moor*) | unattributed 19th-century oil | 19th c. | A Royalist charge breaking on a hedge of pikes; used as an unattributed period painting because the canvas carries no signature. Correct the attribution here if it is ever established. |
| `kernow_load_4.dds` | *Equestrian Portrait of Charles I* | Anthony van Dyck (1599–1641) | c. 1637–38 | National Gallery, London. Cropped to the King, his horse and the page holding his helmet. |
| `gfx/main_menu/main_menu.dds` | *The Battle of Naseby, 14 June 1645* | unattributed 19th-century oil | 19th c. | The frontend background: the New Model horse breaking the Royalist left in the smoke. Unattributed for the same reason as screen 3. |

Every artist listed died before 1920 and the two oils are unattributed anonymous
works, so all six are out of copyright worldwide.

### How the files were made

The source images were found with an image search and downloaded at their largest
available size; the raw downloads are **not** committed (they live in
`image-search/`, which is in `.gitignore`) because the mod only ships the DDS.
`tools/data/backgrounds.py` records which download each picture comes from and
where it is cropped, and `tools/make_backgrounds.py` does the rest: crop to the
recorded window, crop that to 4:3, scale to 1920 × 1440 with Lanczos, sharpen if
the source had to be enlarged, and write DXT1 with ImageMagick. It also writes the
192 × 144 `_small` thumbnails, the picker database and the sprite file.

Three of the five screens are enlarged from their sources (Naseby-2 is 1200 × 683,
the edge-hill engraving 2345 × 1615, Marston Moor 944 × 722) and screen 2 is the
softest of them; if a larger scan of the Landseer turns up, drop it over the file
named in the manifest and rerun the tool. Note that
`image-search/battle-of-naseby-1645-painting-civil-war-2.jpg` is in fact the
Landseer *Eve of the Battle of Edge Hill* — the search result was mislabelled —
which is why screen 2 is cut from it.

`docs/previews/loading_<n>.jpg` and `docs/previews/main_menu.jpg` hold a
960 × 540 JPEG preview of each shipped DDS, written straight from the DDS, so the
crop can be checked without launching the game.

### How the game picks them up

There is no settings file. The frontend rotates **every** `.dds` in
`gfx/loadingscreens`, which is why that folder is in `replace_path` — without it
vanilla's 126 screens keep appearing between ours. The background picker lists the
names declared in `common/frontend/backgrounds/base_backgrounds.txt` and reads each
tile from `GFX_<name>_small` in `interface/small_background.gfx`; both files are
generated, so add a picture by adding a line to `tools/data/backgrounds.py` and
rerunning the tool rather than by editing them.

## Character portraits

Twenty-two of the sixty-nine characters have a real portrait cut from a
public-domain painting, drawing or engraving; the other forty-seven keep the flat
placeholder until a likeness is found. Each is 156 × 210, uncompressed TGA,
written top-down by `tools/data/tga.py` (see the note below) and cut by
`tools/make_portraits.py` from the crop box recorded in
`tools/data/portraits.py`.

| File | Character | Credit |
|------|-----------|--------|
| `ENG_cromwell` | Oliver Cromwell | Samuel Cooper, unfinished miniature of Oliver Cromwell, 1656 |
| `ENG_essex` | Robert Devereux, Earl of Essex | English school, *Robert Devereux, 3rd Earl of Essex*, 17th century |
| `ENG_fairfax` | Sir Thomas Fairfax | William Faithorne, engraving of *Thomas, Lord Fairfax*, 17th century |
| `ENG_ireton` | Henry Ireton | Robert Walker, *Colonel Henry Ireton*, 17th century |
| `ENG_pym` | John Pym | George Glover, engraving of *John Pym*, 17th century |
| `ENG_skippon` | Philip Skippon | 17th-century engraving of *Philip Skippon*, National Portrait Gallery |
| `ENG_waller` | Sir William Waller | English school, *Sir William Waller*, 17th century |
| `ENG_warwick` | Robert Rich, Earl of Warwick | Anthony van Dyck, *Robert Rich, 2nd Earl of Warwick*, c. 1637, Metropolitan Museum of Art |
| `IRE_oneill` | Owen Roe O'Neill | 17th-century engraving of *Owen Roe O'Neill* |
| `IRL_inchiquin` | Murrough O'Brien, Earl of Inchiquin | *Murrough O'Brien, 1st Earl of Inchiquin*, 17th century |
| `ROY_bevill_grenville` | Sir Bevill Grenville | 17th-century engraving of *Sir Bevil Grenville*, National Portrait Gallery (NPG D34929) |
| `ROY_charles_i` | Charles I | Anthony van Dyck, *Equestrian Portrait of Charles I* (detail), c. 1637–38, National Gallery, London |
| `ROY_goring` | George Goring, Lord Goring | English school, engraving of *George Goring, Lord Goring*, 17th century |
| `ROY_henrietta_maria` | Henrietta Maria | Anthony van Dyck, *Queen Henrietta Maria*, 1635 |
| `ROY_hopton` | Sir Ralph Hopton | English school, *Ralph Hopton, 1st Baron Hopton of Stratton*, 17th century |
| `ROY_maurice` | Prince Maurice | Gerrit van Honthorst, *Maurice, Prince Palatine*, 1656 |
| `ROY_newcastle` | William Cavendish, Earl of Newcastle | after Anthony van Dyck, *William Cavendish, Duke of Newcastle*, 17th century |
| `ROY_rupert` | Prince Rupert of the Rhine | Anthony van Dyck, *Portrait of Prince Rupert of the Rhine*, c. 1637 |
| `SCO_argyll` | Archibald Campbell, Marquess of Argyll | follower of David Scougall, *Archibald Campbell, 1st Marquess of Argyll*, 17th century, University of St Andrews |
| `SCO_david_leslie` | David Leslie | 19th-century engraving of *David Leslie, 1st Lord Newark* |
| `SCO_leven` | Alexander Leslie, Earl of Leven | after Alexander Cooper, *Alexander Leslie, 1st Earl of Leven*, 17th century |
| `SCT_montrose` | James Graham, Marquess of Montrose | after William Dobson, *James Graham, 1st Marquess of Montrose*, c. 1640 |

`docs/previews/portraits.jpg` is a contact sheet of the twenty-two, at the size
the game draws them.

### The TGA origin bug

Pillow's TGA writer stores rows bottom-up and declares a bottom-left origin.
Hearts of Iron IV ignores that declaration and reads every TGA top-down, so
everything written with `Image.save("*.tga")` — all 63 portraits and all 78 flags
until this stage — was rendering upside down in game. `tools/data/tga.py` writes
raw BGRA rows top-down with the matching origin bit, and both generators now use
it.

## Everything else

| Asset | How it is made | Licence |
|-------|----------------|---------|
| Doctrine emblems and track icons (`gfx/interface/doctrines/*.dds`) | cut from 512 px JPEG emblems in `docs/previews/doctrine/` by `tools/make_doctrine_art.py` | drawn for this mod |
| News pictures (`gfx/news/kw_news_*.dds`, 512 × 256) | drawn for this mod in the Stage 6b art pass; no third-party imagery | drawn for this mod |
| Map (`map/*.bmp`, `definition.csv`) | painted from the county table in `tools/build_map.py` | generated |
| Flags (`gfx/flags/*.tga`, 82 × 52) and commander portraits (`gfx/leaders/kernow/*.tga`) | flat-colour placeholders written by `tools/build_characters.py` — no third-party art; replace them when real portraits and standards are available | generated |

If you want to replace a loading screen, change its source or crop in
`tools/data/backgrounds.py`, run `python3 tools/make_backgrounds.py`, and record
the source and artist in the table above. Never add a DDS to
`gfx/loadingscreens/` by hand: `tools/make_backgrounds.py --check` and
`tools/validate.py` both reject a file the picker does not know about.
