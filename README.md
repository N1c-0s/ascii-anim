Animations ASCII - a regarder avec curl :

  curl -N --limit-rate 36k https://raw.githubusercontent.com/N1c-0s/ascii-anim/main/planete.txt
  curl -N --limit-rate 36k https://raw.githubusercontent.com/N1c-0s/ascii-anim/main/donut.txt
  curl -N --limit-rate 36k https://raw.githubusercontent.com/N1c-0s/ascii-anim/main/pluie.txt

Chaque image fait 2400 octets : 36k = 15 images/seconde.
Plus lent : 24k (10 img/s). Plus rapide : 48k (20 img/s).
