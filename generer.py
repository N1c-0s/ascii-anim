import sys
sys.path.insert(0,'.')
import ascii_server as a
FPS=15
TAILLE=2400   # chaque image fait exactement 2400 octets -> 15 img/s = 36k/s
for nom, secondes in [("planete", 31.4), ("donut", 25), ("pluie", 20)]:
    out=["\033[?25l\033[2J"]
    for i in range(int(secondes*FPS)):
        img=a.ANIMATIONS[nom](i/FPS)
        f="\033[H"+"\n".join(l.rstrip()+"\033[K" for l in img.split("\n"))+"\033[J"
        n=TAILLE-len(f.encode())
        assert n>=0, (nom, n)
        # bourrage invisible : codes "reset couleur" de 3 et 4 octets
        b=(-n)%4 if n%4 else 0
        b=[0,3,2,1][n%4]          # nb de codes de 3 octets (4a+3b=n)
        f+="\033[m"*b+"\033[0m"*((n-3*b)//4)
        out.append(f)
    out.append("\n\033[?25h")
    open(f"site/{nom}.txt","w",encoding="utf-8").write("".join(out))
    print(nom, len(out)-2, "images")
