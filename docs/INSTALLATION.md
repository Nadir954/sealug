# Installation et reproduction

## 1. Environnement retenu

La procédure cible un poste **Ubuntu 22.04 LTS x86-64** avec **ROS 2 Humble** et **Gazebo Fortress**. Elle reprend la combinaison utilisée pour le développement. Sur une autre version d'Ubuntu, il faut choisir une autre combinaison cohérente plutôt que substituer simplement le nom de distribution dans les commandes.

Vérifier le poste :

```bash
cat /etc/os-release
uname -m
df -h /
```

Pendant la préparation du poste d'origine, APT a annoncé environ 447 Mo de téléchargement et 2,1 Go supplémentaires pour l'ensemble demandé. Ce chiffre dépend des logiciels déjà installés : ce n'est pas un minimum garanti pour un poste neuf.

## 2. Configurer le dépôt ROS 2

### Installation automatisée

Depuis la racine du dépôt, sur Ubuntu 22.04 x86-64 :

```bash
./scripts/installer.sh
```

Lancer avec votre utilisateur habituel, sans préfixer la commande par `sudo` : le script le demande pour les opérations système. Il configure le dépôt ROS officiel si nécessaire, installe les dépendances terre/eau/manette et `xterm`, initialise rosdep et vérifie la présence des paquets ROS et de Gazebo. Il peut être relancé après correction d'une erreur ; il ne modifie pas `~/.bashrc`, ne compile pas le projet et ne lance pas de simulation. Les outils de formation optionnels de la section 3 ne sont pas inclus.

En cas d'erreur APT liée aux dépôts du poste, le script s'arrête : voir la section 8 pour le diagnostic. La procédure manuelle équivalente suit ci-dessous.

### Installation manuelle

Cette étape nécessite un compte autorisé à utiliser `sudo`. Le mot de passe est saisi dans le terminal ; il n'est pas écrit dans les scripts ni dans Git.

Sur un poste Ubuntu 22.04 avec des dépôts APT fonctionnels :

```bash
sudo apt-get update
sudo apt-get install -y curl software-properties-common locales
sudo add-apt-repository --no-update -y universe
sudo locale-gen en_US.UTF-8
export LANG=en_US.UTF-8
```

Nous avons utilisé le paquet officiel `ros2-apt-source` **1.3.0 pour Jammy**, qui configure le dépôt et sa confiance. Pour reproduire ce choix :

```bash
mkdir -p /tmp/sealug-install
curl -fL \
  https://github.com/ros-infrastructure/ros-apt-source/releases/download/1.3.0/ros2-apt-source_1.3.0.jammy_all.deb \
  -o /tmp/sealug-install/ros2-apt-source.deb
sudo dpkg -i /tmp/sealug-install/ros2-apt-source.deb
sudo apt-get update
```

