# Validation, résultats observés et limites

## 1. Portée de la validation

Les vérifications ci-dessous portent sur les paramètres d'exemple, sur le poste de développement, le 19 novembre 2026. Elles constituent des tests fonctionnels et d'intégration. Elles ne démontrent pas la précision hydrodynamique du modèle ni sa correspondance avec le futur prototype.

Les résultats enregistrés pendant le développement sont conservés dans `docs/preuves/`. Ils proviennent des sorties de tests et de la vérification géométrique, sans mot de passe ni jeton d'accès. Aucun essai n'a piloté des moteurs réels.

## 2. Installation et modèle terrestre

Les vérifications initiales ont confirmé la présence des paquets, le fonctionnement d'un échange de messages ROS 2, le démarrage physique d'un monde Gazebo et le démarrage OpenGL de RViz2. Les deux contrôleurs de l'exemple initial étaient actifs : `joint_state_broadcaster` et le contrôleur différentiel.

Après création du catamaran, le test `simulation_terre/verifier.py` a confirmé une avance, une rotation et un arrêt. Un premier résultat enregistré indiquait **0,835 m** et **1,395 rad** avec la géométrie initiale. Après redimensionnement, un test isolé sans interface graphique a indiqué **0,841 m**, **1,395 rad** et un arrêt confirmé. Ces mesures sont des déplacements pendant un scénario imposé ; elles ne sont pas les dimensions du bateau.

L'enveloppe du modèle redimensionné a été calculée à partir de ses géométries et de leurs transformations, en incluant les accessoires et collisions. Résultat : environ **28,00000049 × 20 × 10,50000029 cm**, compatible avec la cible à la précision numérique utilisée. Cette vérification n'est pas un contrôle métrologique d'une pièce réelle.

Après réorganisation en briques, le même scénario a été rejoué : **0,829 m**, **1,335 rad**, arrêt confirmé. La différence entre les exécutions ne doit pas être interprétée comme une précision de mesure du prototype ; les tests utilisent le temps réel du scénario et des seuils fonctionnels.

La masse terrestre est approximative. L'odométrie différentielle peut notamment diverger de la pose physique en cas de glissement ; le test terrestre s'appuie sur l'odométrie et ne constitue pas une analyse de cette erreur.

## 3. Modèle aquatique

La validation SDF a retourné `Valid.` après correction des noms non uniques. Le test `simulation_eau/verifier.py` a ensuite contrôlé :

1. Réception de l'odométrie et position verticale compatible avec le flottement.
2. Assiette proche de l'horizontale et stabilité de la hauteur au repos.
3. Avance dans le bon sens.
4. Recul dans le bon sens.
5. Pivot positif avec des poussées de signes opposés.
6. Retour des poussées à zéro après absence de commandes.
7. Diminution de la vitesse angulaire sous l'effet de l'amortissement.

Résultat enregistré :

```text
OK : flottement z=-0.0137 m ; avance 0.360 m ; recul ; pivot 1.846 rad ; coupure et amortissement.
```

L'altitude `z` correspond à l'origine du modèle, pas au sommet du boîtier. La valeur est cohérente avec l'immersion d'un modèle de 0,35 kg et les volumes utilisés ; elle n'est pas présentée comme une mesure de tirant d'eau du prototype.

Le test ne mesure pas l'erreur de suivi sur toute une trajectoire, les performances en présence de courant ou la stabilité à forte poussée. Il n'évalue ni houle ni sillage, absents de la version actuelle.

## 4. Pilotage Xbox : validation logicielle

Le test `pilotage_manette/tests/test_manette.py` lance l'adaptateur et échange réellement des messages ROS 2 dans un domaine de test. Les entrées sont des messages `Joy` synthétiques ; elles ne proviennent pas d'une manette.

Les cas suivants ont réussi :

