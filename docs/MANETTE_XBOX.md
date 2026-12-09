# Pilotage Xbox — mise en service et calibration

## 1. Ce qui est prêt

Le pilotage Xbox est préparé pour les deux simulations. Le pilote standard `joy/game_controller_node` lit la manette via SDL2. Notre adaptateur `pilotage_manette/scripts/pilotage_manette.py` transforme `/sealug/joy` en `Twist`, sur le topic de la simulation choisie.

L'adaptateur a été testé avec des messages `Joy` synthétiques. Aucune manette n'était détectée sur le poste au moment de la préparation : les essais matériels USB/Bluetooth restent à faire. La compatibilité exacte dépend du modèle de manette et de sa reconnaissance par Linux/SDL2.

## 2. Commandes prévues

| Entrée Xbox | Fonction |
|---|---|
| Stick gauche vers l'avant | Avancer proportionnellement |
| Stick gauche vers l'arrière | Avance nulle (marche arrière bloquée) |
| Stick gauche vers la gauche / la droite | Tourner proportionnellement |
| LB maintenu | Autoriser l'envoi d'une consigne de mouvement |
| LB relâché | Demander zéro |
| A | Arrêt prioritaire ; relâcher LB avant de repartir |
| Ctrl+C dans le terminal | Terminer le pilotage et la simulation lancée par le script |

Au démarrage, **relâcher LB**, puis le maintenir pour piloter. Après une perte de messages ou un arrêt par A, le même relâchement est nécessaire. Une reconnexion avec LB déjà tenu ne doit pas relancer le mouvement.

Dans la simulation terrestre, une consigne nulle peut encore entraîner une décélération progressive. Dans l'eau, zéro signifie que les propulseurs sont coupés ; le bateau peut poursuivre sa course sur son élan. Le bouton A est un arrêt logiciel de consigne, pas un arrêt d'urgence matériel certifié.

## 3. Première connexion

Pour le premier essai, utiliser de préférence une connexion USB afin de séparer la calibration des éventuels problèmes d'appairage Bluetooth. Une fois le fonctionnement confirmé, l'appairage peut être effectué dans les paramètres Bluetooth d'Ubuntu.

Vérifier la présence de la manette :

```bash
source /opt/ros/humble/setup.bash
ros2 run joy joy_enumerate_devices
```

La liste donne un identifiant de périphérique et son nom. Le profil utilise `device_id: 0` par défaut. Si plusieurs manettes sont présentes, adapter cet identifiant dans `pilotage_manette/config/manette_xbox.yaml`.

Une manette visible comme joystick générique peut ne pas être reconnue par `game_controller_node`. Dans ce cas, consulter la configuration SDL ou envisager `joy_node` avec une cartographie explicitement adaptée ; ne pas réutiliser les indices de boutons standard sans vérification.

## 4. Lancer directement depuis le dépôt

```bash
cd /home/nadir95400/sealug
./scripts/demarrer.sh --manette
```

Ou pour l'eau :

```bash
cd /home/nadir95400/sealug
./simulation_eau/demarrer.sh --manette
```

Les scripts choisissent les mêmes domaines et partitions que leurs variantes clavier. Ils n'exécutent pas simultanément la télécommande clavier et la télécommande Xbox.

## 5. Profil et conventions

Le fichier `pilotage_manette/config/manette_xbox.yaml` regroupe la cartographie :

| Paramètre | Valeur initiale | Interprétation |
|---|---:|---|
| `axis_forward` | 1 | Axe vertical du stick gauche |
| `axis_turn` | 0 | Axe horizontal du stick gauche |
| `sign_forward` | 1 | Conserver le signe normalisé par le pilote ROS |
| `sign_turn` | 1 | Conserver le signe normalisé par le pilote ROS |
| `enable_button` | 9 | LB avec la cartographie standard SDL du `game_controller_node` |
| `stop_button` | 0 | A |
| `max_linear_m_s` | 0,15 | Consigne linéaire maximale à fond de stick |
| `max_angular_rad_s` | 0,8 | Consigne angulaire maximale à fond de stick |
| `deadzone` | 0,12 | Zone morte de l'adaptateur |
| `input_timeout_s` | 0,30 | Délai maximal sans message valide |
| `publish_rate_hz` | 20 | Publication de `Twist` |