Référence : [publication officielle ros-apt-source 1.3.0](https://github.com/ros-infrastructure/ros-apt-source/releases/tag/1.3.0). Si cette version n'est plus distribuée, consulter la procédure officielle de [ROS 2 Humble](https://docs.ros.org/en/humble/Installation/Ubuntu-Install-Debs.html) plutôt que télécharger un paquet d'une provenance différente.

## 3. Installer les dépendances

Le groupe suivant couvre les deux simulations et la préparation Xbox :

```bash
sudo apt-get install -y --no-remove \
  build-essential cmake git python3-yaml \
  python3-colcon-common-extensions python3-rosdep python3-vcstool \
  ros-humble-desktop ros-dev-tools \
  ros-humble-xacro ros-humble-robot-state-publisher \
  ros-humble-joint-state-publisher-gui liburdfdom-tools \
  ros-humble-ros-gz \
  ros-humble-ros2-control ros-humble-ros2-controllers \
  ros-humble-gz-ros2-control ros-humble-gz-ros2-control-demos \
  ros-humble-teleop-twist-keyboard ros-humble-joy
```

Les outils suivants ont aussi été installés pour les supports de formation et le diagnostic :

```bash
sudo apt-get install -y --no-remove \
  ros-humble-turtlesim ros-humble-rqt-common-plugins \
  ros-humble-rosbag2-storage-default-plugins mesa-utils
```

`--no-remove` fait échouer une opération qui nécessiterait une suppression de paquet ; il n'empêche pas les mises à jour nécessaires de dépendances. Gazebo Fortress et ses systèmes de flottabilité, d'hydrodynamique et de propulsion sont fournis par les dépendances de cette installation : aucun plugin maritime externe n'a été compilé pour la version actuelle.

## 4. Préparer le terminal et rosdep

Dans chaque terminal de travail :

```bash
source /opt/ros/humble/setup.bash
```

On peut ajouter cette ligne une seule fois à `~/.bashrc` pour les nouveaux terminaux Bash, en vérifiant qu'une autre distribution ROS n'y est pas déjà chargée.

Initialiser rosdep si le poste ne l'a jamais été :

```bash
if [ ! -f /etc/ros/rosdep/sources.list.d/20-default.list ]; then
  sudo rosdep init
fi
rosdep update --rosdistro humble
```

Cette initialisation a été réalisée pendant l'installation. Les scripts du projet utilisent néanmoins les dépendances explicitement installées ; ils ne lancent pas d'installation automatique à chaque démarrage.

## 5. Obtenir le dépôt privé

Le dépôt distant est [Nadir954/sealug](https://github.com/Nadir954/sealug). L'utilisateur doit y avoir accès avec son compte GitHub.

Pour un premier clonage :

```bash
git clone https://github.com/Nadir954/sealug.git "$HOME/sealug"
cd "$HOME/sealug"
```

Sur le poste déjà préparé, il existe dans `/home/nadir95400/sealug`. Il suffit d'y entrer ; ne pas cloner un second dépôt dans un sous-dossier du premier.

```bash
cd /home/nadir95400/sealug
git status
git pull --ff-only
```

Le dépôt a initialement été créé dans un dossier de travail, puis déplacé à cet emplacement. Les anciens répertoires générés `build/`, `install/` et `log/` ont été supprimés et le paquet reconstruit pour éviter les références absolues à l'ancien chemin.

## 6. Lancer les simulations

### Simulation terrestre

```bash
./scripts/demarrer.sh
```

Le script charge ROS 2, compile le paquet avec `colcon build --symlink-install --packages-select sealug`, charge l'overlay local, lance Gazebo et attend le contrôleur `propulsion`. Il ouvre ensuite le pilotage clavier dans le même terminal.

### Simulation aquatique

```bash
./simulation_eau/demarrer.sh
```

Cette version génère directement un monde SDF temporaire, lance Gazebo, le pont ROS/Gazebo et le contrôleur Python. Elle n'a pas besoin de compiler un plugin C++ ni de télécharger un modèle.

### Variante Xbox

```bash
./scripts/demarrer.sh --manette
# ou
./simulation_eau/demarrer.sh --manette
```

Ne lancer qu'une commande de pilotage pour chaque simulation. Le détail de la connexion et de la calibration se trouve dans [MANETTE_XBOX.md](MANETTE_XBOX.md).

## 7. Repères de diagnostic

| Version | Domaine ROS | Partition Gazebo | Commande de mouvement | Journal |
|---|---:|---|---|---|
| Terre | 42 | `sealug` | `/propulsion/cmd_vel_unstamped` | `log/simulation.log` |
| Eau | 45 | `sealug_eau` | `/sealug_eau/cmd_vel` | `simulation_eau/log/simulation.log` |

Pour observer la version terrestre depuis un autre terminal :

```bash
source /opt/ros/humble/setup.bash
export ROS_LOCALHOST_ONLY=1 ROS_DOMAIN_ID=42 IGN_PARTITION=sealug
ros2 topic list -t
ros2 control list_controllers
```

Pour l'eau :

```bash
source /opt/ros/humble/setup.bash
export ROS_LOCALHOST_ONLY=1 ROS_DOMAIN_ID=45 IGN_PARTITION=sealug_eau
ros2 topic list -t
ros2 topic echo /sealug_eau/odom --once --no-daemon
```

La version aquatique utilise un contrôleur Python et les systèmes de Gazebo ; elle n'a pas le contrôleur différentiel `propulsion` de la version terrestre. Il est donc normal de ne pas y retrouver la même liste ros2_control.

Vérifications complémentaires :

```bash
ros2 doctor --report
ros2 pkg prefix ros_gz_sim
ros2 pkg prefix gz_ros2_control
ros2 run joy joy_enumerate_devices
```

## 8. Problèmes d'installation rencontrés sur le poste d'origine

Cette section décrit un diagnostic historique. Les opérations spécifiques au poste ne doivent pas être reproduites automatiquement sur tous les ordinateurs.

Plusieurs dépôts tiers présentaient des signatures non vérifiables ; un autre annonçait un changement de libellé. Une mise à jour globale des index APT échouait donc avant l'installation de ROS. Nous avons constitué une sélection temporaire de sources, avec les dépôts Ubuntu et ROS, plutôt que désactiver la vérification des signatures ou accepter tous les changements des dépôts tiers.

Une seconde difficulté concernait PostgreSQL : `libpq5` était déjà installé depuis PGDG dans une version plus récente que celle d'Ubuntu, tandis que la résolution de `libpq-dev` utilisait la version Ubuntu. Nous avons ajouté le dépôt PGDG déjà configuré sur ce poste à la sélection, puis exécuté une simulation APT avant l'installation réelle. Les versions ont ainsi été résolues sans rétrogradation arbitraire de `libpq5`.

La liste finale propre à ce poste comportait donc Ubuntu, ROS et PGDG. Cette sélection n'a pas réparé les signatures des autres dépôts. En cas de même symptôme sur une autre machine, examiner `apt-cache policy`, la version installée et la provenance des dépendances avant toute modification de sources.

## 9. Références de versions observées

Au moment de la documentation :

| Paquet | Version observée |
|---|---|
| `ros-humble-ros-gz` | `0.244.27-1jammy.20261110.143018` |
| `ros-humble-gz-ros2-control` | `0.7.21-1jammy.20261110.120209` |
| `ros-humble-ros2-controllers` | `2.54.1-1jammy.20261110.130111` |
| `ros-humble-joy` | `3.3.0-1jammy.20261110.095931` |

Ces valeurs constituent une trace de l'environnement, pas un verrouillage de toutes les dépendances. Un clonage du dépôt ne suffit pas à figer les versions APT ; pour une reproductibilité stricte, il faudrait compléter ce travail par un environnement conteneurisé ou des snapshots de paquets.
