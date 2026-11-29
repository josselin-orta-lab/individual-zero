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

### Plans A–C et témoins de naissance F1K–N

Dans les plans scientifiques Stage 8 A/B/C des artefacts `14278546177`,
`14329303886` et `14455899574`, les six champs `world_index`,
`world_seed`, `life_seed`, `genome_seed`, `parent_draw_seed` et
`mutation_seed` contiennent respectivement 8 640, 9 216 et 12 288
occurrences au total par plan. Les 30 144 valeurs sont des entiers
supérieurs ou égaux à 2^60, distincts de chacune des 64 graines F1O.
C'est aussi la borne inférieure imposée par l'allocateur GSR historique,
blob `cbaebe65470291603f54c4955a937c638580f462`. Ce contrôle porte
sur les plans et les domaines sources, pas sur les graines transformées
en cours de vie ni sur les plans techniques non inclus.

Les 16 origines K, 32 L, 32 M et 48 N ont chacune été comparées à leur
grille figée depuis les originaux : ZIP Actions `14748095702`,
`14972125191` et `15119073299` pour K/M/N, et tar/manifestes de
la [Release RAW F1L](https://github.com/josselin-orta-lab/individual-zero/releases/tag/i3-stage8f1l-t60-raw-heldout-once)
pour L. Empreintes des conteneurs et des 128 sources (gzip et JSON)
vérifiées. Les 256 états RNG de naissance correspondent exactement à
leurs graines preregistrées : deux flux par origine, avant le premier
tick. Ce résultat corrobore les graines des exécutions scientifiques K–N.
Il ne couvre pas leurs répétitions DEV, ni les autres chemins de l'i3,
et n'ouvre aucun droit de relance ou d'exposition F1O.

### Répétitions DEV et plans techniques

Sept ZIP DEV contrôlés contre leurs SHA-256 GitHub Actions :
K (`14712128778`, 2 origines), K DEV_R (`14726422818`, 16),
L (`14764068333`, 8), M (`14829934319`, 8), M Replica 2
(`14830493618`, 8), N A (`15109811555`, 8) et N B
(`15109746393`, 8). Les 116 états RNG enregistrés avant le premier
tick concordent avec les 58 graines allouées. Pour K DEV_R et N, les
empreintes des sources en gzip et JSON concordent aussi avec leurs
manifestes ou index. Les 58 graines couvrent les sept allocations, pas
tous les reruns techniques. Les rapports froids K `14711758321` et
`14727250977` ont également été vérifiés contre leurs SHA GitHub.
Les quatre artefacts K expirent le 5 décembre 2026.

Les six plans techniques A/B/C (`14267251560`, `14266058295`,
`14318135726`, `14317726997`, `14435195718`, `14435160421`)
contiennent 60 288 occurrences des six champs d'allocation ci-dessus.
Elles sont toutes supérieures ou égales à 2^60 et ne recoupent aucune
des 64 graines F1O. Ce résultat porte sur les plans, pas sur toutes
les graines dérivées pendant les exécutions. Aucun essai relancé.

### Allocations Stage 6-light, Stage 7 et Stage 8-E2

Les trois plans Stage 6-light (`14186020639`, `14184165710`,
`14183577073`) et les trois plans Stage 7 (`14213827437`,
`14207923490`, `14207768835`) contiennent chacun 4 320 occurrences
des six champs de l'allocateur GSR. Toutes sont des entiers d'au moins
2^60, sans recoupement avec les 64 graines F1O.

Les plans Stage 8-E2 (`14535268998`, `14535124704`, `14585091703`)
ont été recoupés avec leurs fichiers d'empreintes. Pour chacune de leurs
trois racines, les coordonnées du
[code gelé](https://github.com/josselin-orta-lab/individual-zero/blob/03faff4b9c194a5288b92e394f6a75cbe62cd095/src/i3/lab/stage8e2_preexposure_schedule.py#L39)
ont servi à recalculer, avec HMAC-SHA256 et la bibliothèque Python
standard, 1 152 graines monde, 64 512 graines de naissance, 1 536
fondateurs, 6 144 mutations et 3 072 sélections. Les 76 416 entiers
par racine sont tous distincts et hors de la réserve F1O. Les graines
monde G2 embarquées et les empreintes d'allocations fondateurs,
mutations, sélections et permutations concordent. Les permutations
hexadécimales sont vérifiées séparément des graines entières.
Ce sont des vérifications de plan, pas des traces d'exécution :
aucun monde n'a été instancié et les graines intermédiaires ou
historiques non citées ne sont pas couvertes.
