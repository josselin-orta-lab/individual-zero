# F1O : contrôle partiel des graines avant exposition

Référence de développement : `2c5473aaf87467c75bc3a6304b7118d20d6be547`,
après [les deux répétitions DEV de la PR #1533](https://github.com/josselin-orta-lab/individual-zero/pull/1533).
Point de reprise : [#1531](https://github.com/josselin-orta-lab/individual-zero/issues/1531).

```sh
python -m tools.stage8f1o_seed_preflight
PYTHONPATH=src:. python -m unittest discover -s tests -p 'test_stage8f1o*py'
```

Le contrôle recoupe les six grilles F1I–F1N avec les allocations calculées
documentées par leurs générateurs et vérifie les deux familles DEV F1O et
les 48 graines réservées. Il refuse une collision dans le périmètre déclaré,
un générateur modifié ou une divergence entre les graines calculées F1I/F1J
et leurs listes figées. Le bilan attendu est de 282 graines distinctes sur
16 allocations : 160 historiques sur grille, 58 DEV historiques, 16 DEV F1O,
48 réservées F1O. Le périmètre déclaré n'est pas un registre exhaustif.

Ce contrôle ne vérifie ni les générations de graines antérieures à F1I,
ni les graines réellement utilisées à partir des originaux ou journaux
d'exécution. Ces vérifications restent à faire avant le transport à tir
unique. Le préenregistrement, le moteur et les workflows sont inchangés :
zéro nouvelle vie, zéro exposition F1O, zéro verdict. Stage 2 reste en
`HOLD_NO_VERDICT`.
