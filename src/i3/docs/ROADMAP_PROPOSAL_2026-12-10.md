# I3 — proposition de feuille de route de développement (10 décembre 2026)

**Statut : PROPOSÉ (non autoritaire).** Ce document n'est ni un ADR, ni un plan en vigueur, ni une autorisation, ni une revue indépendante. C'est une analyse produite par un agent et soumise à l'arbitrage du propriétaire. Tant qu'il n'est pas arbitré, les autorités restent le [registre](../../../config/engine-registry.json), les ADR acceptés, [DEVELOPMENT_PLAN.md](DEVELOPMENT_PLAN.md), la [matrice de finalisation](FINALIZATION_MATRIX.md) et [ACTIVE_SURFACE.json](../ACTIVE_SURFACE.json).

Il **remplace** la proposition du 12 novembre (`ROADMAP_PROPOSAL_2026-11-12.md`, portée par la PR draft [#1359](https://github.com/josselin-orta-lab/individual-zero/pull/1359), jamais fusionnée). Il ne crée pas de seconde feuille de route : la section 4.10 dit comment il amenderait `DEVELOPMENT_PLAN.md`, le [chemin critique du 12 novembre](STAGE2_AUDIT_DELTA_AND_CRITICAL_PATH_2026-11-12.md) et la matrice de finalisation, puis s'effacerait.

**Base lue :** `main` = `ff640c4388c890962d60713dd96519f50d8ed657` (10 décembre 2026, 08:31 +01:00). Sauf mention contraire, tout chemin cité est lu à ce SHA. Le cadrage de la mission avait été rédigé à `c8b07a8` (12 novembre) : 196 commits séparent les deux (section 1.2). **Exécution :** aucune vie, aucun World, aucun runner scientifique. Ont tourné : `git`, l'API GitHub en lecture, le coordinateur en lecture seule (à HEAD et à `c8b07a8`), le contrôle de navigation et des tests documentaires (section 8). Les extrapolations sont marquées **(hypothèse)**.

## 0. Synthèse pour le propriétaire

**Où en est I3.** I3 est un individu simulé et mortel : il ne perçoit que ce qui l'entoure, apprend de ses propres actes et paie chaque pensée en énergie et en vigilance. C'est la référence choisie pour la suite ; le moteur enregistré comme actif reste I1. L'individu lui-même n'a pas changé depuis le 10 novembre. Depuis le 12 novembre, le projet a testé la lignée, comme le recommandait la proposition précédente : environ 166 000 individus ont vécu pour la science, et 332 000 de plus en répétitions techniques.

**Ce qui est établi**, dans le modèle, dans les trois types de mondes déjà connus, avec une preuve interne non attestée de l'extérieur :

- **Choisir les parents sur leur seule durée de vie allonge la vie des petits-enfants** : +14,5 pas en moyenne sur 32 populations, au moins +8 avec une confiance de 97,5 %. L'effet tient (+8,7, au moins +1,5) quand on donne aux parents tirés au hasard exactement le même nombre d'enfants. C'est la première mesure positive de la thèse centrale du projet : la survie façonne l'inné.
- Sans ce qu'il apprend des effets de ses actes, ou sans sa curiosité innée, il ne survit presque jamais (0 survivant sur 288 contre 84 ; 4 contre 110).

**Ce qui ne l'est pas :**

- **Par quels gènes passe cet avantage.** La curiosité héritée ne se déplace pas de façon reproductible : 9 populations sur 16 vont dans le même sens, il en fallait 13. Échanger les gènes des horizons de prévision ne change rien. Un autre critère, par signes, n'atteint pas non plus son seuil (12 populations sur 16 au lieu de 13).
- **Qu'il sache décider combien penser.** Toujours aucun verdict. Quinze études « F1 » sur la valeur d'une information personnelle payée sont négatives ou non concluantes, sans gain de survie.
- **Qu'il s'adapte à des mondes plus complexes** : aucun monde nouveau n'existe. **Le besoin social** : rien n'existe.

**Un fait nouveau.** Près d'une vie sur deux (17 560 sur 36 864 relues) arrive un jour à court d'énergie pour payer sa plus petite décision, et aucune ne s'en remet : l'individu ne peut plus rien choisir, pas même dormir, et meurt. C'est la question « combien penser » posée par les vies elles-mêmes, et elle n'a jamais été testée.

**Dérive.** La lignée a produit de l'information. Deux lignes en ont produit peu : la série F1, menée sans règle d'arrêt, et depuis le 4 décembre l'outillage de garde d'un lot de développement (16 vies de 24 pas) qui ne teste ni l'achat d'une information ni son effet sur l'acte ou le corps. La dérive est localisée et ne relève d'aucune faute d'autorisation (section 3).

**Les trois prochaines décisions :**

1. **Étape 2** : clore la série F1 et recentrer sur le piège énergétique, avec une seule étude puis l'arrêt, plutôt que poursuivre la ligne « précision avant achat » (DÉC-1 et DÉC-2).
2. **Lignée** : mettre à l'abri **avant le 13 février 2027** les originaux et les génomes sélectionnés, qui expirent avec les artefacts GitHub. Tester ensuite si l'avantage tient dans une première famille de mondes nouvelle, à sources saisonnières (DÉC-3).
3. **Gouvernance** : toute étude nomme la décision qu'elle peut changer et son plafond de coût, et son niveau de garde dépend du niveau de preuve visé (DÉC-4).

Chiffres et sources : section 2. Options, coûts et conséquences : section 6.

## 1. État vérifié

### 1.1 Autorités lues

| Question | Constat à `ff640c4` | Source |
| --- | --- | --- |
| Moteur actif et référence | `active_generation=I1`, `reference_generation=I3` | [engine-registry.json](../../../config/engine-registry.json) |
| Contrat I3 | `status=proposal`, `entrypoints={}`, `activation=NOT_REGISTERED_NOT_EXECUTABLE`, `scientific.gate=not_established` | [engine.json](../engine.json) |
| Référence interne | P1.3 funded-v2. Code de référence inchangé depuis le 10 novembre : [mind.py](../modules/mind.py) (`a74d72f`), [life.py](../runtime/life.py) (`ada4546`), [body.py](../modules/body.py), [world.py](../modules/world.py) et [genome.py](../modules/genome.py) (`294d016`) | `git log -1` par fichier |
| Étape 1 | close négative ; `beta_u` reconnu comme disposition innée (option B) | [ADR-0018](../../../docs/decisions/ADR-0018-i3-cloture-etape-1.md) §5 |
| Étape 2 | `NOT_ISSUED/HOLD_NO_VERDICT`, arbitrage C01 interne sans relecteur obligatoire | [ADR-0021](../../../docs/decisions/ADR-0021-i3-stage2-internal-hold-no-verdict.md), [disposition C01](STAGE2_C01_INTERNAL_DISPOSITION_2026-11-13.md) |
| Nouvelles expériences | autorisées par le propriétaire, chacune sous un manifeste propre figé avant exposition ; preuves `INTERNAL_PROSPECTIVE_NOT_EXTERNALLY_ATTESTED` | [ADR-0022](../../../docs/decisions/ADR-0022-i3-owner-authorizes-prospective-experiments-internal-evidence.md) |
| Délégation aux agents | ingénierie, tests sans World, réduction d'archives, documentation, intégration | [ADR-0020](../../../docs/decisions/ADR-0020-i3-owner-selected-development-reference.md) §4-§5 |
| I2 | archivé sur place ; source de leçons seulement, jamais une dépendance | [ADR-0023](../../../docs/decisions/ADR-0023-i2-archived-in-place-i3-context-focus.md), [ADR-0001](../../../docs/decisions/ADR-0001-strict-generation-autonomy.md) |
| Disposition courante des étapes | matrice du 4 décembre, complétée jusqu'au 9 décembre | [FINALIZATION_MATRIX.md](FINALIZATION_MATRIX.md) |

**Lecture effectuée.** Dans l'ordre d'[AGENTS.md](../../../AGENTS.md) : [navigation](../../../docs/engineering/AGENT_NAVIGATION.md), registre, [AGENTS.md d'I3](../AGENTS.md), [STATUS.md](STATUS.md), [ACTIVE_SURFACE.md](ACTIVE_SURFACE.md) et sa version JSON, [README.md](README.md), [DEVELOPMENT_PLAN.md](DEVELOPMENT_PLAN.md) et son [historique](DEVELOPMENT_PLAN_HISTORY_2026-11-16.md) (étapes et familles), [SPECIFICATION.md](SPECIFICATION.md), [TEST_PLAN.md](TEST_PLAN.md), les ADR-0014 à 0023, l'[audit complet](STAGE2_COMPLETION_AUDIT_AND_ROADMAP_2026-11-11.md), son [addendum post-E3](STAGE2_POST_E3_AUDIT_ADDENDUM_2026-11-11.md), le [chemin critique du 12 novembre](STAGE2_AUDIT_DELTA_AND_CRITICAL_PATH_2026-11-12.md), la [revue C01 interne](STAGE2_C01_INTERNAL_FUTILITY_REVIEW_2026-11-12.md), sa [disposition](STAGE2_C01_INTERNAL_DISPOSITION_2026-11-13.md), l'[audit après partage des coûts](STAGE2_POST_COST_SPLIT_AUDIT_AND_CRITICAL_PATH_2026-11-12.md), les rapports cités en section 2 et le document de #1359. Lus partiellement : `STATUS_HISTORY_2026-11-16.md` (tête), les rapports F1 (par la matrice et `ACTIVE_SURFACE.md`), les rapports R2.x (en-têtes). L'historique des PR n'a servi qu'à compter (section 3).

### 1.2 État vivant de GitHub

Relevé le 10 décembre 2026 entre 07:35 et 08:00 UTC, par l'API GitHub en lecture.

| Élément | Constat |
| --- | --- |
| HEAD de `main` | `ff640c4`, PR #1582 fusionnée le 10/12 à 07:31 UTC. Le cadrage citait `c8b07a8` (12/11, 23:23 +01:00) : **196 commits, 535 fichiers, +84 608 / −3 846 lignes** depuis. |
| CI sur le SHA exact | **Aucun contrôle attaché** à `ff640c4` (0 check run, statut combiné sans contexte). L'arbre de `ff640c4` (`5132a5e`) est identique à celui de la tête de PR `45b8aca`, testée par le [run 48427575126](https://github.com/josselin-orta-lab/individual-zero/actions/runs/48427575126) : jobs `I3 software` PASS sous Python 3.11 et 3.12, **2 134 tests** chacun (31 et 48 ignorés), 21 autres jobs ignorés. C'est une preuve logicielle seulement. |
| Issues et PR ouvertes | 30 : 27 issues et 3 PR, toutes draft (#1309, #1359, #1537). |
| Issues demandées | #1062, #1226, #1276, #1283, #1331, #1339, #1026, #1054 et #1060 sont **toutes ouvertes**. Dernières mises à jour : #1339 le 5/12 ; #1062 et #1331 le 13/11 ; #1276 et #1283 le 12/11 ; #1226 le 11/11 ; #1054 le 7/11 ; #1026 et #1060 le 6/11. |
| PR #1309 | **ouverte, draft, non fusionnée**, tête `a8682ec`, inchangée depuis le 12/11. Conception d'étape 2.1, sans implémentation. |
| PR #1359 | draft, porte la proposition précédente ; inchangée depuis le 13/11. |
| PR #1537 | draft du 1/12, seconde répétition F1O ; F1O a été consommé le même jour et clos ([#1531](https://github.com/josselin-orta-lab/individual-zero/issues/1531)). |
| Autres issues actives | [#1547](https://github.com/josselin-orta-lab/individual-zero/issues/1547) (ligne DEV « retour », 9/12), [#1479](https://github.com/josselin-orta-lab/individual-zero/issues/1479) (cognition graduée sous contrainte d'énergie, 21/11), [#1478](https://github.com/josselin-orta-lab/individual-zero/issues/1478) (coût nominal du sommeil, 20/11), [#1463](https://github.com/josselin-orta-lab/individual-zero/issues/1463) (conservation de Stage8-E2, 6/12), #1395 et #1414 (ouvertes administrativement). |

### 1.3 Coordinateur : écart consigné

- **À `c8b07a8`**, relancé dans un arbre de travail temporaire en lecture seule, puis supprimé : seules les questions I1-L3 et I2-H1 à H3 sont listées, et la recommandation est « Implement isolated I2 integrated WorldBody and first-person learning prototype ». Le constat du cadrage est confirmé.
- **À `ff640c4`**, `python tools/research_coordinator.py recommend` route désormais I3, mais par une seule proposition codée en dur : « I3 R2: native identity and independently anchored M11 engineering ». Son texte demande de ne jamais ouvrir de World scientifique (« Never open scientific Worlds », fonction `i3_review_recommendation` de [research_coordinator.py](../../../tools/research_coordinator.py)). Le fichier [research-program.json](../../../config/research-program.json) ne contient **aucune** question I3 et liste encore I2-H1 à H3, alors qu'I2 est archivé.
- **Je ne suis pas cette recommandation.** Elle ignore l'ADR-0022 et les quelque 166 000 vies scientifiques déjà produites. De toute façon, une recommandation n'est jamais une autorisation. Le chantier FR-F1 propose de combler l'écart.

### 1.4 Divergences entre documentation, code et état vivant

1. **Le cadrage de la mission est périmé.** Il décrit l'étape 6 légère comme « jamais exercée ». Elle a été exécutée le 15 novembre et close négative. Les ADR-0021, 0022 et 0023 ont été acceptés depuis.
2. **Le coordinateur contredit l'ADR-0022** (section 1.3).
3. **Le manifeste machine ne décrit plus le travail courant.** [ACTIVE_SURFACE.json](../ACTIVE_SURFACE.json), mis à jour le 15/11, garde `current_stage = "2.1 replay gate"`. Sa liste `active_science` ne contient que des fichiers de l'étape 2.1, et ses drapeaux globaux (`fresh_lived_worlds_allowed`, `all_new_worlds_currently_authorized`) sont à `false`. Ce n'est pas une contradiction de règle : sous l'ADR-0022, chaque étude porte son propre manifeste. Mais aucune campagne 6 à 8 n'y figure.
4. **Les trois surfaces « courantes » ne datent pas du même jour.** [STATUS.md](STATUS.md) s'arrête au 20/11 et ne mentionne ni la série F1 ni la ligne DEV. [ACTIVE_SURFACE.md](ACTIVE_SURFACE.md) liste la série F1. La [matrice](FINALIZATION_MATRIX.md) va jusqu'au 9/12.
5. **Les numéros d'étape ont divergé du plan.** [DEVELOPMENT_PLAN.md](DEVELOPMENT_PLAN.md) définit les étapes 0 à 6. Le dépôt exécute des campagnes « Stage7 » et « Stage8-A à F1O » qui n'y figurent pas. La série Stage8-F1 traite une question d'étape 2 (valeur d'une information ou d'un calcul payés) sous une étiquette d'étape 8. L'issue maîtresse de l'étape 2, [#1062](https://github.com/josselin-orta-lab/individual-zero/issues/1062), n'a reçu aucun de ses résultats : son dernier commentaire date du 13/11.
6. **Un contrat physique incohérent reste ouvert.** `ACTION_COSTS["dormir"] = 0.25` est déclaré dans [body.py](../modules/body.py) (ligne 21), mais `transition` ne débite jamais ce coût pour `dormir` (lignes 189 à 196). C'est l'issue #1478.
7. **Des gènes restent sans expression**, comme à la date de #1359. `omega`, `temperament.affiliation` et `temperament.reward_sensitivity` sont tirés et mutés ([genome.py](../modules/genome.py)), mais `Mind` ne les lit pas ([mind.py](../modules/mind.py), lignes 116 à 118). κ n'est pas un gène.
8. **Deux verdicts n'ont pas de rapport dans le dépôt.** Les 16 contrastes et les sentinelles de Stage6-light ne sont consignés que dans un commentaire de [#1395](https://github.com/josselin-orta-lab/individual-zero/issues/1395) (16/11) et dans les artefacts du run. Le verdict froid de F1O n'existe que dans la matrice, dans #1531 et dans deux releases. Les artefacts Actions expirent entre le 13 et le 17 février 2027.
9. **Les commits de `main` ne portent aucun contrôle** : la CI I3 ne tourne que sur `pull_request` ([workflow](../../../.github/workflows/i3-proposal-checks.yml)). L'arbre de HEAD est néanmoins identique à une tête de PR testée (section 1.2).
10. **Deux PR draft sont obsolètes** : #1359, dépassée par ce document, et #1537, répétition d'une étude déjà consommée.

### 1.5 Ce qu'est devenue la proposition du 12 novembre (#1359)

| Élément de #1359 | Devenu | Source |
| --- | --- | --- |
| RP-A1, arbitrage C01 interne | fait le 13/11 : `HOLD_NO_VERDICT` | [disposition C01](STAGE2_C01_INTERNAL_DISPOSITION_2026-11-13.md) |
| RP-A2, décision de fin d'étape 2 | fait : ADR-0021 et son addendum C07 | [ADR-0021](../../../docs/decisions/ADR-0021-i3-stage2-internal-hold-no-verdict.md) |
| RP-A3, une seule source distincte, sans World | poursuivi sous l'étiquette Stage8-F1 : 15 études, sans règle d'arrêt globale | [matrice](FINALIZATION_MATRIX.md), registre F1 |
| RP-A4, chaîne causale vivante | non fait : F1K à F1O sont de petits tirs uniques, pas la chaîne C03 à C06 | idem |
| RP-B0, lecture des génomes de P3 | fait | [résultat descriptif](studies/stage6-light-preparation/P3_GENE_SHIFT_DESCRIPTIVE_RESULTS_2026-11-13.md) |
| RP-B1 et RP-B2, étape 6 légère | faits (Stage6-light, négatif), puis prolongés par Stage7 et Stage8 | section 2 |
| RP-B3, étape 6 complète | non fait | — |
| RP-C1 à RP-C3, mondes plus complexes | non faits | — |
| RP-D1, R1, R2 et M11 hors hôte | R2.4 à R2.11 et correctifs locaux faits ; M11 hors hôte non fait | matrice, #1339 |
| RP-E1 et RP-E2, besoin social | non faits | — |
| RP-F1, coordinateur | partiel : route I3 codée en dur, aucune question I3 | section 1.3 |
| RP-F2, surfaces d'entrée | partiel : `STATUS.md` raccourci (ADR-0023), manifeste non suivi | section 1.4 |
| RP-F3, règle d'entrée | non fait | — |
| Décisions 1 à 3 de #1359 (relecteur, avancer sous `HOLD`, lignée courte) | tranchées : la première par le propriétaire le 13/11, les deux autres par l'ADR-0022 | ADR-0021, ADR-0022 |
| Décisions 4 et 5 de #1359 (besoin social, partage) | non tranchées ; reprises ici en DÉC-6 et DÉC-7 | — |

## 2. Inventaire des preuves

### 2.1 Tableau

Classement : **ÉTABLI**, **RÉFUTÉ SUR CANDIDAT OU CRITÈRE FIGÉ**, **NON OBSERVÉ**, **NON ÉMIS**. Les quatre verdicts du dépôt sont notés T (technique), E (expérimental), S (scientifique) et Tr (transition). Aucun résultat négatif ou nul n'est réinterprété : les chiffres sont ceux des rapports d'origine. Toutes les preuves vivantes de cette période sont internes (ADR-0022 §6).

| # | Objet | Classement | T / E / S / Tr | Source |
| --- | --- | --- | --- | --- |
| 1 | Substrat : corps à cinq canaux, pensée payée avant l'acte, mort irréversible, perception locale, rejeu exact | **ÉTABLI** (technique) | T : 2 134 tests PASS sous 3.11 et 3.12, arbre identique à HEAD. S : aucun, ce sont des tarifs simulés. Tr : substrat v2 en vigueur. | [SPECIFICATION.md](SPECIFICATION.md), [COGNITIVE_FUNDING.md](COGNITIVE_FUNDING.md) |
| 2 | P1.3 funded-v2 comme référence | **ÉTABLI** (porte préenregistrée) | E : porte G2e sous l'ADR-0015. S : adoption, sans GO général. Tr : référence retenue, code inchangé depuis le 10/11. | [G2e](studies/g2e-p13-v2/RESULTS.md) |
| 3 | Dépendance aux effets appris de ses propres actes | **ÉTABLI**, borné | E : préenregistré, quatre populations. P4b 84/288 contre 0/288 ; P5a 112/288 contre 0/288 ; P5b 98/288 contre 0/288. S : borné au modèle et à F0. | [P4b](studies/p4b-paid-outcome-learning/RESULTS.md), [P5a](studies/p5a-paid-component-screen/RESULTS.md), [P5b](studies/p5b-paid-readout-heldout/RESULTS.md) |
| 4 | Dépendance à la curiosité innée | **ÉTABLI**, borné | E : P5c, 110/288 contre 4/288 sans curiosité. Tr : disposition innée reconnue (option B). | [P5c](studies/p5c-paid-score-addends/RESULTS.md) |
| 5 | Étape 1 : remplacer les termes du concepteur par une valeur d'information en détresse prédite | **RÉFUTÉ SUR CANDIDATS FIGÉS** | Tr : étape close négative, P1.3 conservé. | [ADR-0018](../../../docs/decisions/ADR-0018-i3-cloture-etape-1.md), [Candidate-J](studies/stage1-candidate-j-software-falsifier/RESULTS.md) |
| 6 | Étape 2.1 : capacité logicielle de la porte de rejeu | **ÉTABLI** (technique) | T : `REPLAY_GATE_CAPACITY_SHOWN`, R3 non discriminant. S : aucun. | [résultat logiciel](studies/stage2-replay-gate-software/RESULTS.md) |
| 7 | Étape 2.1 : vies de développement (80/81, B1, trois bras, contenu, décision suivante) | **NON ÉMIS** | E : exploratoire, interventions distinctes, jamais agrégées. S : non-infériorité non établie. | [chemin critique du 12/11](STAGE2_AUDIT_DELTA_AND_CRITICAL_PATH_2026-11-12.md) §E0 |
| 8 | E1, E3, lecture résiduelle payée | **RÉFUTÉ SUR CANDIDATS FIGÉS** | 0 commande native modifiée sur 12 contextes (E1), sur 2 (E3), sur 4 paires (lecture résiduelle). | [E1](studies/stage2-replay-gate-selected-design/NATIVE_OPTION_SET_DEPTH_DECISION_RESULTS_2026-11-11.md), [E3](studies/stage2-replay-gate-selected-design/E3_NATIVE_PAID_BRANCH_DELIVERY_RESULTS_2026-11-11.md), [lecture résiduelle](studies/stage2-replay-gate-selected-design/STAGE2_PAID_RESIDUAL_UNCERTAINTY_NATIVE_DECISION_RESULTS_2026-11-12.md) |
| 9 | Série F1 : parité exacte du calcul payé et apprentissage payé (F1B, F1C, F1J) | **ÉTABLI** (technique, local) | T : F1B 8/8 et F1J 16/16 paires à facture égale ; apprentissage post-action réellement payé (F1C). S : aucun. | [matrice, registre F1](FINALIZATION_MATRIX.md) |
| 10 | Série F1 : effet d'un contenu personnel payé sur l'acte ou le corps (F1D à F1H, F1L à F1O) | **RÉFUTÉ SUR CANDIDATS FIGÉS** | F1D et F1E : commande inchangée. F1F : 1/8. F1G : 0/8 et 0/8. F1H : survie égale à T12. F1L : aucun avantage à T60. F1M : 0/64. F1N : 1/48. F1O : gain d'erreur −0,474 pour un seuil de +0,10. Aucun gain de survie dans la série. | idem et [rapports F1](../../../docs/research/studies/stage8f1-paid-microdecision/) |
| 11 | Série F1 : F1I et F1K | **NON ÉMIS** | `INCONCLUSIVE_COST_GATE` ; `INCONCLUSIVE_NO_REAL_SURCHARGE`. | idem |
| 12 | Verdict scientifique de l'étape 2 | **NON ÉMIS** | `NOT_ISSUED/HOLD_NO_VERDICT`. La série F1 n'est pas rattachée au dossier #1062. | [ADR-0021](../../../docs/decisions/ADR-0021-i3-stage2-internal-hold-no-verdict.md) |
| 13 | Sélection par la persistance : vie moyenne G2, sélectionnés moins parents uniformes (Stage8-A) | **ÉTABLI**, borné à F0 | E : prospectif, 32 populations, 23 040 vies scientifiques. +14,49 pas, borne unilatérale +7,99, 23 populations sur 32 favorables. Audit en lecture seule par un code distinct du générateur. S : `STAGE8A_MEAN_PERSISTENCE_ADVANTAGE_F0`, interne. | [résultat 8-A](studies/stage8-mean-persistence/STAGE8A_PROSPECTIVE_SCIENTIFIC_RESULT_2026-11-17.md) |
| 14 | Même effet contre un témoin à multiplicité parentale appariée (Stage8-C, S−M) | **ÉTABLI**, borné à F0 | E : 32 populations, 32 256 vies scientifiques. +8,68 pas, borne +1,47, 22 sur 32. S : `STAGE8C_G2_SCORE_IDENTITY_ADVANTAGE_F0`, interne. | [résultat 8-C](studies/stage8-parent-concentration/STAGE8C_PROSPECTIVE_SCIENTIFIC_RESULT_2026-11-19.md) |
| 15 | Persistance héritée, critère de signes à 13 sur 16 (Stage7) | **RÉFUTÉ SUR CRITÈRE FIGÉ** | 12 positives, 4 négatives : `PERSISTENCE_G2_NO_REPRODUCIBLE_ADVANTAGE_F0`. Ne contredit pas la ligne 13, dont l'estimand est différent. | [protocole](studies/stage7-persistence/STAGE7_PERSISTENCE_PROTOCOL_2026-11-16.md), [ACTIVE_SURFACE.md](ACTIVE_SURFACE.md) |
| 16 | Déplacement directionnel de `beta_u_eff` sous sélection (Stage6-light) | **RÉFUTÉ SUR CRITÈRE FIGÉ** | 9 positives, 7 négatives (seuil 13 sur 16) ; contraste moyen descriptif +0,094. Sentinelles : ω 9+/7−, `affiliation` 12+/4−, `reward_sensitivity` 5+/11−. | [méthode](studies/stage6-light-preparation/STAGE6_LIGHT_PROTOCOL_METHOD_V1_2026-11-13.md), #1395 (16/11) |
| 17 | Interaction entre sélection et écologie (Stage8-B) | **NON OBSERVÉ** | p = 0,65777 pour un seuil de 0,025. Les contrastes par famille publiés sont descriptifs. | [résultat 8-B](studies/stage8-ecology-interaction/STAGE8B_PROSPECTIVE_SCIENTIFIC_RESULT_2026-11-17.md) |
| 18 | Rôle causal du bloc `gamma1..3` (Stage8-E2) | **RÉFUTÉ SUR CRITÈRE FIGÉ** | Différence de différences −0,0907 pas, IC à 97,5 % [−4,589 ; +4,408], 31+/33−. Ni effet ni équivalence établis. | [résultat 8-E2](../../../docs/research/studies/stage8e2-gamma-block/STAGE8E2_PROSPECTIVE_SCIENTIFIC_RESULT_2026-11-20.md) |
| 19 | Gènes porteurs de l'avantage de persistance | **NON OBSERVÉ** | 8-D et 8-E1 : descriptions post hoc (diversité r = −0,06 ; 31 gènes, aucune causalité). | [8-D](studies/stage8-parent-concentration/STAGE8D_POSTHOC_GENOMIC_DIVERSITY_RESULT_2026-11-19.md), [8-E1](studies/stage8-parent-concentration/STAGE8E1_POSTHOC_GENE_ASSOCIATIONS_RESULT_2026-11-19.md) |
| 20 | Piège énergétique de la décision minimale | **ÉTABLI** (descriptif) | E : 17 560 vies G2 sur 36 864 ont un premier `NO_PROCESSING_BUDGET` ; aucune ne retrouve une action financée ; aucun premier refus avant le pas 21. S : aucune causalité. | [8-E3C](../../../docs/research/studies/stage8e3c-first-energy-gate/STAGE8E3C_ORIGINAL_TEMPORAL_RESULT_2026-11-20.md), [8-E3D](../../../docs/research/studies/stage8e3d-energy-ledger/STAGE8E3D_NATIVE_ENERGY_BALANCE_RESULT_2026-11-20.md) |
| 21 | Généralisation hors F0 (familles F1 à F5) | **NON OBSERVÉ** | Aucun générateur : `worldgen.FAMILIES` vaut `("dev", "E", "R")`. | [worldgen.py](../lab/worldgen.py) |
| 22 | Individualité acquise (#1026) et question P5d (#1054) | **NON OBSERVÉ** | Inchangé depuis le 7/11. | [plan historique](DEVELOPMENT_PLAN_HISTORY_2026-11-16.md), étape 0 |
| 23 | Autres individus (F6) et besoin social | **NON OBSERVÉ** | `World` ne porte qu'un corps. | [world.py](../modules/world.py), [ADR-0016](../../../docs/decisions/ADR-0016-i3-generalization-without-imposed-rules.md) §6 |
| 24 | Release du moteur natif (R0 à R5) | **NON ÉMIS** | R0 fait. R1 en laboratoire. R2 local démontré, M11 indépendant non démontré : un retour arrière cohérent de tous les magasins est accepté. R3 et R4 non démontrés. R5 non autorisé. Jamais une preuve scientifique. | [ADR-0020](../../../docs/decisions/ADR-0020-i3-owner-selected-development-reference.md), [matrice](FINALIZATION_MATRIX.md) |
| 25 | Conservation des originaux | **NON ÉMIS**, partiel | Stage6-light et Stage7 : trois ZIP scientifiques chacun, copiés vers une destination privée puis restaurés et vérifiés le 4/12. Stage8-E2 : G0 restaurés. Stage8-A, -B et -C (9 ZIP, 9,34 Go) et Stage8-E2 G1-G2 (6 ZIP) : non sauvegardés. Échéances du 13 au 17 février 2027. | [matrice](FINALIZATION_MATRIX.md), section Conservation |

### 2.2 Statut des gènes ω, κ et `beta_u`

| Gène | Dans le génome v4 | Exprimé par P1.3 | Ce qui est montré | Statut |
| --- | --- | --- | --- | --- |
| ω (`omega`) | oui, bornes [−1 ; 1], tiré symétriquement et muté | **non** ; seuls des candidats d'étape 1 archivés le lisent | Sentinelle neutre de Stage6-light : 9+/7− | Porté mais silencieux, de fait un marqueur neutre. Son déplacement par la sélection n'aurait pas de sens tant qu'il n'est pas exprimé. |
| κ | **non** ; annoncé pour un « genome v5 » jamais adopté. Le `kappa0` de `Mind` vaut `0,05 × (1 + exploration)` ([mind.py](../modules/mind.py), ligne 118) | non | Rien : J1 à J4 n'ont jamais été évalués | Non testable sans rouvrir l'étape 1, ce que l'ADR-0018 §5 exclut. |
| `beta_u` | oui, bornes [0 ; 2] | **oui** : `beta_u_eff = beta_u × (1 + 0,5 × exploration)` ([mind.py](../modules/mind.py), ligne 116) | Indispensable à la survie (P5c). Pas de déplacement concordant sous sélection (Stage6-light). Corrélation post hoc de `exploration` avec l'avantage S−M : −0,32 (8-E1, descriptif). | Disposition innée reconnue (option B de l'ADR-0018). Forme donnée par le concepteur, poids héritable ; sélection non démontrée. |
| `affiliation`, `reward_sensitivity` | oui | non | Sentinelles : 12+/4− et 5+/11− | Sans effet. Le sort d'`affiliation` est à trancher par FR-E1. |
| `gamma1..3` | oui | oui (horizons) | Échange réciproque sans effet démontré (8-E2) | Non démontré comme porteur de l'avantage. |

### 2.3 La thèse centrale après les campagnes 6 à 8

L'ADR-0018 recommandait de vérifier si la sélection par persistance déplace ω, κ et `beta_u`. Sur la référence, seul `beta_u` pouvait l'être : le test a eu lieu et n'a pas montré de déplacement concordant. La thèse de l'ADR-0014 a ensuite été exercée sur la persistance elle-même. Elle est soutenue, de façon bornée à F0 et interne, par 8-A et 8-C. Le critère de signes de Stage7 ne l'est pas, et le mécanisme héritable reste inconnu.

Une précaution de lecture s'impose à l'échelle du programme. Le critère de moyenne de 8-A a été choisi après le résultat de Stage7, sur des populations neuves et avec un préenregistrement. Le résultat de 8-A vaut donc pour lui-même. C'est pourtant la seconde tentative sur la même thèse, et toute présentation externe doit le dire.

## 3. Diagnostic de dérive

### 3.1 Faits mesurés

| Mesure | Fenêtre du cadrage `8c7b9a4..c8b07a8` | Depuis le cadrage `c8b07a8..ff640c4` | Source |
| --- | --- | --- | --- |
| Commits | 24 | 196 | `git rev-list --count` |
| Fichiers et lignes | 51 fichiers, +4 960 | 535 fichiers, +84 608 / −3 846 | `git diff --shortstat` |
| Études | 11 études d'ingénierie ou post hoc de l'étape 2, toutes `NOT_ISSUED` (13 jusqu'à `ff4cad2`, selon #1359 §3.2) | 3 études de plus sur l'étape 2 et un audit (12/11) ; 15 études Stage8-F1 ; 6 campagnes prospectives de lignée ; des relectures post hoc (8-D, 8-E1, 8-E3A à 8-E3D) | #1359 §3.2, [matrice](FINALIZATION_MATRIX.md) |
| Code de la référence | inchangé | inchangé | `git log` |
| Vies natives | aucune vie scientifique | ≈ 165 888 scientifiques et ≈ 331 776 de répétition technique | somme calculée à partir des rapports de la section 2 |

Les chiffres du cadrage (24 commits, 51 fichiers, +4 960 lignes) sont **confirmés**. Répartition depuis `c8b07a8`, par chemin : `tools/` +23 082 lignes (79 fichiers), `tests/` +19 087 (130), `src/i3/lab/` +15 348 (67), `docs/research/` +8 251 (72), `src/i3/docs/` +7 606 et −2 786 (97), `archive/` +5 299 (25), `.github/` +4 798 et −829 (32). Seuls 3 modules de `src/i3/modules/` ont été ajoutés (+242 lignes), sans modification de la référence. `src/i3/runtime/` compte +233 et −32 lignes, toutes dans la session d'ingénierie.

**Surface à maintenir.** Entre `c8b07a8` et HEAD, `src/i3/lab/` passe de 120 à 186 modules (42 222 lignes), `tests/i3/` de 168 à 275 fichiers (43 633 lignes), `tools/` de 79 à 156 scripts, dont 72 scripts `stage8*` (22 029 lignes). Les workflows passent de 69 à 98, dont 30 pour I3 contre 1. Le cœur de l'individu (`mind`, `body`, `world`, `genome`) compte 2 029 lignes.

**CI.** Le 13/11, la suite I3 comptait 1 449 tests, exécutés en 162 à 197 secondes par interpréteur ([run 43515184819](https://github.com/josselin-orta-lab/individual-zero/actions/runs/43515184819)). Le 9/12, elle compte 2 134 tests, exécutés en 446 à 485 secondes ([run 48427575126](https://github.com/josselin-orta-lab/individual-zero/actions/runs/48427575126)). 266 exécutions de ce workflow ont eu lieu entre le 13/11 et le 10/12.

### 3.2 Évaluation par ligne de travail

Les commits sont classés par mots-clés de leur sujet, et les lignes par motifs de chemin. Les deux classements sont approximatifs, à quelques unités près (méthode en section 8).

| Ligne | Période | Commits | Lignes ajoutées | Vies natives | Information de bout en bout | Lecture |
| --- | --- | ---: | ---: | ---: | --- | --- |
| Stage6-light et Stage7 | 13 au 16/11 | 22 | ≈ 10 900 | 69 120, dont 23 040 scientifiques | **Oui** : deux négatifs sur critère figé | Pas de dérive. C'est la correction que recommandait #1359. |
| Stage8-A, -B, -C, -E2 (prospectifs) ; -D, -E1, -E3A à -E3D (lecture seule) | 16 au 20/11 | 38 | ≈ 18 200 | 428 544, dont 142 848 scientifiques | **Oui** : deux positifs bornés (8-A, 8-C), deux critères non atteints (8-B, 8-E2) ; 8-E3C révèle le piège énergétique | Pas de dérive. Les relectures post hoc sont utiles mais doivent rester bornées. |
| R2 et M11 (axe release) | 13/11, puis 1 au 8/12 | 37 | ≈ 5 500 | 0 | Sans objet (axe release) | Rendement décroissant : la boucle locale, TLS ou mTLS ne peut pas établir l'indépendance (domaine C). Bloqué par une décision d'infrastructure (DÉC-5). |
| Série Stage8-F1 (F1 à F1O) | 20/11 au 1/12 | 44 | ≈ 35 200 | quelques centaines, en DEV et en tirs uniques | **Faible** : négatifs et non-concluants successifs, sans gain de survie | **DRIFT DETECTED** |
| Ligne « retour DEV » (#1547) | 4 au 10/12 | 27 | ≈ 4 300 | 0 : lot figé, non consommé | **Nulle à ce jour**, par construction | **DRIFT DETECTED** |
| Gouvernance, documentation, CI, archives | 12/11 au 6/12 | 22 | — | 0 | Sans objet | Utile : ADR-0021 à 0023, compaction des surfaces d'entrée. |
| Études d'étape 2 après la revue C01 : trois études et un audit | 12/11 | 6 | — | 0 | Non | Dérive déjà constatée par #1359. |

**Série F1.** Elle part d'une observation vécue, le piège énergétique de 8-E3C (voir le [contrat F1](../../../docs/research/studies/stage8f1-paid-microdecision/STAGE8F1_DEVELOPMENT_ONLY_PAID_MICRODECISION_2026-11-20.md)). Puis elle glisse vers d'autres questions : l'effet du contenu d'une mémoire payée sur la commande suivante, la valeur corporelle de ce contenu, enfin la précision d'une prévision d'erreur personnelle. Son prototype de décision allégée (`stage8f1_paid_microdecision_mind.py`) n'a jamais été admis dans `run_life`. La question de départ, savoir si une décision moins chère évite le piège dans des vies réelles, n'a donc jamais été testée. Chaque étude a été préenregistrée, et chaque négatif a été conservé : la discipline de preuve est exemplaire. En revanche, la série n'avait pas de règle d'arrêt globale, et chaque négatif a ouvert une variante. C'est le schéma que l'ADR-0018 nommait déjà pour l'étape 1 : « chaque échec produit un nouveau candidat ». F1O reprend en outre la famille de source « erreurs de prévision personnelles », que l'ADR-0021 §4 désignait comme déjà exposée. Elle l'a fait sur 48 racines neuves et gelées, ce qui respecte la lettre de la règle de réouverture.

**Ligne « retour DEV ».** Son [manifeste figé](../../../docs/research/studies/i3-return-geometry-dev-v2/README.md) dit lui-même que le lot est « coverage engineering, not a test of predictive improvement, voluntary cognitive purchase or adaptive value ». Ce lot de 16 unités de 24 pas, soit 384 pas moteur au plus, a reçu une garde de niveau confirmatoire : une référence Git à création unique, trois releases immuables et une revue d'exclusion de 200 804 graines. Il ne peut décider que la poursuite d'une ligne d'au moins quatre étapes : couverture, puis précision locale, dernier bit, âge, et seulement ensuite un protocole d'achat. Aucune de ces étapes n'atteint la chaîne acte, puis corps (voir la [matrice](FINALIZATION_MATRIX.md), points de reprise DEV). Le gel du manifeste a été demandé par le propriétaire le 9/12 ([#1547](https://github.com/josselin-orta-lab/individual-zero/issues/1547)).

### 3.3 Délégation de l'ADR-0020 et autorisation de l'ADR-0022

Chaque acte est couvert, soit par l'ADR-0020 §4 (ingénierie, tests sans World, réduction d'archives, documentation), soit par l'ADR-0022 (expériences prospectives sous manifeste). **Il n'y a donc aucune faute d'autorisation.** Le critère d'[AGENTS.md](../../../AGENTS.md) porte cependant sur l'information produite, pas sur la permission.

Deux constats aggravent la dérive :

1. **La garde a regonflé.** Le 15/11, le projet avait lui-même signalé une dérive de garde, après les reçus synthétiques #1396 à #1405 ([historique](STATUS_HISTORY_2026-11-16.md), entrée du 15/11). Le propriétaire l'avait tranchée par l'ADR-0022 (« les preuves externe réelle ne sont pas nécéssaire »). Trois semaines plus tard, une garde de niveau confirmatoire réapparaît, cette fois interne, pour un lot DEV.
2. **Aucun outil ne pouvait arrêter la série.** Trois causes probables **(hypothèse)** : aucune règle d'entrée ne demande de nommer la décision qu'une étude peut changer (RP-F3 n'a jamais été adopté) ; le coordinateur et le manifeste, figés au 15/11, ne disent rien de la lignée ; le « prochain lot » de la matrice enchaîne des étapes préparatoires sans règle de décision.

### 3.4 Ce que la période a réellement appris

- **La sélection par la seule persistance agit en F0**, à petite échelle (8-A, 8-C). Elle n'est pas expliquée par la seule concentration des parents.
- **Aucun gène connu ne porte l'effet** à lui seul (6-light, 8-E2). Les associations restent descriptives (8-D, 8-E1).
- **Près d'une vie sur deux finit dans un verrou énergétique** (8-E3C). Deux lectures du code l'éclairent. Le forfait minimal de décision (`CognitiveWork(cycles=3, memory_items=slots)`, [mind.py](../modules/mind.py), lignes 995 à 1008) croît avec la mémoire accumulée. L'inaction (`World.step(None)`) ne restaure pas l'énergie ([body.py](../modules/body.py), `transition`). Leur rôle causal dans le verrou n'est pas établi **(hypothèse)**.
- **À coût égal, le contenu d'une mémoire personnelle change rarement la commande suivante** (F1E, F1F, F1G). Quand il la change, aucun gain de survie ne suit (F1J à T30, F1M, F1N).
- **Les transports à tir unique sont fiables** : toutes les campagnes prospectives ont réussi à leur première tentative.

### 3.5 Conclusion et recommandation

**DRIFT DETECTED**, au sens d'AGENTS.md, **localisée** à deux lignes : la série Stage8-F1 et la garde de la ligne « retour DEV ». C'est une dérive d'information, pas une violation d'autorisation. La lignée n'est pas concernée. Je recommande cinq mesures concrètes :

1. **Clore la série F1.** Ne pas ouvrir de F1P, et consigner ses quinze issues dans le dossier de l'étape 2 (FR-A0).
2. **Avant de consommer le lot « retour DEV », nommer la décision qu'il peut changer**, avec sa règle. À défaut, le mettre en attente sans rien construire de plus (DÉC-1).
3. **Adopter une règle d'entrée et des paliers de garde** proportionnés au niveau de preuve (FR-F2, DÉC-4).
4. **Rediriger l'effort délégué** vers la conservation des originaux (FR-B0, échéance le 13 février 2027), le contrat de la famille F2 (FR-C1), le transfert de la lignée (FR-B1) et le piège énergétique (FR-A1).
5. **Ne pas produire de nouvel audit de l'étape 2.** Ce document et la matrice suffisent comme index.

## 4. Axes et chantiers

### 4.1 Une seule structure

Les plans existants sont fusionnés en sept axes. Les identifiants existants ne changent pas. Les identifiants `FR-` sont provisoires : ils servent à l'arbitrage, puis disparaissent (section 4.10). **Horizons** : H0, immédiat et sans aucune vie ; H1, premier palier avec des vies, chacune sous un manifeste ADR-0022 ; H2, après les verdicts de H1 ; H3, horizon sans calendrier.

| Axe | Étapes et familles du plan | Chemin critique du 12/11 | Portes de release | Études réalisées depuis | Issues | Chantiers |
| --- | --- | --- | --- | --- | --- | --- |
| A. Étape 2 | étape 2 (2.1 à 2.3), F0 | C00, C01 et C07 faits (`HOLD`) ; C02 tenté par la série F1 ; C03 à C06 non faits | aucune | E1, E3, lecture résiduelle, Stage8-F1 à F1O, ligne « retour DEV » | #1062, #1226, #1239, #1258, #1269, #1276, #1283, #1479, #1547, PR #1309 | FR-A0 à FR-A3 |
| B. Inné façonné par la survie | étape 0 (populations indépendantes), étape 6 | hors de ce chemin | aucune | Stage6-light, Stage7, Stage8-A à -E2 | #1060, #1026, #1395, #1414, #1427, #1443, #1449, #1455, #1463 | FR-B0 à FR-B3 |
| C. Mondes plus complexes | étapes 3 à 5, familles F1 à F5, audit de Competition | hors de ce chemin | aucune | aucune | #1054, #1111, #1478 | FR-C1 à FR-C3 |
| D. Release du moteur natif | aucune | axe parallèle (C5 du 12/11) | R0 fait ; R1 à R5 | R2.4 à R2.11, correctifs R2 | #1331, #1339 | FR-D1, FR-D2 |
| E. Besoin social | F6, hors périmètre | aucun | aucune | aucune | aucune | FR-E1, FR-E2 |
| F. Outillage et gouvernance | aucune | aucun | aucune | routage du coordinateur, compaction (ADR-0023) | aucune | FR-F1 à FR-F4 |
| G. Horizon | aucune | aucun | R5 dépend d'une politique de partage | aucune | aucune | questions seulement |

**Correspondance des étiquettes.** Stage6-light, Stage7 et Stage8-A à -E2 relèvent de l'étape 6, en version légère sur F0. Stage8-E3A à -E3D relèvent de l'étape 0 (médiation énergétique). La série Stage8-F1 et la ligne « retour DEV » relèvent de l'étape 2. I2 n'apparaît nulle part comme dépendance (ADR-0001). Il ne sert que de leçon : la proposition d'origine d'I3 rejetait déjà la poursuite d'I2 « par règles de départage », une règle par cas d'échec ([ADR-0014](../../../docs/decisions/ADR-0014-i3-lignee-enjeu-de-soi.md)).

**Les étapes 3 et suivantes peuvent-elles avancer sous `HOLD` ?** Oui, et c'est déjà le cas de fait sous l'ADR-0022, avec le budget de pensée fixe hérité et un manifeste propre par étude. Le plan exige une décision explicite de l'étape 2, pas un résultat positif. L'ADR-0021 fournit cette décision ; il reste à l'écrire dans le plan (amendement 3 de la section 4.10).

### 4.2 Écarts avec l'intention du propriétaire

| Ce que l'intention exige | Ce qui existe | Ce qu'aucun plan ne couvre | Réponse proposée |
| --- | --- | --- | --- |
| Agir selon ses propres enjeux, y compris en se trompant ou en mourant | Invariants testés, négatifs conservés | Dans près de la moitié des vies, l'individu finit incapable de choisir quoi que ce soit, faute de pouvoir payer sa pensée minimale. Est-ce une mort de l'individu ou un artefact du corps ? | FR-A1, DÉC-1, DÉC-2 |
| L'inné façonné par la survie | 8-A et 8-C positifs bornés en F0 | Le mécanisme ; la recombinaison ; la sélection sur plusieurs familles | FR-B1, FR-B2, FR-B3 |
| Des portes jugées sur les meilleurs génomes sélectionnés | ADR-0015, appliqué à G2e | Les génomes sélectionnés en 6 à 8 ne sont pas versionnés dans le dépôt et expirent avec les artefacts | FR-B0 |
| Des mondes plus complexes sans règles imposées | Familles F1 à F5 décrites en une ligne chacune | Aucun générateur, aucun contrat sensoriel figé, aucune mesure de la référence hors F0 | FR-C1 à FR-C3, DÉC-3 |
| Le besoin social | Un schéma d'une phrase (ADR-0018) ; un gène `affiliation` sans effet | La forme dans D, l'évolution au cours de la vie, un monde à plusieurs corps, l'ADR | FR-E1, FR-E2, DÉC-6 |
| Partager sans produire d'individus « corrompus et incontrôlables » | Dépôt public sous [Apache-2.0](../../../LICENSE) et [CC BY 4.0](../../../LICENSE-DOCUMENTATION) ; trois dépôts Zenodo ([README racine](../../../README.md)) | Aucune politique de partage, aucune définition d'un individu conforme, aucun suivi. Identité et anti-retour arrière non démontrés. | FR-D1, axe G, DÉC-7 |
| Un pilotage qui tient ses propres arrêts | Coordinateur, manifeste, matrice | Coordinateur sans question I3 ; aucune règle d'entrée ; garde uniforme | FR-F1 à FR-F3, DÉC-4 |

### 4.3 Axe A — étape 2 : décider combien penser

#### FR-A0 · H0 · Clore la série F1 et la rattacher au dossier de l'étape 2

**Chemin critique :** non. Transition, sans information de bout en bout.

- **Question falsifiable.** Chacune des quinze études F1 répond-elle à une sous-question préannoncée de l'étape 2 ? Le chantier échoue si une phrase du dossier dépasse le verdict froid de l'étude qu'elle cite.
- **Lien avec l'intention.** Les erreurs et les résultats nuls restent publiés tels quels, sans appeler de nouveau candidat.
- **Falsificateur et règle d'arrêt.** Une seule consolidation, sans aucune nouvelle étude F1. Toute nouvelle variante attend la règle d'entrée (FR-F2).
- **Contrôle ou ablation.** Les deux arguments déjà rejetés par la revue C01 (« négatif général », « succès ») sont appliqués à la série.
- **Observable.** Un commentaire versionné sur #1062 et une ligne dans la matrice. Pour chaque étude : sa sous-question (contenu, précision ou cycles), son verdict froid, son unité, sa portée.
- **Plus petit test exécutable.** Une table de quinze lignes reliée aux rapports existants.
- **Dépendances.** Aucune.
- **Coût.** 0,5 jour ; 0 World, 0 vie.
- **Autorisation requise.** ADR-0020 §4.
- **Risque de règle imposée ou d'oracle.** Aucun pour l'individu. Risque de méthode : agréger des contrastes non comparables. Parade : une ligne par étude, aucune agrégation.
- **Critère de sortie.** T et E : sans objet. S : `NOT_ISSUED/HOLD_NO_VERDICT` inchangé. Tr : #1062 à jour, série F1 close.

#### FR-A1 · H0 puis H1 · Le piège énergétique : décider combien de cycles payer, selon D

**Chemin critique :** oui. Information, sur l'étape 2.2.

- **Question falsifiable.** Un individu qui peut acheter moins de cycles de délibération que le forfait fixe actuel, en choisissant ce nombre selon sa propre détresse prédite D, la méta-décision étant elle-même payée, retrouve-t-il des actes financés et vit-il plus longtemps que la référence P1.3, à génomes et mondes appariés ?
- **Lien avec l'intention.** C'est la question « combien penser » posée par les vies elles-mêmes (8-E3C), et non une information choisie par le concepteur. L'individu reste seul auteur de l'acte : s'abstenir, dormir ou bouger restent ses choix, erreurs comprises.
- **Falsificateur et règle d'arrêt.** Deux portes, puis l'arrêt. Porte 1, sans World : sur des états qui reproduisent la panne (énergie ≈ 0,05, vigilance ≈ 94), aucune commande native financée n'apparaît, ou une commande n'apparaît qu'au prix d'un calcul impayé. Dans ce cas, arrêt. Porte 2, pilote DEV : la vie moyenne n'est supérieure ni à celle de la référence, ni à celle du budget réduit fixe. Dans ce cas, le négatif est publié et aucun second candidat n'est ouvert.
- **Contrôle ou ablation.** (a) La référence P1.3 inchangée, avec son forfait fixe de trois cycles. (b) Un budget réduit fixe, sans choix : il sépare « une décision moins chère existe » de « l'individu choisit combien penser ». (c) Un budget aléatoire de même moyenne, gelé en développement, comme le prévoit le plan pour l'étape 2.
- **Observable.** Pour tous les assignés : premier `NO_PROCESSING_BUDGET`, actions financées ensuite, cycles payés, énergie et vigilance avant et après, vie à l'horizon, morts et censures.
- **Plus petit test exécutable.** Un témoin logiciel, gelé avant le code, sur 8 à 16 états de panne synthétiques.
- **Dépendances.** DÉC-1 et DÉC-2. Le prototype `stage8f1_paid_microdecision_mind.py` (non admis dans `run_life`) sert de point de départ pour (b) ; la version évaluée par D reste à écrire. La question est distincte des sources E3 et F1 : elle ne porte pas sur une information, mais sur la quantité de calcul sous contrainte d'énergie.
- **Coût.** 3 à 6 jours. 0 vie pour la porte 1 ; 600 à 2 000 vies DEV pour la porte 2 **(hypothèse)**, soit moins d'une heure-runner.
- **Autorisation requise.** ADR-0022 : manifeste propre préexposé, indices neufs, non-réessai. Aucune cohorte consommée n'est rouverte.
- **Risque de règle imposée ou d'oracle.** **Moyen.** Un déclencheur « si l'énergie est basse, dormir » serait une règle imposée. Une évaluation gratuite du nombre de cycles serait un calcul gratuit, et un bonus de sommeil serait un façonnage de la récompense. Parades : la méta-décision est payée et bornée ; aucune option n'est privilégiée ; l'abstention reste admissible ; seuls les effets appris par l'individu sont lus.
- **Critère de sortie.** T : contrat payé testé sous 3.11 et 3.12. E : protocole gelé respecté, tous les assignés comptés. S : négatif, ou positif borné à F0 et au pilote, jamais un GO général. Tr : si positif, FR-A3 ; si négatif, l'étape 2 reste en `HOLD` et la question est close.

#### FR-A2 · H1, conditionnel · Ligne « précision avant achat » (lot « retour DEV » du 9/12)

**Chemin critique :** non, sauf si le propriétaire nomme la décision que ce lot peut changer (DÉC-1, option B).

- **Question falsifiable.** Sous politique intacte, le lot fournit-il des retours payés dans les deux sens, dans la même racine écologique et dans les deux blocs ? C'est le critère figé du manifeste.
- **Lien avec l'intention.** Indirect : la précision d'une information personnelle, à trois ou quatre étapes de toute chaîne acte, puis corps.
- **Falsificateur et règle d'arrêt.** Le critère de couverture figé. Un échec clôt la ligne. Un succès n'enchaîne rien automatiquement : la suite passe la règle d'entrée et se compare à FR-A1.
- **Contrôle ou ablation.** Le bloc de répétition technique du manifeste.
- **Observable.** Les dispositions complètes des seize affectations.
- **Plus petit test exécutable.** Le lot lui-même, déjà figé.
- **Dépendances.** DÉC-1 ; le lanceur testé et l'enregistrement de liaison du run, qui restent à écrire selon le manifeste.
- **Coût.** 384 pas moteur au plus ; 0,5 à 1 jour pour l'exécution et la relecture à froid. L'outillage (≈ 4 300 lignes) est déjà écrit.
- **Autorisation requise.** Manifeste figé, plus le lanceur.
- **Risque de règle imposée ou d'oracle.** Faible pour l'individu, car l'observateur est détaché. Risque de dérive élevé : la ligne est longue et sa garde disproportionnée.
- **Critère de sortie.** T : couverture établie ou non. E : lot unique, sans réessai. S : aucun, c'est de l'ingénierie. Tr : décision explicite de poursuivre ou de clore la ligne.

#### FR-A3 · H2, conditionnel · Chaîne causale vivante et confirmation (C03 à C06)

**Chemin critique :** non, tant que FR-A1 n'est pas positif.

- **Question falsifiable.** Celle de FR-A1, sur des populations indépendantes et une famille réservée.
- **Lien avec l'intention.** Toute la chaîne : expérience vécue, décision native payée, moteur, corps.
- **Falsificateur et règle d'arrêt.** Ceux des sections D à G du [chemin critique du 12/11](STAGE2_AUDIT_DELTA_AND_CRITICAL_PATH_2026-11-12.md). Si la puissance est hors d'atteinte, l'issue est `HOLD_NO_VERDICT`, sans marge relâchée après coup.
- **Contrôle ou ablation.** Ceux de FR-A1, jamais agrégés.
- **Observable.** Tous les assignés, unité = population, comme 8-A.
- **Plus petit test exécutable.** La répétition technique complète à la source exacte.
- **Dépendances.** FR-A1 positif ; FR-C1 pour une famille réservée.
- **Coût.** Le calcul n'est pas la contrainte : les 7 198 paires hypothétiques de l'[analyse de puissance](studies/stage2-replay-gate-selected-design/CONFIRMATORY_SURVIVAL_POWER_STUDY.md) représentent environ 14 400 vies, une à deux heures-runner au débit observé. La contrainte est l'indépendance (FR-F4).
- **Autorisation requise.** ADR-0022.
- **Risque de règle imposée ou d'oracle.** Ceux de FR-A1, plus la pseudo-réplication.
- **Critère de sortie.** Les quatre verdicts de la section G du chemin critique du 12/11.

### 4.4 Axe B — lignée et inné façonné par la survie

Aucun mécanisme n'est ajouté à l'individu dans cet axe, et la référence P1.3 n'y est pas modifiée.

#### FR-B0 · H0 · Sauvegarder les originaux des campagnes 6 à 8 et versionner les génomes sélectionnés

**Chemin critique :** oui. C'est le maillon de FR-B1, et la sauvegarde des seuls résultats positifs de la thèse centrale.

- **Question falsifiable.** Après l'expiration des artefacts (du 13 au 17 février 2027), les originaux et les génomes G2 de Stage6-light, Stage7, Stage8-A, -B, -C et -E2 restent-ils lisibles et vérifiables ?
- **Lien avec l'intention.** Les portes futures jugent une architecture sur ses meilleurs génomes sélectionnés (ADR-0015). Sans ces génomes, la lignée doit être refaite. Sans les originaux, 8-A et 8-C deviennent invérifiables, y compris par un tiers.
- **Falsificateur et règle d'arrêt.** Échec si un ZIP restauré ne reproduit pas ses empreintes. Aucune vie n'est rejouée pour combler un manque.
- **Contrôle ou ablation.** La procédure déjà appliquée aux ZIP scientifiques de Stage6-light et Stage7 le 4/12 sert de référence.
- **Observable.** Pour chaque ZIP : octets, SHA-256 extérieur et intérieurs, restauration. Un manifeste compact versionné : par population, par bras et par génération, les génomes, les racines, les graines et les empreintes des originaux.
- **Plus petit test exécutable.** Un ZIP de Stage8-A téléchargé, rehaché et restauré ; extraction des génomes d'une population, comparée aux originaux.
- **Dépendances.** Une destination privée du propriétaire, capable de recevoir un fichier de 1,3 Go et environ 17 Go au total (9,34 Go pour 8-A à 8-C, 7,90 Go pour E2).
- **Coût.** 1 à 2 jours ; 0 World, 0 vie ; le stockage.
- **Autorisation requise.** ADR-0020 §4 (réduction d'archives) ; le propriétaire pour la destination.
- **Risque de règle imposée ou d'oracle.** Aucun pour l'individu. Il ne faut pas confondre une copie interne avec une garde indépendante.
- **Critère de sortie.** T : restauration vérifiée. E : aucun original modifié. S : aucun. Tr : génomes disponibles pour FR-B1.

#### FR-B1 · H1 · Transfert : l'avantage sélectionné en F0 tient-il dans une famille réservée ?

**Chemin critique :** oui. Information : c'est la première mesure de la lignée hors F0.

- **Question falsifiable.** Dans des mondes F2 jamais vus, des génomes G2 issus de parents sélectionnés sur leur persistance en F0 vivent-ils plus longtemps que des génomes G2 issus de parents tirés au hasard ?
- **Lien avec l'intention.** L'inné façonné par la survie, mis à l'épreuve d'un monde plus complexe, sans règle ni expérience héritée.
- **Falsificateur et règle d'arrêt.** Un critère de moyenne figé avant exposition (unité = population, borne basse unilatérale strictement positive, comme 8-A). Exécution unique. Un résultat nul ou négatif est publié, sans relance ni nouveau seuil.
- **Contrôle ou ablation.** Bras M, à multiplicité parentale appariée, et bras U, à parents uniformes. Marqueurs neutres (ω, `reward_sensitivity`). Une mesure parallèle des mêmes génomes sur des mondes F0 neufs sépare « transfert » et « avantage général ».
- **Observable.** Par population et par bras : pas vécus, survie à l'horizon, coûts payés, causes de mort, premier `NO_PROCESSING_BUDGET`.
- **Plus petit test exécutable.** La répétition technique complète, à la source exacte, sur la cohorte `engineering`, sous Python 3.11 et 3.12.
- **Dépendances.** FR-C1 (contrat F2 figé). FR-B0 pour l'option A de DÉC-3, ou une lignée neuve pour l'option B.
- **Coût.** 2 à 4 jours. Option A : environ 14 000 vies, une heure-runner. Option B : environ 80 000 vies, 6 à 8 heures-runner **(hypothèse)**. Débit observé : 8 000 à 16 000 vies par heure et par job (runs [43769581930](https://github.com/josselin-orta-lab/individual-zero/actions/runs/43769581930), [44320492293](https://github.com/josselin-orta-lab/individual-zero/actions/runs/44320492293), [44637950471](https://github.com/josselin-orta-lab/individual-zero/actions/runs/44637950471)).
- **Autorisation requise.** ADR-0022 : manifeste neuf, indices neufs, non-réessai. La réserve P4 `1200000..1200199` reste scellée.
- **Risque de règle imposée ou d'oracle.** Nul pour l'individu. Le risque est de conception : choisir F2 pour favoriser un gène. Parade : le contrat F2 est figé avant la lecture du moindre génome sélectionné.
- **Critère de sortie.** T : G/R complet. E : protocole respecté. S : « transfert établi, borné à F2 », « non démontré » ou « invalide ». Tr : génomes disponibles pour FR-C2, et dimensionnement de FR-B2.

#### FR-B2 · H2 · Étape 6 complète

**Chemin critique :** oui. Information : la thèse centrale à pleine échelle.

- **Question falsifiable.** Les dispositions d'apprentissage génériques sélectionnées par la persistance sur plusieurs familles donnent-elles un avantage sur des familles réservées ? Contre quels témoins : des parents aléatoires, et un témoin à apprentissage désactivé dont le coût réel est explicite.
- **Lien avec l'intention.** L'inné façonné par la survie, jugé sur ses meilleurs génomes, sans aucune expérience héritée.
- **Falsificateur et règle d'arrêt.** Un critère de moyenne par population figé avant exposition, avec sa règle d'incertitude. Au moins 8 populations ; 16 à 32 au vu de Stage8. Un résultat nul reste publiable.
- **Contrôle ou ablation.** Parents aléatoires, multiplicité appariée, apprentissage désactivé, marqueurs neutres.
- **Observable.** Survie, coûts, trajectoires de gènes, verrou énergétique.
- **Plus petit test exécutable.** FR-B1.
- **Dépendances.** FR-B1 ; au moins deux familles (F0 et F2, puis F1 ou F3) ; la recombinaison, absente aujourd'hui puisque [genome.py](../modules/genome.py) ne fait que muter.
- **Coût.** **(hypothèse)** 10 générations, 16 populations ou plus, 2 à 3 bras, 24 génomes, 6 mondes : 70 000 à 200 000 vies scientifiques, plus les répétitions, soit 10 à 40 heures-runner.
- **Autorisation requise.** ADR-0022 ; un ADR si la recombinaison change le contrat du génome.
- **Risque de règle imposée ou d'oracle.** Transmettre par mégarde un état appris, ce que l'ADR-0014 §6 interdit.
- **Critère de sortie.** Les quatre verdicts.

#### FR-B3 · H2, facultatif · Identifier prospectivement les paramètres porteurs

**Chemin critique :** non. Un mécanisme n'est pas nécessaire pour tester le transfert.

- **Question falsifiable.** Un paramètre ou un bloc, désigné *avant* l'exposition par une hypothèse mécaniste, change-t-il l'avantage S−M dans des populations neuves ?
- **Lien avec l'intention.** Comprendre ce que la survie inscrit dans l'inné.
- **Falsificateur et règle d'arrêt.** Un seul candidat par étude. Les classements post hoc de 8-E1 ne servent pas à choisir un candidat sans le déclarer. Arrêt après deux négatifs.
- **Contrôle ou ablation.** Clones fictifs (*sham*) et échange réciproque, comme dans 8-E2.
- **Observable.** Différence de différences par population.
- **Plus petit test exécutable.** Un protocole gelé, motivé sans relire les originaux.
- **Dépendances.** FR-B1.
- **Coût.** Comparable à 8-E2 : environ 190 000 vies avec les répétitions **(hypothèse)**.
- **Autorisation requise.** ADR-0022.
- **Risque de règle imposée ou d'oracle.** Nul pour l'individu. Fort risque de chemins multiples d'analyse.
- **Critère de sortie.** Les quatre verdicts.

### 4.5 Axe C — mondes plus complexes sans règles imposées

Trois règles valent pour tout l'axe. Le contrat physique et sensoriel d'une famille est figé avant toute exposition. Une porte ne teste qu'un mécanisme. Tout mécanisme passe par la détresse prédite D, avec son coût payé en énergie et en vigilance.

#### FR-C1 · H0 puis H1 · Contrat de la famille F2 (sources saisonnières), générateur, contrôle structurel et mesure de base

**Chemin critique :** oui. C'est le maillon de FR-B1 et de FR-C2.

- **Question falsifiable.** Peut-on définir une famille F2 réellement distincte des impulsions F0, sans capteur nouveau ni calendrier visible ? Que fait la référence P1.3 seule dans cette famille ?
- **Lien avec l'intention.** Avant de rien ajouter, mesurer l'individu tel qu'il est dans un monde plus complexe.
- **Falsificateur et règle d'arrêt.** Le contrat est rejeté si un test prospectif ne distingue pas F2 d'un générateur F0 renommé, comme l'exige le [plan](DEVELOPMENT_PLAN_HISTORY_2026-11-16.md). La mesure de base n'entraîne aucune retouche de la référence.
- **Contrôle ou ablation.** Impulsions F0 ; contrôle à changement gelé.
- **Observable.** Latence de révision définie en première personne, survie à l'horizon, coût cognitif par pas vécu, verrou énergétique.
- **Plus petit test exécutable.** La spécification et un contrôle structurel sans vie : empreintes des WorldSpec, collisions, distinction d'avec F0 pulse.
- **Dépendances.** DÉC-3. Avant de figer le contrat physique, trancher deux points pour les versions futures seulement : le coût nominal du sommeil (#1478) et le biais d'auto-projection de P1.3, accepté ou non comme trait figé (#1111).
- **Coût.** 3 à 5 jours ; mesure de base descriptive de 100 à 300 vies **(hypothèse)**.
- **Autorisation requise.** ADR-0020 pour le code ; ADR-0022 pour les vies.
- **Risque de règle imposée ou d'oracle.** Un calendrier visible, une étiquette ou un conseil d'action. Aucun capteur n'est accordé en silence.
- **Critère de sortie.** T : générateur testé. E : contrat gelé. S : descriptif. Tr : famille réservée pour FR-B1 et FR-C2.

#### FR-C2 · H2 · Étape 3, première porte : détection de changement sur F2

**Chemin critique :** oui. Information : le premier mécanisme sans règle dans une famille nouvelle.

- **Question falsifiable.** Sur des génomes sélectionnés (ADR-0015), dans F2, un mécanisme de détection de changement, payé et évalué par D, réduit-il la latence de révision sans perte de survie ?
- **Lien avec l'intention.** S'adapter à un monde qui change, par la détresse prédite et son coût payé.
- **Falsificateur et règle d'arrêt.** Non-infériorité de la survie avec une marge figée avant exposition, plus la latence. En cas d'échec, la référence précédente est conservée.
- **Contrôle ou ablation.** Contrôle à changement gelé ; référence P1.3 sur les mêmes génomes.
- **Observable.** Latence, survie, coût par pas vécu.
- **Plus petit test exécutable.** Un falsificateur logiciel sans vie, exécuté une fois.
- **Dépendances.** FR-C1 ; FR-B1 pour les génomes ; budget de pensée fixe hérité, l'étape 2 restant en `HOLD`.
- **Coût.** 3 à 6 jours ; nombre de vies à chiffrer dans le protocole.
- **Autorisation requise.** ADR-0022.
- **Risque de règle imposée ou d'oracle.** Un détecteur écrit comme « si tel signe, alors explorer » serait une règle imposée. Il doit rester un calcul payé, évalué par D.
- **Critère de sortie.** Les quatre verdicts.

#### FR-C3 · H2 à H3 · Étapes 4 et 5, familles F1 et F3 à F5

**Chemin critique :** non, à ce stade.

- **Question falsifiable.** Celles du plan : crédit différé évalué par la détresse courante (étape 4), topologie apprise dans des mondes plus grands avec obstacles (étape 5).
- **Lien avec l'intention.** Des mondes plus complexes, sans carte ni poids hérités.
- **Falsificateur et règle d'arrêt.** Ceux du plan. Un résultat nul reste publiable, sans réglage sur une porte ouverte.
- **Contrôle ou ablation.** Ablation des valeurs apprises sur conditions neuves (étape 4) ; mécanisme de frontière actuel comme comparateur (étape 5).
- **Observable.** Survie, coûts payés, latences.
- **Plus petit test exécutable.** Le contrat de chaque famille, puis un falsificateur logiciel sans vie.
- **Dépendances.** FR-C2. F1 exige un contrat sensoriel nouveau : percevoir un obstacle adjacent, à rayon de perception inchangé.
- **Coût.** Non estimé.
- **Autorisation requise.** ADR-0022, par porte et par famille.
- **Risque de règle imposée ou d'oracle.** Carte cachée ou héritée, détour écrit par le concepteur, capteur accordé en silence.
- **Critère de sortie.** Les quatre verdicts, porte par porte.

L'audit transversal de Competition reste en basse priorité, comme dans le plan.

### 4.6 Axe D — release du moteur natif I3

Cet axe est parallèle. Aucun de ses succès ne compte comme preuve scientifique.

#### FR-D1 · H1 · M11 indépendant : choisir l'infrastructure, puis exécuter la matrice de fautes

**Chemin critique :** oui. Release : il débloque R2.

- **Question falsifiable.** Une autorité administrée à part, hors hôte, rejette-t-elle le retour arrière cohérent de tous les magasins locaux ?
- **Lien avec l'intention.** Un individu dont l'enjeu est lui-même doit avoir une identité unique et une mort qui ne se rejoue pas.
- **Falsificateur et règle d'arrêt.** La matrice de #1339 : tout retour arrière accepté fait échouer R2. Aujourd'hui, le [contre-exemple local](https://github.com/josselin-orta-lab/individual-zero/actions/runs/43455950980) accepte un retour arrière cohérent, et le prévol mTLS ne résout pas le domaine C ([porte hors hôte](engineering/OFFHOST_M11_INDEPENDENCE_RELEASE_GATE_2026-11-13.md)).
- **Contrôle ou ablation.** Le serveur de test en boucle locale existant.
- **Observable.** Résultats de la matrice, débit.
- **Plus petit test exécutable.** Rejouer les tests existants contre une autorité hébergée à part, avec une clé protégée.
- **Dépendances.** DÉC-5. Sans infrastructure, arrêter l'élaboration locale, hors correctifs.
- **Coût.** 3 à 8 jours plus un hébergement **(hypothèse)** ; 0 vie.
- **Autorisation requise.** ADR-0020 §4 et §6 ; le propriétaire pour l'hébergement et les clés.
- **Risque de règle imposée ou d'oracle.** Aucun pour la cognition. Il reste interdit de restaurer un état incertain ou terminal.
- **Critère de sortie.** T seulement : R2 démontré sur le SHA exact.

#### FR-D2 · H2 à H3 · R3 à R5 et bascule de I1 vers I3

**Chemin critique :** non, tant que FR-D1 et la politique de partage ne sont pas tranchés.

- **Question falsifiable.** Une session native complète passe-t-elle ses tests sur le SHA exact, avec injection de fautes, sans importer aucun état d'une autre génération ?
- **Lien avec l'intention.** Un moteur qui porte des individus nés, sans jamais les ressusciter ni les migrer.
- **Falsificateur et règle d'arrêt.** Un seul état d'I1 importé, ou une seule reprise après la mort, fait échouer R4.
- **Contrôle ou ablation.** Parité avec une vie `run_life` de référence ; isolation des générations.
- **Observable.** Tests sur le SHA exact sous 3.11 et 3.12. Aujourd'hui, aucun contrôle n'est attaché aux commits de `main`.
- **Plus petit test exécutable.** Une session native de fumée sur une fixture `engineering`.
- **Dépendances.** FR-D1 ; DÉC-7 avant R5 **(proposition)**.
- **Coût.** Non estimé.
- **Autorisation requise.** Tests objectifs pour R3 et R4 (ADR-0020 §6) ; acte de release distinct pour R5.
- **Risque de règle imposée ou d'oracle.** Une autorité de contrôle moteur extérieure à l'individu, ajoutée au nom de la sûreté sans arbitrage.
- **Critère de sortie.** T seulement. La bascule ne dit rien de l'étape 2.

### 4.7 Axe E — besoin social

Cet axe se limite à une conception et à ses prérequis. Aucune vie n'y est prévue.

#### FR-E1 · H0 · ADR proposé « besoin social » : conception

**Chemin critique :** non. Parallèle, sans vie.

- **Question falsifiable.** Peut-on définir un besoin social inné et générique comme un canal interne de plus dans la détresse D, de poids héritable, sans prescrire aucun comportement et sans oracle d'identité ?
- **Lien avec l'intention.** Le propriétaire le conçoit inné, générique, de force héritable, avec un gène qui évolue au cours de la vie. L'ADR-0018 en donne le schéma.
- **Falsificateur et règle d'arrêt.** La conception est rejetée si le besoin ne peut s'écrire que comme une prime attachée à un acte (s'approcher, suivre, partager), ou s'il exige de savoir qui est « un autre comme moi » autrement que par des attributs perçus.
- **Contrôle ou ablation.** À prévoir par l'ADR : ablation à génome égal (poids mis à zéro), bras de « socialité instrumentale » sans besoin propre, marqueurs neutres en lignée.
- **Observable.** Un texte qui tranche quatre points : le canal et sa loi de restauration, son caractère létal ou non, son évolution au cours de la vie, le sort du gène `affiliation`.
- **Plus petit test exécutable.** Une note d'une à deux pages, relue contre l'ADR-0014 §4 et §6.
- **Dépendances.** DÉC-6. N'attend ni l'axe A ni l'axe B.
- **Coût.** 1 à 2 jours ; 0 World, 0 vie.
- **Autorisation requise.** Acceptation d'un nouvel ADR (prochain numéro libre : 0024). Il étend le périmètre de l'ADR-0016 §6 sans modifier ce texte.
- **Risque de règle imposée ou d'oracle.** C'est le chantier le plus exposé. Trois points demandent la lecture du propriétaire.
  1. **« Un gène qui évolue au cours de la vie. »** Je propose de le lire comme une valeur innée, plus une loi de plasticité elle-même innée **(hypothèse de lecture)**. La valeur vécue meurt avec l'individu : la transmettre reviendrait à hériter une expérience, ce que l'ADR-0014 §6 interdit.
  2. **Une loi générique plutôt qu'une loi sociale.** Une loi de plasticité valable pour tous les canaux impose moins qu'une loi réservée au canal social.
  3. **La sélection peut éteindre le besoin.** Sous sélection par la seule persistance, un besoin social ne se maintient que s'il aide à persister. Stage8 montre que la sélection agit en deux générations sur la persistance en F0 : l'extinction du besoin est un résultat possible, et il doit rester publiable.
- **Critère de sortie.** T, E et S : sans objet. Tr : ADR accepté ou refusé.

#### FR-E2 · H2 · Contrat F6 minimal à deux individus : prérequis

**Chemin critique :** non.

- **Question falsifiable.** Un `World` à deux corps conserve-t-il le rejeu exact, l'invariance au renommage (individus compris), la perception locale et le paiement individuel des pensées ?
- **Lien avec l'intention.** Sans autre individu perçu en première personne, un besoin social n'a pas d'objet.
- **Falsificateur et règle d'arrêt.** Échec si le monde à un seul individu ne redonne pas exactement le `World` actuel, ou si l'ordre des individus change une vie.
- **Contrôle ou ablation.** Parité avec le `World` actuel ; permutation des individus.
- **Observable.** Empreintes de rejeu, reçus de coûts par individu.
- **Plus petit test exécutable.** Un falsificateur logiciel, sans vie scientifique.
- **Dépendances.** FR-E1 accepté. Le contrat tranche l'ordre d'action, l'occupation des cases, le partage des ressources et l'unité indépendante, qui devient le monde et non l'individu.
- **Coût.** 4 à 8 jours **(hypothèse)** ; 0 vie scientifique.
- **Autorisation requise.** L'ADR de FR-E1 ; ADR-0020 pour le logiciel.
- **Risque de règle imposée ou d'oracle.** Donner à l'individu l'identité ou l'état interne de l'autre serait un oracle. Un canal de communication accordé en silence serait un capteur non déclaré.
- **Critère de sortie.** T : contrat testé. E et S : aucun. Tr : ouvre une porte « besoin social » à l'horizon H3.

### 4.8 Axe F — outillage et gouvernance

Ces chantiers sont hors du chemin critique : ils n'ajoutent pas d'information de bout en bout et ne débloquent pas la release. Ils évitent que la dérive revienne.

#### FR-F1 · H0 · Un coordinateur qui couvre I3

- **Question falsifiable.** Après correction, `recommend` nomme-t-il les questions I3 ouvertes (étape 2, transfert de la lignée, familles, R2) en respectant l'ADR-0022 et l'ADR-0023 ?
- **Lien avec l'intention.** Orienter les agents vers les questions qui comptent pour I3.
- **Falsificateur et règle d'arrêt.** Échec si la sortie interdit encore d'ouvrir un World scientifique, ou liste I2 comme question active. Une seule passe, sans refonte de l'outil.
- **Contrôle ou ablation.** Les sorties consignées en section 1.3.
- **Observable.** Questions I3 dans `research-program.json` ; un dossier I3 « lignée F0 » dans les dossiers de recherche.
- **Plus petit test exécutable.** Un test de l'outil sur une fixture.
- **Dépendances.** Aucune.
- **Coût.** 1 à 2 jours ; 0 World, 0 vie.
- **Autorisation requise.** ADR-0020 §4.
- **Risque de règle imposée ou d'oracle.** Aucun. Une recommandation n'est jamais une autorisation.
- **Critère de sortie.** T : tests verts. Tr : sortie alignée.

#### FR-F2 · H0 · Règle d'entrée et garde proportionnée (ADR proposé)

- **Question falsifiable.** Chaque étude ouverte nomme-t-elle la décision que son résultat peut changer, un plafond de coût (jours, vies, heures-runner, lignes) et un palier de garde ?
- **Lien avec l'intention.** Dépenser pour ce qui informe de bout en bout.
- **Falsificateur et règle d'arrêt.** Une étude sans décision nommée n'est pas écrite. Un plafond dépassé rend `HOLD`. Après un négatif, aucun nouveau candidat de la même série sans décision nommée.
- **Contrôle ou ablation.** La série F1 et le lot « retour DEV » servent de contre-exemples, sans être rouverts.
- **Observable.** Trois paliers **(proposition)**. DEV : empreintes locales et artefacts. Exploratoire : plan publié avant exposition, originaux en artefacts, relecture à froid. Confirmatoire : transport à tir unique, référence à création unique, releases immuables, audit indépendant du générateur.
- **Plus petit test exécutable.** Appliquer la règle aux quinze études F1 et au lot DEV, sans les rouvrir.
- **Dépendances.** DÉC-4.
- **Coût.** 0,5 à 1 jour.
- **Autorisation requise.** Le propriétaire, pour l'ADR (prochain numéro libre) et pour la ligne d'AGENTS.md.
- **Risque de règle imposée ou d'oracle.** Aucun pour l'individu.
- **Critère de sortie.** Tr : règle adoptée ou refusée.

#### FR-F3 · H0 · Surfaces d'entrée réconciliées

- **Question falsifiable.** Un agent qui suit l'ordre de lecture d'AGENTS.md rencontre-t-il l'état courant (campagnes 6 à 8, série F1 close, chemin critique en vigueur) en trois documents au plus ?
- **Lien avec l'intention.** Un arrêt décidé doit être lisible là où le travail commence.
- **Falsificateur et règle d'arrêt.** Échec si l'une des divergences 3 à 5, 8 ou 10 de la section 1.4 subsiste.
- **Contrôle ou ablation.** L'état décrit en section 1.4.
- **Observable.** `STATUS.md` à jour ou renvoyant à la matrice ; `current_stage` et `active_science` du manifeste revus ; table de correspondance des étiquettes d'étude ; rapports de résultat versionnés pour Stage6-light et F1O ; #1359 et #1537 closes, #1309 requalifiée.
- **Plus petit test exécutable.** Une recherche textuelle ajoutée au contrôle de navigation.
- **Dépendances.** DÉC-1 et DÉC-4.
- **Coût.** 0,5 à 1,5 jour.
- **Autorisation requise.** Un mandat explicite, que cette mission n'a pas : le chantier touche `ACTIVE_SURFACE.json`.
- **Risque de règle imposée ou d'oracle.** Aucun.
- **Critère de sortie.** T : contrôle de navigation vert. Tr : état courant visible.

#### FR-F4 · H0 puis H1 · Budget de calcul et de CI

- **Question falsifiable.** La surface testée peut-elle redescendre, en archivant derrière des empreintes les outils, tests et workflows des études consommées, sans perdre un seul cas de garde vivant ?
- **Lien avec l'intention.** Garder du budget pour ce qui informe.
- **Falsificateur et règle d'arrêt.** Mesurer avant de retirer, selon la [base du 16/11](../../../docs/engineering/AGENT_CONTEXT_CI_REDUNDANCY_BASELINE_2026-11-16.md). Aucun cas figé, négatif ou de coût payé n'est supprimé.
- **Contrôle ou ablation.** La procédure d'archivage d'I2 (ADR-0023).
- **Observable.** Tests découverts, durée par interpréteur, nombre de workflows actifs.
- **Plus petit test exécutable.** Inventaire des 72 scripts `tools/stage8*` et des tests qui les couvrent.
- **Dépendances.** Aucune.
- **Coût.** 1 à 3 jours.
- **Autorisation requise.** ADR-0020 §4 ; le propriétaire pour tout archivage de workflow.
- **Risque de règle imposée ou d'oracle.** Aucun.
- **Critère de sortie.** T : CI verte, durée réduite.

Trois constats chiffrés nourrissent ce chantier :

- **Le calcul n'est pas le goulot des 7 198 paires.** Environ 14 400 vies représentent une à deux heures-runner au débit observé. La contrainte est l'indépendance : si l'unité indépendante est une population sélectionnée (ADR-0015), il faut environ 7 198 lignées, soit plusieurs millions de vies et des centaines d'heures-runner **(hypothèse)**. Un critère continu fondé sur D, ou une moyenne par population comme dans 8-A, pourrait réduire ce besoin. Ce choix se fait dans un protocole, jamais après exposition.
- **La CI coûte de plus en plus cher en surface.** Entre le 13/11 et le 9/12, le nombre de tests a été multiplié par 1,5 et la durée par 2,5 à 2,8, sur 266 exécutions (section 3.1).
- **Le rapport entre l'appareil et l'individu dépasse 50 pour 1** : environ 108 000 lignes de laboratoire, de tests et d'outils, pour 2 029 lignes de cœur.

### 4.9 Axe G — horizon

Cet axe ne contient que des questions, des prérequis et des risques, sans calendrier.

**G1. Échanger avec la communauté de recherche.**
- Question : quel est le premier objet d'échange ? La méthode (pensée payée, transports à tir unique, preuve interne prospective), le résultat borné de la lignée avec sa limite de provenance, et la série de négatifs sont présentables tels quels.
- Question : faut-il inviter une réplication externe de 8-A ? Le dépôt est public, et le calcul tient en quelques heures. Ce serait la première indépendance réelle.
- Prérequis : FR-B0, sans quoi les racines et les originaux disparaissent ; des rapports de résultat versionnés (FR-F3).
- Risques : présenter des PASS d'ingénierie comme des résultats ; présenter une garde interne comme une attestation.

**G2. Enjeux éthiques.**
- Question : l'ADR-0014 exclut toute affirmation de vécu. Quel résultat ferait réviser cette position, et qui en juge ?
- Question : la sélection repose sur la mort de la plupart des individus. Environ 498 000 vies natives ont tourné en quatre semaines. Faut-il une revue avant chaque changement d'échelle ou de nature, par exemple des mondes à plusieurs individus ?
- Question : un monde à plusieurs individus ajoute des torts possibles entre eux. Le cadre doit-il précéder FR-E2 ?
- Prérequis : une position écrite du propriétaire.

**G3. Partager sans produire d'individus « corrompus et incontrôlables ».**
- Fait : le dépôt est public sous licences ouvertes, des génomes sélectionnés de P3 y sont publiés, et trois documents sont déposés sur Zenodo.
- Question : que partage-t-on ? Le moteur, les génomes sélectionnés et les individus nés sont trois objets différents.
- Question : une licence ouverte déjà accordée peut-elle être restreinte après coup ? Point à faire vérifier par un juriste.
- Question : qu'est-ce qu'un individu « corrompu » ? Définition opérationnelle possible **(hypothèse)** : un individu produit hors des invariants du projet, avec une pensée gratuite, une action forcée, un oracle, un état hérité, une mort annulée ou une récompense façonnée.
- Prérequis : identité unique, provenance et anti-retour arrière (R1, R2, R4). Sans eux, aucun suivi n'est vérifiable : l'axe D conditionne l'axe G.
- Risques : un suivi seulement déclaratif ; des individus nés diffusés avant toute politique.

**G4. Versions plus avancées.**
- Question : quelle preuve minimale autorise à dire qu'une version est « plus avancée » ? Proposition : une porte ADR-0015 passée sur une famille réservée (FR-B1, FR-C2).

**G5. Mondes ouverts et robotique.**
- Question : dans un corps physique, que deviennent le coût payé, la mort irréversible et l'absence d'ordres, face à une autorité de sécurité ? AGENTS.md demande un arbitrage dès que cette autorité doit changer.
- Question : les coûts actuels sont des tarifs simulés, pas des joules mesurés. La perception porte sur une case et ses quatre voisines. Quelle distance sépare ce contrat d'un capteur réel ?
- Prérequis : contrat sensoriel et physique figé, budget de temps réel, politique de garde.
- Risque : un arrêt d'urgence externe est une action forcée au sens des invariants. Il faut le dire avant, pas après.

### 4.10 Amendements proposés

**Aucun de ces amendements n'est appliqué par cette PR.** Ils ne valent que si le propriétaire accepte les décisions correspondantes.

À [DEVELOPMENT_PLAN.md](DEVELOPMENT_PLAN.md) :

1. Sous le tableau des étapes, ajouter la correspondance des étiquettes (section 4.1). « Stage7 » et « Stage8 » restent des identifiants d'étude, pas de nouvelles étapes.
2. Ligne « étape 2 » : `HOLD_NO_VERDICT` maintenu ; série F1 close (FR-A0) ; réouverture limitée à FR-A1 si DÉC-1 retient l'option A.
3. Règle de dépendance : les étapes 3 à 6 avancent sous `HOLD`, avec le budget de pensée fixe hérité, chacune sous son manifeste ADR-0022. À l'étape 5, « planifier dans le financement de l'étape 2 » se lit « budget fixe hérité ».
4. Ligne « étape 6 » : la scinder en trois. « Légère F0 » : faite (6-light et Stage7 négatifs, 8-A et 8-C positifs bornés). « Transfert hors F0 » : prochaine (FR-B1). « Complète » : différée (FR-B2), recombinaison à implémenter.
5. Familles : F2 comme première famille nouvelle ; F6 « conception autorisée, implémentation hors périmètre » après l'ADR de FR-E1.
6. Si DÉC-4 retient l'option A, renvoyer à l'ADR de la règle d'entrée.

Au [chemin critique du 12 novembre](STAGE2_AUDIT_DELTA_AND_CRITICAL_PATH_2026-11-12.md) :

1. Déclarer canonique la numérotation C00 à C07. N0 à N7 (audit après partage des coûts) et R00 à R07 (addendum post-E3) en sont les équivalents terme à terme.
2. C00, C01 et C07 : faits, C01 comme arbitrage interne et C07 comme `HOLD` (ADR-0021).
3. C02 : la recherche d'une source distincte a été menée par la série F1 et close négative (FR-A0). Le seul candidat restant est FR-A1. Il porte sur la quantité de calcul sous contrainte d'énergie, pas sur une information, et part d'une observation vécue.
4. C03 à C06 : conditions inchangées, appliquées à FR-A1 seulement (FR-A3).
5. Ajouter la règle d'arrêt de série de FR-F2.

À la [matrice de finalisation](FINALIZATION_MATRIX.md) :

1. Section « Dépendances et prochain lot » : remplacer l'ordre « couverture DEV, précision, bit, âge » par le chemin critique de la section 5, si DÉC-1 et DÉC-3 sont acceptées.
2. Inscrire les échéances de conservation dans le chemin critique (FR-B0).
3. Renvoyer vers les rapports de résultat versionnés de Stage6-light et de F1O (FR-F3).

**Sort de ce document.** Après arbitrage, deux issues sont possibles. Soit ses amendements sont portés dans les trois documents ci-dessus, et ce fichier est marqué comme remplacé. Soit la PR est fermée sans suite. Dans les deux cas, la PR #1359 est fermée sans fusion, et les identifiants `FR-` ne survivent pas.

## 5. Chemin critique et pistes parallélisables

### 5.1 Chemin critique (7 chantiers)

Chaque ligne dit pourquoi le chantier y figure : il augmente l'information scientifique de bout en bout, il en est un maillon nécessaire, ou il débloque la release.

| Ordre | Chantier | Horizon | Pourquoi il est sur le chemin | Dépend de | Coût |
| --- | --- | --- | --- | --- | --- |
| 1 | FR-B0 | H0, **avant le 13/02/2027** | **Maillon** de FR-B1 et sauvegarde des seuls positifs de la thèse centrale. | DÉC-3, destination de stockage | 1 à 2 jours, 0 vie |
| 2 | FR-C1 | H0 puis H1 | **Maillon** de FR-B1 et FR-C2 : sans famille nouvelle, aucune mesure hors F0. | DÉC-3, #1478, #1111 | 3 à 5 jours ; 100 à 300 vies **(hypothèse)** |
| 3 | FR-B1 | H1 | **Information** : première mesure de la lignée hors F0. | FR-B0 ou lignée neuve, FR-C1 | 2 à 4 jours ; 14 000 à 80 000 vies, 1 à 8 heures-runner **(hypothèse)** |
| 4 | FR-A1 | H0 puis H1 | **Information** : la seule question d'étape 2 née d'une observation vécue. | DÉC-1, DÉC-2 | 3 à 6 jours ; 600 à 2 000 vies DEV **(hypothèse)** |
| 5 | FR-D1 | H1 | **Release** : débloque R2. | DÉC-5 | 3 à 8 jours plus hébergement **(hypothèse)** ; 0 vie |
| 6 | FR-C2 | H2 | **Information** : premier mécanisme sans règle dans une famille nouvelle. | FR-C1, FR-B1 | 3 à 6 jours ; vies à chiffrer |
| 7 | FR-B2 | H2 | **Information** : la thèse centrale à pleine échelle. | FR-B1, recombinaison, seconde famille | 70 000 à 200 000 vies, 10 à 40 heures-runner **(hypothèse)** |

```text
FR-B0 (avant le 13/02/2027) ──┐
                              ├──► FR-B1 (transfert F0 → F2) ──┬──► FR-C2 (étape 3, porte 1)
FR-C1 (contrat F2) ───────────┘                                └──► FR-B2 (étape 6 complète)
FR-A1 (témoin sans World ──► pilote DEV)        [information, branche indépendante]
FR-D1 (M11 hors hôte) ──► FR-D2                 [release, parallèle, jamais une preuve]
```

FR-C2 dépend aussi directement de FR-C1, et FR-B2 d'une seconde famille nouvelle.

**Total pour H0 et H1 (hypothèse).** De 12 à 25 jours d'agent, de 15 000 à 83 000 vies, moins de dix heures-runner. La contrainte n'est pas le calcul. Ce sont les décisions DÉC-1, DÉC-3 et DÉC-5, le contrat F2, et une destination de stockage avant le 13 février 2027.

### 5.2 Pistes parallélisables

- **FR-A0, FR-F1, FR-F2 et FR-F3**, dès les décisions correspondantes. Aucune vie.
- **FR-E1**, la conception du besoin social, dès DÉC-6. Aucune vie.
- **FR-F4**, sans dépendance.
- **FR-D2, FR-E2 et FR-C3**, après leurs prérequis.

Une chose ne se parallélise pas : créer des sources de vies pendant qu'une sélection ou une validation n'est pas scellée.

### 5.3 Hors chemin critique

- Toute nouvelle étude de type F1, ainsi que toute garde ou analyse post hoc de l'étape 2.
- Le lot « retour DEV » (FR-A2), tant qu'aucune décision n'est nommée.
- La dissection post hoc des gènes (type 8-D ou 8-E1) et FR-B3.
- L'élaboration locale de R2 sans infrastructure hors hôte, hors correctifs.
- L'audit transversal de Competition, l'issue #1111 en dehors de FR-C1, et les axes F et G.

## 6. Décisions à arbitrer par le propriétaire

### DÉC-1 — Étape 2 : quelle question après la série F1 ?

| Option | Coût | Conséquence |
| --- | --- | --- |
| **A.** Clore la série F1 (FR-A0) et recentrer sur le piège énergétique (FR-A1) : un témoin sans World, puis un seul pilote DEV, puis l'arrêt. Le lot « retour DEV » est mis en attente. | 3,5 à 6,5 jours ; 600 à 2 000 vies DEV **(hypothèse)** | Une seule question, née d'une observation vécue, avec une règle d'arrêt. L'outillage du lot DEV reste disponible si un jour une décision le justifie. |
| **B.** Poursuivre la ligne « précision avant achat » : consommer le lot DEV, puis précision locale, dernier bit, âge, et seulement ensuite le protocole d'achat. | 0,5 à 1 jour pour le lot, puis au moins trois études **(hypothèse)** | Des étapes préparatoires dont aucune n'atteint l'acte ni le corps ; risque de reproduire la série F1. |
| **C.** Suspendre toute l'étape 2 : `HOLD` publié, aucune nouvelle étude. | 0,5 jour (FR-A0) | L'effort va entièrement à la lignée et aux mondes. Le piège énergétique reste une propriété non étudiée. |

**Recommandation : A.** C'est la seule question d'étape 2 qui part d'une observation de bout en bout (17 560 vies sur 36 864) et qui reste dans le cadre (pensée payée, évaluée par D). Si le propriétaire tient au lot DEV, qu'il nomme d'abord la décision qu'il peut changer, avec sa règle. Le consommer ne coûte alors presque rien.

### DÉC-2 — Le piège énergétique est-il une propriété voulue du corps ?

| Option | Coût | Conséquence |
| --- | --- | --- |
| **A.** Garder la physique et traiter la question comme cognitive (FR-A1). | Celui de FR-A1 | Si FR-A1 échoue, le verrou reste une propriété du corps, documentée comme telle. |
| **B.** Changer la physique par un ADR, pour les versions futures : par exemple, une inaction qui restaure un peu d'énergie, ou un forfait minimal indépendant de la mémoire. | Un ADR, une nouvelle version des lois ; toutes les comparaisons futures se feraient sur une physique v3 | Risque élevé de « sauvetage » par le concepteur. L'ADR-0016 §7 interdit de transformer en silence un veto cognitif en physique. Les résultats 6 à 8 restent attachés à la physique v2. |
| **C.** Garder tel quel, sans étude : mourir d'épuisement cognitif est une mort légitime de l'individu. | 0 | La moitié des vies continue de finir ainsi dans toutes les études futures, ce qui pèse sur toute mesure d'adaptation **(hypothèse)**. |

**Recommandation : A.** L'option B n'est à envisager que si A échoue, et si le propriétaire juge le verrou artificiel, ce qui doit être décidé avant de voir de nouveaux résultats.

### DÉC-3 — Lignée : comment tester le transfert hors F0 ?

| Option | Coût | Conséquence |
| --- | --- | --- |
| **A.** Évaluer dans F2 les génomes G2 déjà sélectionnés par 8-C ou 8-A, après FR-B0. | FR-B0, plus environ 14 000 vies et une heure-runner | Rapide. Cette option réutilise les *produits* d'une cohorte close, et non ses indices. Le propriétaire doit confirmer que ce n'est pas un réessai. |
| **B.** Une lignée neuve sélectionnée en F0, puis évaluée en F2. | Environ 80 000 vies, 6 à 8 heures-runner **(hypothèse)** | Plus propre, sans question de réemploi. Toujours modeste en calcul. |
| **C.** Continuer de disséquer le mécanisme en F0 avant toute famille nouvelle. | Comparable à 8-E2 par candidat | Risque de chemins multiples d'analyse. Les séries 8-D et 8-E ont peu rendu, et l'intention (des mondes plus complexes) reste sans réponse. |

**Recommandation : A** si le propriétaire confirme qu'elle est admissible, **B** sinon. Dans les deux cas, FR-B0 se fait avant le 13 février 2027, car il sauve les seules preuves positives de la thèse centrale. FR-C1 est commun aux deux options.

### DÉC-4 — Règle d'entrée et garde proportionnée

| Option | Coût | Conséquence |
| --- | --- | --- |
| **A.** Un ADR « règle d'entrée et paliers de garde » (FR-F2), une ligne dans AGENTS.md, la mise à jour du coordinateur (FR-F1). | 1,5 à 3 jours | Chaque étude nomme sa décision et son plafond. La garde de niveau confirmatoire est réservée aux études confirmatoires. |
| **B.** Statu quo, jugement étude par étude. | 0 | Troisième dérive de garde probable, après les reçus synthétiques de mi-novembre et le lot « retour DEV ». |
| **C.** Moratoire sur tout nouvel outillage jusqu'à la mise à jour du coordinateur. | 0 aujourd'hui | Trop large : il arrêterait aussi FR-B0 et FR-C1. |

**Recommandation : A.**

### DÉC-5 — M11 indépendant : infrastructure hors hôte ou palier interne ?

| Option | Coût | Conséquence |
| --- | --- | --- |
| **A.** Fournir une autorité hors hôte (administration séparée, clé protégée, ancre monotone) et exécuter la matrice de #1339. | Hébergement, plus 3 à 8 jours | R2 peut être démontré. |
| **B.** Définir un palier de release interne, et reporter l'indépendance au moment du partage d'individus nés (DÉC-7). | Environ 1 jour d'ADR | R3 et R4 peuvent avancer ; R5 reste bloqué jusqu'à l'option A. L'élaboration locale de R2 s'arrête, hors correctifs. |
| **C.** Mettre l'axe release en pause. | 0 | I1 reste actif sans échéance. |

**Recommandation : B maintenant, A avant tout partage d'individus nés ou avant R5.** L'ADR-0022 a déjà séparé l'expérimentation de la preuve externe. Le code local a atteint ce qu'il peut prouver seul.

### DÉC-6 — Quand concevoir le besoin social ?

| Option | Coût | Conséquence |
| --- | --- | --- |
| **A.** Maintenant (FR-E1), implémentation hors périmètre. | 1 à 2 jours, 0 vie | La lecture de « gène qui évolue au cours de la vie » est fixée tôt, par le propriétaire. |
| **B.** Après FR-B1. | 0 aujourd'hui | La conception profite d'un résultat de transfert, mais prend du retard. |
| **C.** Maintenir F6 hors périmètre, sans conception. | 0 | L'écart avec l'intention reste entier. |

**Recommandation : A.** Le coût est faible, et cette lecture engage la règle d'héritage de l'ADR-0014. Mieux vaut la fixer avant tout code.

### DÉC-7 — Politique de partage (à préparer, sans calendrier)

| Option | Coût | Conséquence |
| --- | --- | --- |
| **A.** Garder l'ouverture actuelle, et ajouter une charte d'intégrité et une attestation de conformité des individus. | Non chiffré | Simple ; le suivi reste volontaire. |
| **B.** Garder le moteur ouvert, mais placer sous garde les individus nés et les futurs génomes sélectionnés. | Non chiffré | Sépare ce qui est déjà public de ce qui ne l'est pas encore. Demande une identité et une provenance vérifiables (axe D). |
| **C.** Restreindre les versions futures. | Non chiffré | À faire vérifier par un juriste. Les versions publiées restent ouvertes. |

**Recommandation.** Je ne recommande pas d'option de fond sans avis juridique et éthique. Je recommande un ordre : cette décision précède R5 et toute collaboration externe portant sur des individus nés ou des génomes sélectionnés. Ma préférence provisoire va à B **(hypothèse)**.

## 7. Ce que cette feuille de route ne prétend pas

- **Ce n'est pas une revue indépendante.** C'est une analyse produite par un agent.
- **Ce n'est pas une autorisation.** Elle n'ouvre aucun World, ne crée aucune vie, n'attribue aucun indice et ne modifie aucun manifeste.
- **Elle n'apporte aucun résultat nouveau** et ne réinterprète aucun résultat négatif ou nul. Un test vert ou une survie plausible ne vaut jamais un GO scientifique.
- **Sa lecture n'est pas exhaustive** (section 1.1). Les rapports F1 n'ont été lus qu'à travers la matrice et `ACTIVE_SURFACE.md`.
- **L'expression des gènes et le forfait de décision sont établis par lecture du code**, pas par un test dynamique.
- **Le classement des commits et des lignes est approximatif**, par mots-clés et motifs de chemin.
- **Ses estimations sont des fourchettes.** Tout ce qui est marqué « hypothèse » reste à vérifier.
- **C'est un instantané** à `ff640c4`.
- **Ce n'est pas une nouvelle numérotation durable.** Les identifiants `FR-` disparaissent après arbitrage.

## 8. Handoff

Format demandé par [AGENTS.md](../../../AGENTS.md) et par la [convention de handoff](../../../docs/engineering/AGENT_HANDOFF.md), route `research-coordination`.

| Rubrique | Contenu |
| --- | --- |
| Génération | I3, proposition non enregistrée, référence de développement sous l'ADR-0020 |
| Tâche | Proposition de feuille de route, documentation seule ; remplace la PR #1359 |
| Base d'analyse et de branche | `ff640c4388c890962d60713dd96519f50d8ed657` |
| SHA du commit | Porté par la description de la PR et par le message de handoff : un document ne peut pas contenir le SHA du commit qui le contient. |
| Fichiers modifiés | `src/i3/docs/ROADMAP_PROPOSAL_2026-12-10.md` (ajout). `src/i3/docs/README.md` : une ligne « Proposed » qui rend ce document trouvable s'il est fusionné. |
| Invariants | Aucun fichier de `modules/`, `runtime/`, `lab/` ou `tests/`. Ni registre, ni `engine.json`, ni `ACTIVE_SURFACE.json`, ni ADR, ni protocole figé, ni original, ni archive. |
| Impact comportemental attendu | Aucun |
| Worlds, vies, runners scientifiques | 0, 0, aucun |
| Comportement observé | `NOT_OBSERVED` : rien n'a été exécuté. |
| Statut scientifique | Inchangé : étape 2 `NOT_ISSUED/HOLD_NO_VERDICT`, référence P1.3 funded-v2, I3 non enregistré, I1 actif. Porte scientifique : `NOT_EVALUATED`. |

**Méthode des comptages.** Commits : `git log --format=%s c8b07a8..ff640c4`, classés par mots-clés (F1, Stage8, Stage6, Stage7, R2, M11, DEV, perception, reservation…), puis corrigés à la main pour onze sujets : les huit que les mots-clés ne classaient pas, et trois mal classés (`b87a030`, `6f3fdd8`, `de89d13`). Lignes : `git diff --numstat c8b07a8 ff640c4`, regroupées par motifs de chemin (`stage8f1`, `stage8[a-e]`, `stage6|stage7`, `perception|return|reservation`…). Vies : sommes des effectifs déclarés par les rapports de la section 2.

**Contrôles.** Exécutés sur l'arbre de travail de la branche, identique à celui du commit de la PR. Le SHA exact du commit et le résultat de la CI de la PR sont reportés dans sa description.

| Contrôle | Statut | Résultat ou raison |
| --- | --- | --- |
| `python tools/check_repo_navigation.py --scope entrypoints` | PASS | 555 contrôles, 0 erreur, 0 avertissement, avant comme après la modification. Ce contrôle ne couvre pas `src/i3/docs/`. |
| `python tools/check_repo_navigation.py --scope current` | PASS | 1 149 contrôles, 0 erreur ; ne couvre pas non plus `src/i3/docs/`. |
| Liens de ce document | PASS | 113 liens relatifs, aucun rompu ; 14 liens externes distincts, vers des runs, des issues et une PR consultés par l'API. |
| `test_i3_internal_markdown_links_resolve` ([test_active_surface.py](../../../tests/i3/test_active_surface.py)) | PASS | Liens Markdown internes à I3, ce document compris. |
| [test_agent_historical_sources.py](../../../tests/test_agent_historical_sources.py) | PASS | 5 tests ; le `README.md` d'I3 reste sous son budget de 6 000 octets. |
| Commandes du workflow « Agent context navigation (static only) », rejouées en local | PASS | 15 lancements `unittest` (120 tests), audits du coordinateur, des dossiers et du corpus, contrôles de navigation. Python 3.13.18 en local ; la CI utilise 3.11. |
| `python tools/research_coordinator.py recommend` | exécuté, lecture seule | À HEAD et à `c8b07a8` ; écart consigné en section 1.3. |
| Suite logicielle I3 complète (2 134 tests) | NOT_RUN | Documentation seule : aucun fichier Python, aucun JSON de surface, aucun test modifié, et le workflow I3 ne se déclenche pas sur ces chemins. AGENTS.md déconseille la CI lourde pour un document. |
| CI GitHub sur le SHA exact du commit | NOT_RUN à l'écriture | La PR ne déclenche que le workflow statique de navigation, par le chemin `src/i3/docs/README.md`. Son résultat est reporté dans la PR. |
| Runners scientifiques, cohortes, réserve P4 | NOT_RUN | Interdits par la mission. |

**Limites.** Celles de la section 7.

**Prochaine étape falsifiable.** Arbitrer DÉC-1, DÉC-3 et DÉC-4. Puis lancer FR-B0 avant le 13 février 2027 et FR-C1, sans aucune vie scientifique avant leur manifeste propre.

**Issues liées.** #1062 (étape 2), #1479 (piège énergétique), #1547 (ligne DEV), #1060 (étape 0), #1463 (conservation), #1331 et #1339 (release). PR draft remplacée : #1359.
