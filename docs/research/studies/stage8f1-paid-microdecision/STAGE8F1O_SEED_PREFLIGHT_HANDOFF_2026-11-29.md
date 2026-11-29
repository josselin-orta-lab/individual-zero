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

## Recoupement en lecture seule des originaux disponibles

Les archives F1I (`14707516219`) et F1J (`14709418620`) avaient les
empreintes ZIP et JSON des manifestes versionnés. Les 32 triplets
(identifiant, graine, écologie) des lignes originales correspondent aux
grilles figées. Les originaux DEV F1O (`15235061177`, `15235545824`)
ont été relus avec l'auditeur froid de l'arbre exact
`f20abc79a920cb0ef05f2f9f55a430f8387bdda6`. Il a vérifié 32 gzip avec
leurs index et checkpoints et reproduit à l'octet près les rapports
`15234861643` et `15235660786`. Les 16 graines DEV sont conformes,
distinctes des 48 graines réservées, et aucun monde n'a été relancé.

Les ZIP F1B–F1H contiennent chacun leur original : `14677558926`,
`14679910820`, `14700709161`, `14702585042`, `14702338615`,
`14702437957` et `14704126450`, respectivement. Les SHA-256 des
originaux concordent avec les manifestes correspondants. Aucun des JSON
ouverts dans ces sept ZIP n'encode de champ portant le mot `seed`.
Les copies F1C/F1F incluses dans les archives dérivées sont des traces de
filiation, pas des allocations indépendantes. Leur absence de champs graine
ne permet pas de déduire les graines employées par les constructeurs.
Les vérifications d'exécution sont donc prouvées pour F1I, F1J et F1O DEV
dans cette passe, pas pour tout l'historique. Les archives F1O DEV expirent
le 26 janvier 2027 selon GitHub Actions. Pas de nouvelle publication RAW ou
COLD et pas de revendication de conservation durable des ZIP.

### Témoin indirect dans F1C

Le fixture commun (`29f253440dc328830ee98feb3f84448bdab17ad9`)
construit le Mind avec la graine `20261120`. Dans le JSON original
F1C déjà authentifié, les quatre états pré-décision (deux flux sous chacun
des bras `retain` et `discard_after_compute`) concordent exactement avec
les états initiaux Python de `Random("i3-life:20261120")` et
`Random("i3-budget-order:20261120")`. Un contrôle avec la graine
`20261121` échoue pour les quatre. C'est une corroboration de la graine
connue par l'état archivé, pas une inférence à partir d'un champ absent.

F1B ne fournit qu'une empreinte du témoin pré-décision. Les cinq ZIP
F1D–H incluent tous des octets F1C identiques à l'original, et F1H inclut
aussi les octets F1F vérifiés. Cette filiation ne compte pas comme de
nouvelles graines indépendamment prouvées. La graine commune `20261120`
et la graine `1234` des tests logiciels initiaux sont absentes des
64 allocations F1O (DEV et réservées). Vérification Python standard
uniquement, sans import du moteur. Le contrôle exhaustif reste ouvert.
