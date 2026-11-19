# Documentation technique SEALUG

**Public :** équipe projet et enseignants — niveau master / cycle ingénieur.  
**État décrit :** développement réalisé le 19 novembre 2026, sur Ubuntu 22.04, ROS 2 Humble et Gazebo Fortress.

Cette documentation explique les décisions et donne les moyens de reproduire le travail. Elle distingue les fonctionnalités testées, les hypothèses de simulation et les développements encore à réaliser.

| Document | Utilisation |
|---|---|
| [Architecture en briques](ARCHITECTURE.md) | Comprendre les dossiers et les interfaces |
| [Rapport technique](RAPPORT_TECHNIQUE.md) | Comprendre la démarche, les architectures, les difficultés et les apports du projet |
| [Installation et reproduction](INSTALLATION.md) | Préparer un poste et lancer les deux simulations |
| [Pilotage Xbox](MANETTE_XBOX.md) | Brancher, configurer, calibrer et tester la manette |
| [Origine des composants](PROVENANCE.md) | Retrouver les dépôts, les fichiers amont et nos contributions |
| [Validation et limites](VALIDATION.md) | Examiner les tests exécutés et ce qu'ils démontrent réellement |
| [Journal des décisions](JOURNAL.md) | Retracer la progression depuis les premières installations |

Pour une lecture académique, commencer par le rapport, puis consulter la provenance et la validation. Pour reprendre le projet en équipe, commencer par l'installation et le guide Xbox.

## Commandes essentielles

Depuis la racine du dépôt :

```bash
# Sol plat, clavier
./scripts/demarrer.sh

# Sol plat, Xbox
./scripts/demarrer.sh --manette

# Eau calme, clavier
./simulation_eau/demarrer.sh

# Eau calme, Xbox
./simulation_eau/demarrer.sh --manette
```

La manette physique n'était pas connectée lors de la préparation : l'adaptateur est testé par messages ROS 2 synthétiques. La reconnaissance et le sens des axes restent à confirmer sur le modèle Xbox utilisé.
