import json,re,collections
P=json.load(open("pr.json"));D=P["D"].values()
C=[("cápsulas",r"capsul|nespresso|k-?cup|pods?\b|dolce ?gusto|vertuo|senseo|tassimo"),
("pinza de bolsa",r"(bag|pack|coffee).{0,12}(clip|clamp|seal)|clip.{0,20}bag"),
("WDT / distribución",r"\bwdt|umikot|distribut|weiss|spirograph|needle"),
("embudo dosificador",r"funnel|dosing ring|dosierring|trichter"),
("bandeja/vaso de dosis",r"(dos(ing|e|er)|bean|weigh|rdt).{0,14}(tray|cup|bowl|dish|vessel|boat)|dosing ?(cup|tray)|single dose cup"),
("tubos/guarda granos",r"(bean|coffee|single).{0,18}(tube|vial|cellar|storage|canister|container|vault)|tubes?\b.{0,20}(bean|coffee)"),
("tolva molino dosis única",r"hopper|bellow|single.?dos"),
("portafiltro (soporte)",r"porta ?filter|siebtr"),
("soporte de filtros de papel",r"filter.{0,14}(holder|stand|dispens|box|case|rack|caddy|storage|mount|organi|tray|keep)|(holder|stand|dispens|box|storage|rack|caddy).{0,22}filter|filterhalter|filtert"),
("puck screen (soporte)",r"puck"),
("tampeo / portafiltro",r"portafilt|tamping|tamper|porta ?filter|siebtr"),
("knock box",r"knock"),
("soporte de gotero",r"(dripper|pour.?over|v60|chemex|kalita|origami).{0,18}(stand|station|holder|rack|mount|base)|(stand|station).{0,18}(dripper|pour.?over|v60)"),
("gotero impreso",r"dripper|v60|pour.?over"),
("aeropress (organizador/pieza)",r"aero ?press"),
("cuchara",r"scoop|spoon|spatula"),
("molino (pieza)",r"grinder|mignon|niche|df64|encore|comandante|1zpresso|timemore|baratza|sette"),
("balanza (soporte)",r"scale"),
("posavasos/taza",r"coaster|mug|cup\b|cups\b|tumbler|cozy|sleeve"),
("jarra/leche",r"pitcher|milk|latte|stencil"),
("máquina espresso (pieza)",r"espresso|gaggia|silvia|breville|sage|delonghi|dedica|lelit|bambino|machine|drip tray"),
]
A=re.compile(r"coffee|espresso|caf|kaffee|v60|hario|wdt|aeropress|dripper|chemex|kalita|barista|portafilt|tamp(er|ing)|knock ?box|puck screen|pour.?over|nespresso|grinder|bean|brew|umikot|origami drip",re.I)
no=re.compile(r"cash box|film holder|volvo|pax 3|keychain|flexi|fidget|dummy 13|vase|doll|diorama|miniature|1:\d|coffee table|warhammer|keycap|nozzle|xiaomi|servo|cable|benchy|angle grinder|dremel|soil|sand|snow|bean ?bag|weed|herb|3d4u by miele coffee clip bag seal zzz|gridfinity.*tool",re.I)
S=collections.defaultdict(list)
years=collections.Counter()
for i in D:
    n=i["name"]
    if not A.search(n+" "+i["slug"]) or no.search(n): continue
    for c,r in C:
        if re.search(r,n,re.I): S[c].append(i);break
    else: S["otros"].append(i)
rows=[(c,len(v),sum(x["downloadCount"] for x in v),sum(x["likesCount"] for x in v),sum(x["makesCount"] for x in v)) for c,v in S.items()]
print(sum(r[1] for r in rows))
for r in sorted(rows,key=lambda r:-r[2]):
    print("%-32s n=%4d desc=%7d likes=%6d makes=%5d"%r)
    for x in sorted(S[r[0]],key=lambda x:-x["downloadCount"])[:4]: print("      ",x["downloadCount"],x["likesCount"],x["makesCount"],x["datePublished"][:4],x["name"][:80],x["id"],"|",(x.get("license")or{}).get("name","")[:40])
json.dump(S,open("cat.json","w"))
