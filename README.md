# 🏠 Robot Agent Immobilier — Robot Mobile ROS Noetic

![ROS Noetic](https://img.shields.io/badge/ROS-Noetic-blue)
![Python](https://img.shields.io/badge/Python-3.x-yellow)
![PyQt5](https://img.shields.io/badge/UI-PyQt5-green)
![LiDAR](https://img.shields.io/badge/Sensor-YDLidar%20X2-orange)
![Vision](https://img.shields.io/badge/Vision-YOLOv8%2FUltralytics-red)
![Project](https://img.shields.io/badge/Type-Final%20Academic%20Project-success)

## Description

**Robot Agent Immobilier** est un projet de robotique mobile développé sous **ROS1 Noetic**, visant à réaliser une **inspection intérieure assistée** (type *état des lieux* / *visite technique*).

Le système combine une interface PyQt5, la visualisation LiDAR en temps réel, le contrôle manuel/auto, la navigation locale par clic (sans odométrie), la détection d’objets par YOLO, et la génération de rapports PDF illustrés.

## Objectifs du projet
- Interface unifiée de pilotage/supervision
- Perception LiDAR YDLidar X2 pour sécurité locale
- Détection d’objets par caméra (YOLO)
- Navigation locale simple sans odométrie
- Rapport automatisé (CSV + PDF)
- Architecture modulaire Python/ROS

## Fonctionnalités principales
- Contrôle manuel et automatique du robot
- Affichage caméra + LiDAR + statuts de communication
- Détection d’obstacles (avant/arrière/gauche/droite)
- Navigation par clic sur carte LiDAR (zoom/pan/rotation)
- Détection d’objets YOLO + détections uniques + emojis
- Génération de rapports CSV/PDF illustrés
- Détection de portes (vision classique + YOLO)

## Architecture matérielle & logicielle
**Matériel** : Base mobile (4 moteurs connectés 2 à 2), Sabertooth, Raspberry Pi, Arduino Mega, YDLidar X2, caméra

**Logiciel** : ROS1 Noetic, Python 3, PyQt5, OpenCV, cv_bridge, Ultralytics YOLO, NumPy/SciPy, Pandas, FPDF

## Structure du projet (modules principaux)
```text
robot_control/
├── main.py
├── ui_main.py
├── ui_setup.py
├── ros_handlers.py
├── button_handlers.py
├── movement.py
├── map.py
├── object_detection.py
├── door_detector.py
├── door_detector_with_img.py
├── status_updates.py
├── generate_report.py
├── emoji.py
├── package.xml
├── CMakeLists.txt
└── assets/
```

## Topics ROS utilisés (résumé)
**Publishers** : `/motor1_speed`, `/motor2_speed`, `/robot_active`, `/nav_mode_commands`, `/door_detected`

**Subscribers** : `/scan`, `/video_feed` (ou `video_feed`), retours UI moteurs/robot actif

> Uniformiser `video_feed` vs `/video_feed` pour éviter les incohérences d’intégration.

## Installation
```bash
sudo apt update
sudo apt install -y \
  ros-noetic-rospy \
  ros-noetic-std-msgs \
  ros-noetic-sensor-msgs \
  ros-noetic-geometry-msgs \
  ros-noetic-actionlib \
  ros-noetic-actionlib-msgs \
  ros-noetic-cv-bridge
pip3 install -r requirements.txt
```

## Lancement
```bash
roscore
# Lancer les nœuds LiDAR / caméra / moteurs
rosrun robot_control main.py
```

Ou :
```bash
python3 main.py
```

## Rapports générés
Exemple de dossier de sortie :
```text
camera_reports/report_YYYY-MM-DD_HH-MM-SS/
```
Contenu typique : CSV des détections uniques, PDF illustré, images capturées.

## Résultats obtenus
- Intégration PyQt5 + ROS pour supervision temps réel
- Exploitation LiDAR pour visualisation et sécurité locale
- Navigation par clic fonctionnelle sans odométrie
- Intégration YOLO dans une application robotique
- Génération automatisée de rapports (CSV + PDF)
- Architecture modulaire extensible

## Limitations connues
- Pas d’odométrie (déplacements estimés)
- Dépendance aux conditions réelles (sol, batterie, calibration)
- Dépendances externes selon les versions (poids YOLO `.pt`, assets UI)

## Perspectives
- Odométrie / IMU / fusion capteurs (EKF)
- Fichiers `.launch` standardisés
- Paramétrage `.yaml`
- Cartographie / statistiques de mission
- Détection de portes plus robuste (fusion vision + LiDAR)

## Auteur
**Koudjo AGBEDANOU**  
Projet académique ISTY — Robot mobile ROS Noetic pour inspection intérieure assistée

## Licence
MIT (voir `LICENSE`)
