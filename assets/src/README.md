# Asset generator

Builds the banner, footer and schematic map in `../` as SVG. Needs Python with `fontTools` and
`uharfbuzz`, plus the two Fontsource packages in `package.json`.

```bash
npm install
export FONTSOURCE_DIR="$PWD/node_modules/@fontsource"
python3 make_banner.py ..
python3 make_footer.py ..
python3 make_map.py ..
```
