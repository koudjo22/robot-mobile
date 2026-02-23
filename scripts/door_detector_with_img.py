#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import rospy
from sensor_msgs.msg import Image
from std_msgs.msg import Bool
from cv_bridge import CvBridge, CvBridgeError
from ultralytics import YOLO
import cv2
import numpy as np
import time # Importation nécessaire pour rospy.get_time() si vous n'utilisez pas rospy.Time.now()

class YOLODoorDetector:
    """
    Nœud ROS pour la détection de portes à l'aide de YOLOv8.

    S'abonne à un flux d'images ROS, utilise un modèle YOLO pour détecter
    les objets et publie un message booléen indiquant si une porte est
    détectée de manière stable.
    """
    def __init__(self):
        """
        Initialise le détecteur de portes YOLO.
        """
        # Initialisation du nœud ROS
        rospy.init_node("yolo_door_detector", anonymous=True)
        rospy.loginfo("Nœud YOLO Door Detector initialisé.")

        # --- Configuration du modèle YOLO ---
        # Remplacez "yolov8n.pt" par le chemin de votre modèle YOLO
        # si vous avez un modèle entraîné spécifiquement pour les portes
        # (ex: "/chemin/vers/votre_modele_portes.pt").
        # Assurez-vous que votre modèle inclut la classe 'door'.
        try:
            self.model = YOLO("yolov8n.pt") # Charge le modèle YOLOv8 nano par défaut
            rospy.loginfo("Modèle YOLOv8 chargé.")
        except Exception as e:
            rospy.logerr(f"Erreur lors du chargement du modèle YOLO : {e}")
            rospy.signal_shutdown(f"Erreur lors du chargement du modèle YOLO : {e}")
            return

        # --- Configuration ROS ---
        self.bridge = CvBridge() # Outil pour convertir les messages Image ROS en images OpenCV

        # Abonnement au flux d'images. Remplacez "/video_feed" si le nom de votre topic d'image est différent.
        self.image_sub = rospy.Subscriber("/video_feed", Image, self.image_callback, queue_size=1)
        rospy.loginfo("Abonné au topic d'image : /video_feed")

        # Publication de l'état de détection de porte. Remplacez "/door_detected" si besoin.
        self.door_pub = rospy.Publisher("/door_detected", Bool, queue_size=1)
        rospy.loginfo("Publication sur le topic : /door_detected")

        # --- Logique de détection stable ---
        # Délai minimum pendant lequel une porte doit être détectée
        # continuellement pour être considérée comme "stable".
        self.stable_detection_time = 1.5  # en secondes
        self.last_seen_time = None # Timestamp de la dernière détection de porte
        self.door_detected = False # État actuel de la détection stable

    def image_callback(self, data):
        """
        Callback exécuté à la réception d'un nouveau message Image.

        Args:
            data (sensor_msgs.msg.Image): Le message image reçu.
        """
        try:
            # Convertir le message Image ROS en image OpenCV (format BGR 8 bits)
            frame = self.bridge.imgmsg_to_cv2(data, "bgr8")
        except CvBridgeError as e:
            rospy.logerr(f"Erreur CvBridge lors de la conversion de l'image : {e}")
            return

        # --- Exécution de l'inférence YOLO ---
        # Le paramètre verbose=False supprime les logs de l'inférence YOLO
        try:
            results = self.model(frame, verbose=False)[0] # Exécute la détection
        except Exception as e:
            rospy.logerr(f"Erreur lors de l'exécution de l'inférence YOLO : {e}")
            return

        door_found_in_frame = False # Drapeau pour savoir si une porte a été détectée dans cette image

        # --- Traitement des résultats de détection ---
        for box in results.boxes:
            cls_id = int(box.cls) # Identifiant de la classe détectée
            # Récupère le nom de la classe à partir de l'identifiant
            # Assurez-vous que results.names est accessible et correct pour votre modèle
            try:
                label = results.names[cls_id]
            except IndexError:
                rospy.logwarn(f"Classe ID {cls_id} non trouvée dans les noms du modèle.")
                continue # Passe à la boîte suivante si le label n'est pas trouvé

            # Vérifie si l'objet détecté est une porte (insensible à la casse)
            if label.lower() == "door":
                door_found_in_frame = True

                # --- Dessin des boîtes de détection ---
                # Coordonnées de la boîte (x1, y1) coin supérieur gauche, (x2, y2) coin inférieur droit
                x1, y1, x2, y2 = map(int, box.xyxy[0])

                # Dessine le rectangle autour de la porte
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2) # Vert, épaisseur 2

                # Dessine le label au-dessus de la boîte
                cv2.putText(frame, "Door", (x1, y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2) # Police, taille, couleur verte, épaisseur

        # --- Logique de détection stable dans le temps ---
        current_time = rospy.get_time() # Obtenir le temps actuel en secondes

        if door_found_in_frame:
            if self.last_seen_time is None:
                # Première détection de porte
                self.last_seen_time = current_time
                rospy.loginfo("Première détection de porte. Démarrage du compte à rebours stable.")
            elif current_time - self.last_seen_time >= self.stable_detection_time:
                # La porte a été détectée continuellement pendant le temps requis
                if not self.door_detected:
                    # Changement d'état : porte maintenant détectée de manière stable
                    self.door_detected = True
                    rospy.loginfo(f"✅ Porte détectée de façon stable ({self.stable_detection_time}s).")
                    # Publier l'état True
                    self.door_pub.publish(Bool(data=True))
        else:
            # Aucune porte détectée dans cette image
            if self.last_seen_time is not None:
                # Réinitialiser le compte à rebours si la porte n'est plus vue
                rospy.loginfo("Porte perdue de vue. Réinitialisation du compte à rebours stable.")
                self.last_seen_time = None

            if self.door_detected:
                # Changement d'état : porte n'est plus détectée de manière stable
                self.door_detected = False
                rospy.loginfo("❌ Aucune porte détectée de façon stable.")
                # Publier l'état False
                self.door_pub.publish(Bool(data=False))

        # --- Affichage du flux vidéo avec les détections ---
        cv2.imshow("YOLOv8 Door Detection", frame)
        # Traite les événements de la fenêtre OpenCV (nécessaire pour afficher l'image)
        cv2.waitKey(1)

    def run(self):
        """
        Lance la boucle principale du nœud ROS.
        """
        rospy.spin() # Maintient le nœud actif et traite les callbacks

if __name__ == '__main__':
    try:
        detector = YOLODoorDetector()
        detector.run()
    except rospy.ROSInterruptException:
        # Gère l'arrêt du nœud ROS
        rospy.loginfo("Arrêt du nœd YOLO Door Detector.")
        pass
    finally:
        # S'assure que les fenêtres OpenCV sont fermées à la fin
        cv2.destroyAllWindows()