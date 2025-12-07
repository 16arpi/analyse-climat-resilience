import bs4
from pathlib import Path

doc = bs4.BeautifulSoup(Path("./docs/selection/cr.html").read_text(), "html.parser")

paragrpahs = doc.select('p')



paroles = []


current_mp = ""
current_txt = ""
for p in paragrpahs:
    spans = p.select('span')

    if len(spans) < 3:
        current_txt += p.text
        continue

    titre = spans[0]
    nom = spans[2]
    if not titre or not nom: continue
    if titre.text == "M." or titre.text == "Mme":
        if "(" in nom.text:
            if current_mp:
                paroles.append((current_mp, current_txt))
            current_mp = nom.text
            current_txt = p.text

for (nom, txt) in paroles:
    print(nom)
    print(txt)
    print("")
