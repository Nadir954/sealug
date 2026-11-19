# SEALUG — simulation de catamaran sous ROS 2

Projet structuré en trois briques, pour **Ubuntu 22.04, ROS 2 Humble et Gazebo Fortress**. Dimensions du modèle : **28 × 20 × 10,5 cm**.

| Brique | Rôle | Documentation |
|---|---|---|
| `simulation_terre/` | Sol plat et roues cachées ; diagnostic des mouvements | [Guide](simulation_terre/README.md) |
| `simulation_eau/` | Flottabilité, résistance de l'eau et deux propulseurs | [Guide](simulation_eau/README.md) |
| `pilotage_manette/` | Pilotage Xbox configurable, réutilisable par les deux modèles | [Guide](pilotage_manette/README.md) |

## Lancer depuis la racine

```bash
# Choisir une commande :
./simulation_terre/demarrer.sh
./simulation_terre/demarrer.sh --manette
./simulation_eau/demarrer.sh
./simulation_eau/demarrer.sh --manette
```

Le clavier reste le mode par défaut. L'ancienne commande `./scripts/demarrer.sh` reste compatible et lance la version terrestre. Avec Xbox : relâcher puis maintenir LB, utiliser le stick gauche, A pour demander zéro.

## Rapport et reprise par l'équipe

La [documentation complète](docs/README.md) couvre le [rapport technique](docs/RAPPORT_TECHNIQUE.md), l'[installation](docs/INSTALLATION.md), l'[architecture en briques](docs/ARCHITECTURE.md), la [provenance des composants](docs/PROVENANCE.md), les [tests et limites](docs/VALIDATION.md) et le [guide Xbox](docs/MANETTE_XBOX.md).

Les paramètres aquatiques sont provisoires, à remplacer par les données des composants. L'eau est calme : pas encore de houle animée. Les tests physiques terre/eau et les tests ROS synthétiques Xbox ont réussi ; la calibration avec la vraie manette reste à faire. Aucun matériel réel n'est commandé.