- Consigne nulle au démarrage et avec LB déjà enfoncé au démarrage.
- Autorisation après un relâchement, puis maintien de LB.
- Avance, recul et rotation aux échelles configurées.
- Zone morte et saturation de l'amplitude des axes.
- Arrêt A prioritaire et nécessité de relâcher LB avant reprise.
- Consigne nulle après dépassement du délai sans message.
- Absence de reprise automatique à la reconnexion avec LB tenu.
- Rejet des valeurs non finies et des trames incomplètes.

Les axes et boutons réels, la déconnexion USB/Bluetooth, la latence perçue et l'ergonomie restent à valider avec la manette Xbox de l'équipe. Le test logiciel ne prouve pas le comportement du pilote matériel en cas de défaut radio.

## 5. Rejouer les tests

### Terre

Depuis la racine du dépôt, dans un premier terminal :

```bash
source /opt/ros/humble/setup.bash
colcon build --symlink-install --packages-select sealug
source install/setup.bash
export ROS_LOCALHOST_ONLY=1 ROS_DOMAIN_ID=42 IGN_PARTITION=sealug
ros2 launch sealug simulation.launch.py 'world:=-s empty.sdf'
```

Dans un second terminal, avec le même domaine :

```bash
source /opt/ros/humble/setup.bash
export ROS_LOCALHOST_ONLY=1 ROS_DOMAIN_ID=42 IGN_PARTITION=sealug
python3 simulation_terre/verifier.py
```

### Eau

Premier terminal :

```bash
source /opt/ros/humble/setup.bash
export ROS_LOCALHOST_ONLY=1 ROS_DOMAIN_ID=45 IGN_PARTITION=sealug_eau
ros2 launch "$PWD/simulation_eau/simulation.launch.py" headless:=true
```

Second terminal :

```bash
source /opt/ros/humble/setup.bash
export ROS_LOCALHOST_ONLY=1 ROS_DOMAIN_ID=45 IGN_PARTITION=sealug_eau
python3 simulation_eau/verifier.py
```

### Xbox sans matériel

```bash
source /opt/ros/humble/setup.bash
export ROS_LOCALHOST_ONLY=1 ROS_DOMAIN_ID=47
python3 pilotage_manette/tests/test_manette.py
```

Les télécommandes doivent être fermées pendant les tests de mouvement pour éviter deux producteurs concurrents de consignes.

## 6. Validation matérielle à compléter

| Essai | Résultat actuel | À relever |
|---|---|---|
| Reconnaissance Xbox USB | Non réalisé avec matériel | Modèle, identifiant SDL, axes et boutons |
| Reconnaissance Xbox Bluetooth | Non réalisé avec matériel | Appairage, stabilité de connexion, réaction à la perte de liaison |
| Navigation autonome | Non développée | Trajectoire de référence, métrique d'erreur et critères d'acceptation |
| Propulseurs et ESC réels | Non intégrés | Loi de commande, tension, poussée avant/arrière, zone neutre |
| Calibration du modèle d'eau | Non réalisée | Masse, centre de gravité, vitesse stabilisée, ralentissement et virages |

Pour chaque futur essai, consigner la configuration, le commit du dépôt, les conditions et le résultat. Une différence entre la simulation et l'eau réelle devra conduire à identifier les paramètres ou modèles concernés, plutôt qu'à ajuster uniquement les gains de pilotage.

## 7. Reproductibilité après réorganisation

Une copie propre des fichiers versionnés a été extraite avec `git archive`, puis reconstruite avec `colcon build --symlink-install --packages-select sealug`. La construction a réussi sans réutiliser les répertoires `build/` ou `install/` du poste. Le Xacro produit depuis cet overlay propre a également passé `check_urdf`. Cette vérification a permis de retirer une ancienne référence CMake à un dossier `worlds/` vide et non versionné, inutile au projet.

Le lancement indépendant de la brique Xbox a démarré `game_controller_node` et l'adaptateur, sans périphérique connecté. La validation matérielle reste donc distincte de ce contrôle de lancement.
