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

### G2, B1 exploratoire et Candidate-I 66/67

- **G2.** Les 15 JSON versionnés dans `g2-first-falsifier`,
  `g2b-p11-heldout`, `g2c-p12-heldout` et `g2e-p13-v2`
  ont été parcourus récursivement dans l'arbre
  `1b6f6f68fb2dfd3894a464be9f89a2693a836edf`. Onze contiennent
  des entiers sous une clé segmentée `seed` ou `seeds` (scalaires
  et éléments de tableaux ; booléens exclus) : 1 731 occurrences,
  321 valeurs distinctes, de 1 à 1 000 299. Aucune ne figure parmi
  les 64 graines F1O. C'est un contrôle des champs inclus, pas une
  reconstitution de l'exécution ni un inventaire du corpus P4a.
- **Stage 2 B1, développement exploratoire.** Le ZIP du [run original](https://github.com/josselin-orta-lab/individual-zero/actions/runs/42735037051)
  (`13725454291`) et son manifeste concordent avec les SHA-256
  de [la garde d'archive](../../../../src/i3/docs/studies/stage2-replay-gate-selected-design/B1_ARCHIVE_ONCE.json).
  Les 192 originaux ont été décompressés en lecture seule : identité
  et SHA-256 gzip/JSON concordent avec le manifeste. Les 192 lignes
  réduites concordent avec les identités et empreintes source, monde
  et génome des originaux. Les 96 paires partagent chacune le même
  triplet monde/génome/vie entre bras. Les 288 graines distinctes
  appartiennent aux trois domaines disjoints de l'allocateur
  (`[k×2^60, (k+1)×2^60)` pour `k = 1, 2, 3` respectivement),
  hors réserve et DEV F1O. Cela ne prouve pas l'indépendance des paires.
  La copie existante est épinglée au [commit d'archive](https://github.com/josselin-orta-lab/individual-zero/commit/50380d16b0b6e7ac1e91702060be83784ba85cc7).
- **Stage 1 Candidate-I 66/67.** Le ZIP `13638016901` du
  [run original](https://github.com/josselin-orta-lab/individual-zero/actions/runs/42532125173)
  concorde avec le SHA-256 Actions
  `28eea0fe5f3e685e7258811be1d7e9c263d6cdf1ac377f2aa1cf8fd02fa3ede7`.
  Les 48 cas du plan enregistré utilisent 2 graines monde, 2 graines
  génome et 12 graines vie (7 510 000 à 7 512 011), toutes hors F1O.
  Les 11 originaux archivés concordent avec les 11 premières identités
  du plan et leurs champs vie et monde. Seuls les dix premiers ont
  les empreintes individuelles et les réductions de `cases.json`.
  Le onzième est authentifié par le ZIP et identifié dans
  `failure.json` : vie exécutée, réducteur en échec, non admise.
  L'[archive Git](https://github.com/josselin-orta-lab/individual-zero/commit/18a7e27bd79de81280e171fdf682f8a5f4195830)
  préserve le caractère partiel de cette exécution. Aucun cas complété
  ou rejoué rétroactivement.

Ces contrôles n'incluent pas les autres campagnes Stage 1/2, les graines
implicites ni les transformations absentes des traces. Ils n'autorisent
aucune exécution ni ne modifient les verdicts gelés.

### Autres originaux Stage 2 et validation P4a

Pour Content-48, Next-decision-24 et Realstate-fork-24, les manifestes
des trois commits d'archive épinglés ont chacun le SHA-256 annoncé par
leur rapport et leur fichier `MANIFEST.sha256` :

| Campagne | Commit d'archive | Originaux | Paires |
| --- | --- | ---: | ---: |
| Content-48 | [459d0d9](https://github.com/josselin-orta-lab/individual-zero/commit/459d0d9f90ea8edae95881d4e3110b91a24f85f5) | 96 | 48 |
| Next-decision-24 | [20ca7ef](https://github.com/josselin-orta-lab/individual-zero/commit/20ca7efbf7797fa7b1f12983ce68906b754b312c) | 48 | 24 |
| Realstate-fork-24 | [e282118](https://github.com/josselin-orta-lab/individual-zero/commit/e28211865fd1d1e17173a115e81772702fb8cef1) | 48 | 24 |

Les 192 originaux concordent avec les SHA-256 gzip et JSON, et avec
les identités monde/génome/vie de leurs manifestes. La graine vie
concorde aussi avec le champ `life.life_seed` et le manifeste de vie.
Les 96 paires partagent chacune un triplet, un monde et un génome
entre deux politiques distinctes. Les 288 graines distinctes ont
été comparées comme entiers exacts, sans conversion flottante.
Elles sont dans les trois domaines B1 d'au moins 2^60 et disjointes
des 288 graines archivées de B1 exploratoire ainsi que des 64 F1O.
C'est un contrôle des allocations enregistrées, pas une preuve
d'indépendance écologique ni une reconstruction des flux RNG complets.

Le [JSON P4a décompressé](../../../../src/i3/docs/studies/p4a-g2-heldout/validation-full.json.gz)
a le SHA-256 publié
`44adb1192d1aea87cf5d96a547f794de6f7fe33a566a5de90747a34429e8e8d6`
et porte l'empreinte de calendrier
`7d5785eca2f65b1562c2dca22bc4bd65f930250e8a0b032df18a030b22b38289`.
Les 288 lignes correspondent aux 24 indices de validation, 12 par
indice, avec 24 empreintes monde et 24 graines vie inscrites
(`160000 + validation_world_index`). Les 24 graines monde
(30 000–30 023) proviennent du
[calendrier source](https://github.com/josselin-orta-lab/individual-zero/blob/01132efef08edb23143c4618d1a2491b23026eb4/src/i3/lab/p4a_schedule.py),
pas d'un champ de graine dans le JSON original. Les deux plages sont
disjointes de F1O.

Three-arm-64, Water-divergence-24, le développement Stage 2.1 80/81
et la sélection amont P3 ne sont pas couverts par cette passe.
Aucun essai n'a été ouvert ou rejoué.

### Three-arm-64, Water-divergence-24 et développement 80/81

Les manifestes de [Three-arm-64](https://github.com/josselin-orta-lab/individual-zero/commit/aaff20234b8a4f9d11595d6eb852371d0ce00f97)
et [Water-divergence-24](https://github.com/josselin-orta-lab/individual-zero/commit/181940e18d8aaea84dfded2927dab302b2f7185b)
correspondent aux SHA-256 publiés et aux fichiers `MANIFEST.sha256`.
La lecture des 240 originaux (192 et 48) a confirmé les deux empreintes
de chaque fichier, les identités enregistrées et les graines vie
imbriquées. Les 64 triplets de bras et 24 paires réutilisent chacun
le même triplet monde/génome/vie prévu pour leur unité. Les 264
entiers d'allocation sont distincts et dans les trois domaines B1.
Aucun ne recoupe les 64 graines F1O ni les 576 valeurs archivées
de B1, Content-48, Next-decision-24 et Realstate-fork-24. Les valeurs
monde et génome sont celles des identités enregistrées, pas des
états RNG reconstitués.

Pour [Stage 2.1 développement 80/81](https://github.com/josselin-orta-lab/individual-zero/tree/1921badf32e5ecafa08980011bf197dfb3d6ade0/src/i3/docs/studies/stage2-replay-gate-development-80-81/evidence),
l'empreinte du manifeste concorde avec `MANIFEST.sha256` et
`SOURCE_LOCK.json`. Dans les 36 originaux, les empreintes gzip/JSON,
l'identité et la graine vie imbriquée ont été contrôlées. Les 12
blocs utilisent 12 graines vie entre 7 540 000 et 7 542 011,
et deux graines génome (911, 912), toutes hors F1O. Les valeurs 80
et 81 sont des indices, pas des graines monde attestées par ce contrôle.

Ces trois campagnes complètent les lacunes nommées au paragraphe
précédent. La sélection P3 reste séparée et l'inventaire historique
n'est pas exhaustif. Aucun essai n'a été rejoué.

### Sélection P3 en amont de P4a

Le [résultat original P3](../../../../src/i3/docs/studies/p3-mutation-pilot/selection-full.json.gz)
décompresse vers le JSON de SHA-256
`e45df7a494b01b02846128f5c93b30987a383edd65bd5884d6690740da11103e`.
Les fonctions de calendrier et les constantes écologiques du
[commit d'exécution](https://github.com/josselin-orta-lab/individual-zero/blob/52476fec3f39a7fd70bf611877b01d9c13d26009/src/i3/lab/p3_schedule.py),
relues hors moteur, reproduisent l'empreinte de calendrier
`230cd653f0a8e580682b351fa3474b9f4dbd9f3e98e7eec1fa61361c0e7289db`.

Les 864 lignes de sélection vérifiées couvrent 72 indices monde et
720 empreintes de traces distinctes. Les 144 empreintes présentes
deux fois sont des paires G0 appariées entre bras, avec les mêmes
coordonnées et identifiants de manifeste. Les allocations vérifiées
comprennent 72 graines vie, 24 graines de génomes G0 et 96 graines
de mutation inscrites dans le JSON, plus 72 graines monde dérivées
du calendrier. Les 264 entiers sont distincts et ne recoupent
aucune des 64 valeurs F1O. Le domaine textuel de choix du parent
n'est pas un champ de graine entière et ne fait pas partie du total.

Les 96 empreintes de parents correspondent aux génomes des
emplacements indiqués dans la génération précédente. Les 48 entrées
[G2 gelées](../../../../src/i3/docs/studies/p3-mutation-pilot/G2_GENOMES.json)
recoupent les empreintes de génome, les parents et les graines de
mutation de P3. Leur SHA-256 de fichier correspond à l'épingle
de P4a, séparément de l'empreinte logique du résultat P3.
Cela vérifie le lien P3 → P4a, pas l'intégralité de l'historique.
Aucun moteur scientifique, monde ou génome n'a été exécuté ou régénéré.

### Panneaux de développement Stage 1, indices 50 à 65

Les huit plans archivés 50/51 à 64/65 comptent 324 cas, mais les
archives ne contiennent que 182 originaux et 179 lignes réduites.
Les plans utilisent 96 graines vie (7 430 000 à 7 502 011), six
graines génome (901–906) et 16 graines monde (2050–2065).
Les six premières graines monde proviennent de la partition P2
`2000 + index`; les dix suivantes figurent aussi dans les plans.
Les 118 valeurs entières sont distinctes et hors F1O.

Les 179 lignes réduites corroborent 57 graines vie via
`energy.life_seed`, l'identité et le nom du fichier d'origine.
Parmi elles, les 83 entrées des panneaux 50/51, 52/53 et 54/55
ont aussi été comparées directement à leurs originaux, avec
concordance des SHA-256 compressés et décompressés. Les 96 autres
restent des corroborations par les lignes réduites, pas des
vérifications indépendantes de chaque gzip.

Les trois gzip sans ligne réduite ont été contrôlés directement :
52/53 `life-11` (7 440 011), 58/59 `life-02` (7 470 000) et
64/65 `life-35` (7 502 000). Leurs identités et graines de vie
concordent avec le plan; les trois graines figuraient déjà dans
d'autres bras appariés. Au total, 86 originaux ont été relus.
Le [second reçu de transport 58/59](https://github.com/josselin-orta-lab/individual-zero/blob/evidence/i3-stage1-candidate-h-58-59-f60af40c0fcd/src/i3/docs/studies/stage1-candidate-h-development-58-59/evidence/TRANSPORT.json)
indique `worlds_may_have_opened=false` et n'ajoute aucune allocation
observée. Ces résultats sont séparés du panneau 66/67; ni les cas
prévus mais non archivés, ni les cas non réduits ne sont réintégrés.
Aucun essai n'a été rejoué.

### Panneaux Stage 1 44–49 et limite de conservation pour 68/69

Les plans Stage 1 44/45, 46/47 et 48/49 comptent respectivement
24, 24 et 36 cas. Les 44 valeurs entières distinctes ne recoupent
pas F1O : 36 graines vie (7 400 000 à 7 422 011), deux graines
génome (901 et 902) et six graines monde dérivées du catalogue
P2 (2044 à 2049). Les archives exactes
[44/45](https://github.com/josselin-orta-lab/individual-zero/commit/5edfac8c216d73554f69e6de2ab74e37ead90844),
[46/47](https://github.com/josselin-orta-lab/individual-zero/commit/5f244f33e540e1832a6442cd21f5028fae6bc8bb)
et [48/49](https://github.com/josselin-orta-lab/individual-zero/commit/89a36a9186bb9ff89769598baba021f7c79af62a)
conservent 24, 24 et 2 originaux. Les 50 gzip ont été contrôlés :
SHA-256 compressé et décompressé, identité, graine vie enregistrée
et nom du monde concordent avec la ligne réduite et le plan.
Cela représente 25 graines vie observées. Pour 48/49, les deux
originaux partagent la graine 7 420 000. Le troisième bras s'est
arrêté sur une erreur de traitement; il n'est pas compté comme
origine complète.

Pour Stage 2.1 développement 68/69, le calcul isolé du plan
archivé donne 36 cas, 12 blocs et 16 entiers distincts, tous hors
F1O : graines monde 2068/2069, génome 909/910 et 12 graines
vie entre 7 520 000 et 7 522 011. Ce contrôle porte **uniquement
sur le plan**. Les 36 gzip ne sont pas dans `main` et leur copie
n'a pas été retrouvée dans les sources consultées. La
[fiche de conservation](../../../../src/i3/docs/studies/stage2-replay-gate-development-68-69/PACKAGE_CUSTODY.md)
épingle le bundle `i3-etape2-developpement.bundle` au SHA-256
`b37a7c70952520b4c3be780eb67a0e4a244cff0a1fd723813c625ce822514f25`.
Vérifier ce bundle et son manifeste s'ils redeviennent accessibles,
sans régénérer les originaux. Aucun essai n'a été relancé.

### Archives P5a–e

Les cinq gzip versionnés concordent avec les SHA-256 publiés pour
les octets compressés et le JSON décompressé. Les coordonnées et
graines inscrites dans les archives ont été vérifiées comme suit :

| Panneau | Lignes archivées | Graines vie enregistrées | Graines monde dérivées de P2 |
| --- | ---: | --- | --- |
| [P5a](../../../../src/i3/docs/studies/p5a-paid-component-screen/) | 1 152 | 360048–360071 | 30048–30071 |
| [P5b](../../../../src/i3/docs/studies/p5b-paid-readout-heldout/) | 1 152 | 560072–560095 | 30072–30095 |
| [P5c](../../../../src/i3/docs/studies/p5c-paid-score-addends/) | 1 152 | 760096–760119 | 30096–30119 |
| [P5d](../../../../src/i3/docs/studies/p5d-resource-acquisition/) | 24 | 860032–860037 | 2032–2037 |
| [P5e](../../../../src/i3/docs/studies/p5e-full-competition/) | 24 | 860038–860043 | 2038–2043 |

Pour A–C, les 3 456 lignes correspondent aux produits complets
population, bras, emplacement, écologie, répétition et mode.
Chaque panneau a 24 indices monde, 24 empreintes monde distinctes
et des identités génome conformes aux 48 entrées G2 gelées de P3.
Le nombre d'empreintes de traces distinctes est de 1 026, 1 095
et 856, respectivement. Les groupes d'empreintes répétées
(76, 42 et 280) partagent les mêmes coordonnées hors mode. Ces
totaux ne mesurent pas des répétitions indépendantes.

Pour D–E, les deux plans embarqués reproduisent leur empreinte
canonique. Les 48 reçus correspondent à leur indice, écologie,
graine vie, mode et graine de génome G0 (901 ou 902). Toutes les
valeurs entières citées ici sont hors F1O. Les graines monde
numériques proviennent des allocations source et leurs empreintes
des archives. Aucun moteur ni essai n'a été relancé.

### Validation P4b et diagnostics de développement P5b/P5c

Le [JSON original P4b](../../../../src/i3/docs/studies/p4b-paid-outcome-learning/learning-full.json.gz)
décompressé correspond au SHA-256 publié
`688463e4fbb71cb88d57d0cafbe70eb033adeafe8ae8551d42bec58dfa9e395c`.
Ses 576 lignes portent 576 empreintes de trace distinctes.
Les 288 paires normal/shadow-discard conservent le même génome,
le même monde et la même graine vie. Les identités génome recoupent
les 48 entrées G2 gelées. Les 24 indices de validation 24–47
correspondent aux 24 graines vie enregistrées 260024–260047 et aux
24 graines monde 30024–30047 dérivées du plan P2. Aucun recoupement
avec F1O. Les 576 lignes ne sont pas 576 unités expérimentales :
P4b définit quatre populations comme unités.

Les diagnostics de développement P5b et P5c sont distincts des
panneaux archivés ci-dessus. Les plans documentent respectivement
72 et 48 cas, avec graines vie 460020–460025 et 660026–660031,
graines monde P2 2020–2025 et 2026–2031, et génomes G0 901/902.
Ces plages sont hors F1O.

Les journaux historiques confirment que les diagnostics ont été
exécutés en Python 3.11 et 3.12. Pour [P5b](https://github.com/josselin-orta-lab/individual-zero/actions/runs/42202272840),
le code `1021ebe8f62a739077068f8bc237b3248918d710` vérifie 72 lignes
et produit 11 lignes agrégées identiques dans les deux jobs.
Pour [P5c](https://github.com/josselin-orta-lab/individual-zero/actions/runs/42228120893),
le code `14927a1615431b0a402f6b64efa9e64a733ebafb` vérifie 48 reçus
et produit sept lignes agrégées identiques. Les
[extraits de journaux](P5_DEVELOPMENT_CI_EXCERPTS_2026-11-30.txt)
conservent les assertions, révisions et sorties horodatées.
Les JSON individuels étaient écrits dans le répertoire temporaire
des jobs et les deux listes d'artefacts sont vides. Les sources
attestent les allocations prévues; les journaux corroborent
l'exécution et les agrégats, pas les graines de chaque ligne
originale absente. Aucun essai n'a été relancé.
