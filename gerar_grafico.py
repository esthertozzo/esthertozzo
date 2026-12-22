import json, os, urllib.request
from datetime import date

COR = {"NONE": "#8B949E", "FIRST_QUARTILE": "#F2D3B3", "SECOND_QUARTILE": "#E8A56C",
       "THIRD_QUARTILE": "#D9824F", "FOURTH_QUARTILE": "#D4405F"}
MESES = "Jan Fev Mar Abr Mai Jun Jul Ago Set Out Nov Dez".split()

def quadrado(x, y, nivel, extra=""):
    op = ' fill-opacity=".18"' if nivel == "NONE" else ""
    return f'<rect x="{x}" y="{y}" width="11" height="11" rx="2" fill="{COR[nivel]}"{op}>{extra}</rect>'

def texto(x, y, t):
    return f'<text x="{x}" y="{y}">{t}</text>'

def desenhar(cal):
    p = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 730 145" width="730" height="145" '
         'fill="#8B949E" font-family="Segoe UI,Arial,sans-serif" font-size="11">',
         texto(0, 12, f'{cal["totalContributions"]} contribuições no último ano')]
    p += [texto(0, 39 + d * 14 + 9, n) for d, n in ((1, "Seg"), (3, "Qua"), (5, "Sex"))]
    mes, ultimo_x = None, -99
    for i, semana in enumerate(cal["weeks"]):
        x = 30 + i * 13.2
        m = date.fromisoformat(semana["contributionDays"][0]["date"]).month
        if m != mes and x - ultimo_x > 30:
            p.append(texto(x, 32, MESES[m - 1])); ultimo_x = x
        mes = m
        for d in semana["contributionDays"]:
            p.append(quadrado(round(x, 1), 39 + d["weekday"] * 14, d["contributionLevel"],
                              f'<title>{d["date"]}: {d["contributionCount"]}</title>'))
    p.append(texto(595, 142, "Menos"))
    p += [quadrado(632 + i * 14, 133, n) for i, n in enumerate(COR)]
    p.append(texto(705, 142, "Mais"))
    return "".join(p) + "</svg>"

if __name__ == "__main__":
    q = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
    totalContributions weeks{contributionDays{date weekday contributionCount contributionLevel}}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query": q, "variables": {"u": os.environ["USUARIO"]}}).encode(),
        {"Authorization": "Bearer " + os.environ["TOKEN"]})
    r = json.load(urllib.request.urlopen(req))
    cal = r["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    open("contribuicoes.svg", "w", encoding="utf-8").write(desenhar(cal))
