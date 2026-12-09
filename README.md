# SEALUG — simulation de catamaran sous ROS 2

Projet structuré en trois briques, pour **Ubuntu 22.04, ROS 2 Humble et Gazebo Fortress**. Dimensions du modèle : **28 × 20 × 10,5 cm**.

| Brique | Rôle | Documentation |
|---|---|---|
| `simulation_terre/` | Sol plat et roues cachées ; diagnostic des mouvements | [Guide](simulation_terre/README.md) |
| `simulation_eau/` | Flottabilité, résistance de l'eau et deux propulseurs | [Guide](simulation_eau/README.md) |
| `pilotage_manette/` | Pilotage Xbox configurable, réutilisable par les deux modèles | [Guide](pilotage_manette/README.md) |

## Lancer depuis la racine

Sur un nouveau poste **Ubuntu 22.04 x86-64**, installer d'abord les dépendances :

```bash
./scripts/installer.sh
```

Le script demande `sudo` pour installer ROS 2 Humble, Gazebo Fortress et les dépendances terre/eau/manette. Il ne lance pas la simulation. Voir le [guide d'installation](docs/INSTALLATION.md) pour la procédure détaillée.

```bash
# Choisir une commande :
./simulation_terre/demarrer.sh
./simulation_terre/demarrer.sh --manette
./simulation_eau/demarrer.sh
./simulation_eau/demarrer.sh --manette
```

Le clavier reste le mode par défaut. L'ancienne commande `./scripts/demarrer.sh` reste compatible et lance la version terrestre. Avec Xbox : relâcher puis maintenir LB, utiliser le stick gauche, A pour demander zéro.

## Modifier les dimensions du modèle

Les cotes sont en **mètres** : `0.30` correspond à 30 cm. Les versions terre et eau ont des configurations indépendantes ; modifier les deux fichiers pour conserver le même gabarit dans les deux simulations. Arrêter la simulation avant de modifier les paramètres, puis la relancer.

### Version terrestre

Modifier [simulation_terre/config/dimensions.yaml](simulation_terre/config/dimensions.yaml) :

| Paramètres | Dimensions concernées |
|---|---|
| `hull_length`, `hull_width`, `hull_height` | Longueur, largeur et hauteur de chaque flotteur |
| `hull_spacing` | Distance entre les axes des deux flotteurs ; largeur extérieure = `hull_spacing + hull_width` |
| `deck_length`, `deck_width`, `deck_thickness` | Longueur, largeur et épaisseur du pont |
| `box_length`, `box_width`, `box_height` | Dimensions du boîtier |
| `wheel_radius` | Rayon des roues cachées utilisées pour le déplacement |

Toutes les valeurs doivent être strictement positives. L'entraxe des roues et leur rayon sont transmis automatiquement au contrôleur au lancement. Par exemple, pour une largeur extérieure de 24 cm avec des flotteurs de 5 cm, régler `hull_spacing: 0.19` et `hull_width: 0.05`.

Les positions verticales du pont et du boîtier, ainsi que certains accessoires, sont fixées dans [simulation_terre/urdf/catamaran.urdf.xacro](simulation_terre/urdf/catamaran.urdf.xacro). Les ajuster aussi si les nouvelles cotes créent des chevauchements ou des espaces. Les masses et les inerties de ce modèle ne sont pas recalculées automatiquement.

Depuis la racine, relancer avec `./simulation_terre/demarrer.sh` : le script reconstruit le paquet avant le lancement.

### Version aquatique

Modifier le groupe `geometry` dans [simulation_eau/parametres.yaml](simulation_eau/parametres.yaml) : `length`, `width`, `height` définissent l'enveloppe du bateau ; `hull_length`, `hull_width`, `hull_height` et `hull_spacing` définissent les flotteurs. Le pont et le boîtier sont dimensionnés automatiquement à partir de ces valeurs.

Respecter les contraintes du générateur :

- Toutes les dimensions sont strictement positives.
- `width = hull_spacing + hull_width` et `hull_spacing > hull_width`.
- `hull_length < length` et `hull_height < 0.7 × height`.

Pour le même exemple de largeur de 24 cm, régler `geometry.width: 0.24` et `geometry.hull_spacing: 0.19`, en conservant `geometry.hull_width: 0.05` (modifier les clés dans le groupe YAML existant).

Adapter aussi `thrusters.spacing_m`, `position_x_m` et `position_z_m` à la position souhaitée des propulseurs. Mettre à jour la masse chargée (`mass.total_kg`), le centre de gravité et les inerties si nécessaire ; `mass.inertia_kg_m2: null` active une estimation automatique. Le volume des flotteurs change leur capacité de flottabilité ; le générateur signale si leur capacité seule ne suffit pas à porter la masse indiquée. Les coefficients de résistance de l'eau restent à ajuster aux nouvelles dimensions.

Depuis la racine, relancer avec `./simulation_eau/demarrer.sh` : le monde est régénéré depuis le YAML à chaque lancement. Les tests physiques existants sont calibrés pour les dimensions initiales et peuvent nécessiter une adaptation.

## Résistance de l'eau (frottements)

La simulation aquatique inclut une résistance à l'avancement et aux rotations grâce au plugin **Hydrodynamics** de Gazebo. Lorsque les propulseurs sont coupés, cette résistance dissipe progressivement l'élan du bateau : il ne s'arrête pas instantanément.

Les coefficients se règlent dans la section `drag` de [simulation_eau/parametres.yaml](simulation_eau/parametres.yaml) :

```yaml
drag:
  linear: [1.0, 2.0, 4.0, 0.02, 0.03, 0.015]
  quadratic: [2.0, 4.0, 6.0, 0.02, 0.03, 0.02]
```

Chaque liste contient six coefficients, dans cet ordre : **translation avant/arrière (x), latérale (y), verticale (z), roulis, tangage, lacet**. `linear` donne une résistance proportionnelle à la vitesse ; `quadratic` donne une résistance proportionnelle au carré de la vitesse, opposée au mouvement. Les vitesses de translation sont relatives au courant défini par `water.current_m_s` (nul par défaut).

Utiliser des coefficients positifs ou nuls : le générateur applique automatiquement les signes attendus par Gazebo. Augmenter un coefficient renforce la résistance sur l'axe concerné ; par exemple, les premiers éléments règlent le freinage en ligne droite et les sixièmes le freinage en rotation autour de l'axe vertical. Arrêter puis relancer avec `./simulation_eau/demarrer.sh` pour appliquer les changements.

Ces valeurs sont des hypothèses à calibrer par essais. Elles restent constantes : elles ne sont pas recalculées selon la surface immergée ou les dimensions du bateau. Le modèle représente un amortissement simplifié, sans simulation détaillée de l'écoulement ni des vagues. Voir aussi le [guide aquatique](simulation_eau/README.md).

## Rapport et reprise par l'équipe

La [documentation complète](docs/README.md) couvre le [rapport technique](docs/RAPPORT_TECHNIQUE.md), l'[installation](docs/INSTALLATION.md), l'[architecture en briques](docs/ARCHITECTURE.md), la [provenance des composants](docs/PROVENANCE.md), les [tests et limites](docs/VALIDATION.md) et le [guide Xbox](docs/MANETTE_XBOX.md).

Les paramètres aquatiques sont provisoires, à remplacer par les données des composants. L'eau est calme : pas encore de houle animée. Les tests physiques terre/eau et les tests ROS synthétiques Xbox ont réussi ; la calibration avec la vraie manette reste à faire. Aucun matériel réel n'est commandé.
