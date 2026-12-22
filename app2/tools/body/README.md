# Форма тела
`rest.py` снимает исходную позу движка, `mk.py` запускает конвертер MakeHuman и укладывает тело в `body.png` на прежние места. Нынешние значения:
`python3 mk.py v=0.12 p=0.2 d=0.1 h=0.3 n=0.4 a=0.5 s=0.35 f=0.55 l=0.45 c=0.5 mus=0.82 w=0.42 g=1 +buttocks-volume-incr:0.9 +measure-hips-circ-decr:0.4 +stomach-tone-incr:0.4 +measure-waist-circ-incr:0.35 +measure-thigh-circ-decr:0.2`
После замены тела увеличить `body.png?v=` в patch4c.py.
