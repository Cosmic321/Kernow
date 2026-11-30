# Art credits

Every texture shipped in Kernow is either built from code (doctrine emblems, news
pictures, focus icons are drawn by `tools/make_doctrine_art.py` and the map is
painted by `tools/build_map.py`) or cut from a public-domain painting. **No
AI-generated or stock-licensed image is used anywhere in the mod.** The loading
screens in particular are real seventeenth-century and Victorian paintings of the
wars of the three kingdoms, not renders.

## Loading screens

All five are stored as `gfx/loadingscreens/kernow_load_<n>.dds`, 1280 × 720,
DXT1, no mipmaps — the format Hearts of Iron IV expects for a loading screen.

| # | Image | Artist / origin | Year | Notes |
|---|-------|-----------------|------|-------|
| 0 | *The Battle of Edge Hill, 23 October 1642* | unattributed coloured engraving, Victorian illustrated-history plate | 19th c. | Engraved bird's-eye view of the first pitched battle of the war: the royal standard on Edge Hill, the village of Kineton and the parliamentary foot in the valley. |
| 1 | *Cromwell at Dunbar* | Andrew Carrick Gow (1848–1920) | 1886 | Cromwell rides along the front of the Army of the Covenant the morning after Dunbar, 3 September 1650. |
| 2 | *The Eve of the Battle of Edge Hill, 1642* | Charles Landseer (1799–1879) | 1845 | Charles I and Prince Rupert reading despatches beside the Queen's coach while the baggage is plundered — the painted companion to screen 0. |
| 3 | *A cavalry melee* (traditionally titled *The Battle of Marston Moor*) | unattributed 19th-century oil | 19th c. | A Royalist charge breaking on a hedge of pikes; used as an unattributed period painting because the canvas carries no signature. Correct the attribution here if it is ever established. |
| 4 | *Equestrian Portrait of Charles I* | Anthony van Dyck (1599–1641) | c. 1637–38 | National Gallery, London. Cropped to the King, his horse and the page holding his helmet. |

Every artist listed died before 1920 or the work is an unattributed anonymous
plate, so all five are out of copyright worldwide.

### How the files were made

The source images were found with an image search and downloaded at their largest
available size; the raw downloads are **not** committed (they live in
`image-search/`, which is in `.gitignore`) because the mod only ships the DDS.
Each was cropped to 16:9 on its subject and converted with ImageMagick:

```sh
convert edge-hill-engraving.jpg -crop 2345x1319+0+296 +repage \
        -resize 1280x720! -quality 94 /tmp/load_0.jpg
convert cromwell-at-dunbar.jpg  -crop 1509x849+0+340 +repage \
        -resize 1280x720! -quality 94 /tmp/load_1.jpg
convert eve-of-edgehill.jpg     -crop 1200x675+0+4   +repage \
        -resize 1280x720! -quality 94 /tmp/load_2.jpg
convert marston-moor.jpg        -crop  944x531+0+110 +repage \
        -resize 1280x720! -unsharp 0x0.6 -quality 94 /tmp/load_3.jpg
convert vandyck-charles-i.jpg   -crop 4961x2790+0+800 +repage \
        -resize 1280x720! -quality 94 /tmp/load_4.jpg

for i in 0 1 2 3 4; do
  convert /tmp/load_$i.jpg -define dds:compression=dxt1 \
          gfx/loadingscreens/kernow_load_$i.dds
done
```

`docs/previews/loading_<n>.jpg` holds a 960 × 540 JPEG preview of each shipped
DDS, written straight from the DDS, so the orientation and crop can be checked
without launching the game. Screen 3 is the only upscaled one (944 px wide source,
1.36 ×); it is sharpened slightly to compensate.

Loading screens are selected by `gfx/loadingscreens/loadingscreen_settings.txt`,
which lists all five with equal weight.

## Everything else

| Asset | How it is made | Licence |
|-------|----------------|---------|
| Doctrine emblems and track icons (`gfx/interface/doctrines/*.dds`) | cut from 512 px JPEG emblems in `docs/previews/doctrine/` by `tools/make_doctrine_art.py` | drawn for this mod |
| News pictures (`gfx/news/kw_news_*.dds`, 512 × 256) | drawn for this mod in the Stage 6b art pass; no third-party imagery | drawn for this mod |
| Map (`map/*.bmp`, `definition.csv`) | painted from the county table in `tools/build_map.py` | generated |
| Flags (`gfx/flags/*.tga`, 82 × 52) and commander portraits (`gfx/leaders/kernow/*.tga`) | flat-colour placeholders written by `tools/build_characters.py` — no third-party art; replace them when real portraits and standards are available | generated |

If you want to replace a loading screen, drop a 1280 × 720 DXT1 DDS into
`gfx/loadingscreens/`, add an `entry = { texture = ... weight = ... }` block to
`loadingscreen_settings.txt`, and record the source and artist in the table above.