**LB = 9 concerne `game_controller_node`, pas nécessairement `joy_node`.** Le premier fournit une cartographie standardisée par SDL ; le second peut dépendre du fabricant. Les signes de déplacement sont vérifiés lors de la calibration. Le pilote ROS normalise en principe les valeurs pour que l'avant et la gauche soient positifs.

Le pilote est lancé avec une zone morte nulle et une répétition des messages à 20 Hz. La zone morte est appliquée une seule fois, dans notre adaptateur, avec remise à l'échelle de la partie utile du stick.

Pour essayer un autre profil sans modifier le fichier partagé :

```bash
cp pilotage_manette/config/manette_xbox.yaml /tmp/sealug-manette.yaml
# Modifier /tmp/sealug-manette.yaml, puis :
SEALUG_GAMEPAD_CONFIG=/tmp/sealug-manette.yaml ./simulation_eau/demarrer.sh --manette
```

## 6. Calibration avant le premier mouvement

Fermer les autres commandes de la simulation concernée. Il est possible de vérifier la manette sans lancer le bateau.

Dans un terminal :

```bash
source /opt/ros/humble/setup.bash
export ROS_LOCALHOST_ONLY=1 ROS_DOMAIN_ID=48
ros2 run joy game_controller_node --ros-args \
  -p device_id:=0 -p deadzone:=0.0 -p autorepeat_rate:=20.0 \
  -r joy:=/sealug/joy
```

Dans un deuxième terminal :

```bash
source /opt/ros/humble/setup.bash
export ROS_LOCALHOST_ONLY=1 ROS_DOMAIN_ID=48
ros2 topic echo /sealug/joy --no-daemon
```

Vérifier successivement le repos, le mouvement de chacun des deux axes, LB et A. Confirmer que les axes 0 et 1 et les boutons 9 et 0 correspondent effectivement à la manette. Les autres axes et boutons n'interviennent pas dans notre commande.

Pour observer la conversion sans moteur simulé, lancer l'adaptateur vers un topic de test dans un troisième terminal :

```bash
source /opt/ros/humble/setup.bash
export ROS_LOCALHOST_ONLY=1 ROS_DOMAIN_ID=48
python3 pilotage_manette/scripts/pilotage_manette.py \
  --config pilotage_manette/config/manette_xbox.yaml --topic /sealug/test_cmd_vel
```

Puis observer ce topic depuis un autre terminal configuré dans le même domaine. Si l'avant ou la rotation ont le mauvais signe, modifier `sign_forward` ou `sign_turn` à `-1`, puis relancer l'adaptateur. Ne pas corriger un mauvais sens de stick en inversant les articulations du bateau.

## 7. Essai matériel à consigner

Pour la première validation avec la vraie manette, relever le modèle, le mode USB/Bluetooth, l'identifiant SDL et la date. Confirmer : absence de mouvement au démarrage, autorisation par LB, avance et blocage du recul, rotation gauche/droite, neutralité du stick, relâchement de LB, arrêt A et comportement après déconnexion/reconnexion.

Ces observations ne sont pas encore renseignées : elles doivent être réalisées avec le matériel. En particulier, le test synthétique démontre le fonctionnement du délai en absence de messages, mais ne démontre pas à lui seul le comportement exact du pilote lors d'une perte radio Bluetooth.

## 8. Test automatique de l'adaptateur

Fermer toute session utilisant le domaine de test 47 :

```bash
source /opt/ros/humble/setup.bash
export ROS_LOCALHOST_ONLY=1 ROS_DOMAIN_ID=47
python3 pilotage_manette/tests/test_manette.py
```

Le test lance l'adaptateur et injecte des messages ROS réels. Il vérifie l'autorisation, les signes attendus, les amplitudes, la zone morte, la priorité de A, le délai de perte de messages, la reconnexion et le rejet de trames invalides. Aucun simulateur ni périphérique physique n'est nécessaire.

Référence amont : [ros-drivers/joystick_drivers — joy](https://github.com/ros-drivers/joystick_drivers/tree/ros2/joy). Les scripts de conversion et la logique d'autorisation sont propres à SEALUG.
