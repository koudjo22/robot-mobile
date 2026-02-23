#!/usr/bin/env python3
import rospy
import math
import time
import numpy as np
from std_msgs.msg import Int16
from sensor_msgs.msg import LaserScan
from PyQt5 import QtGui
from PyQt5.QtCore import Qt, QTimer, QPointF
from PyQt5.QtGui import QPainter, QColor, QPen, QPolygonF
from PyQt5.QtWidgets import QWidget
from scipy.spatial import ConvexHull
import itertools
import os

class LidarWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Carte LiDAR en temps réel (Grille Araignée)")
        self.setGeometry(100, 100, 600, 600)
        self.points = []
        self.initial_scale = 100

        self.scale = self.initial_scale
        self.scale_min = 10
        self.scale_max = 1000
        self.radial_spacing_base = 1.0
        self.num_radial_lines = 12

        self.stable_points = set()
        self.point_counts = {}
        self.persistence_threshold = 0.1
        self.decay_rate = 0.08

        self.initial_offset = QPointF(0, 0)
        self.offset = self.initial_offset
        self.last_mouse_pos_pan = None

        self.rotation_angle = 0.0
        self.last_mouse_pos_rotate = None
        self.rotating = False

        self.contour_points = []
        self.recognized_shape = None

        self.timer = QTimer()
        self.timer.timeout.connect(self.update)
        self.timer.start(50)

        self.setStyleSheet("background-color: rgb(10, 20, 100);")

        self.proximity_threshold = 0.15

        self.motor1_pub = rospy.Publisher('/motor1_speed', Int16, queue_size=1)
        self.motor2_pub = rospy.Publisher('/motor2_speed', Int16, queue_size=1)

        self.navigation_state = 'idle' # 'idle', 'turning', 'moving'
        self.target_angle = 0.0
        self.target_distance = 0.0
        self.turning_timer = QTimer()
        self.turning_timer.timeout.connect(self.execute_turn)
        self.moving_timer = QTimer()

        self.moving_timer.timeout.connect(self.execute_move)
        self.navigation_start_time = 0.0
        self.turning_duration = 0.0
        self.forward_duration = 0.0
        self.linear_speed = 0.2
        self.angular_speed = 1.0

        self.clicked_points = []

        self.last_wheel_click_time = 0
        self.double_click_interval = 0.3

        script_dir = os.path.dirname(__file__)
        image_path = os.path.join(script_dir, '/home/ros/catkin_ws/src/robot_control/scripts/robot.PNG')
        try:
            self.robot_image = QtGui.QPixmap(image_path)
            if self.robot_image.isNull():
                rospy.logwarn(f"Failed to load robot image from {image_path}")
        except Exception as e:
            rospy.logerr(f"Error loading robot image: {e}")
            self.robot_image = QtGui.QPixmap()

        self.base_robot_display_size_pixels = 40

        # --- Paramètres pour l'indicateur triangulaire ---
        self.indicator_color = QColor(0, 0, 255)
        self.indicator_size_factor = 0.8

        # --- Détection d'obstacles ---
        self.obstacle_distance_threshold = 0.45  # Distance critique en mètres
        self.obstacle_distance_threshold_side = 0.35
        self.frontal_obstacle_detected = False
        self.rear_obstacle_detected = False
        self.left_obstacle_detected = False  # AJOUT : Indicateur gauche
        self.right_obstacle_detected = False # AJOUT : Indicateur droite
        self.lidar_data = None # Pour stocker les dernières données LiDAR

        # Référence à l'UI principale (nécessaire pour vérifier le mode manuel et la vitesse actuelle)
        self.main_ui = None

        # AJOUT : Fenêtres angulaires pour détection latérale (en radians)
        # Ces valeurs peuvent nécessiter un ajustement précis en fonction du robot et du LiDAR.
        self.left_angular_range = (math.pi/2 - 0.3, math.pi/2 + 0.3) # Exemple: +/- ~17 degrés autour de 90 deg
        self.right_angular_range = (-math.pi/2 - 0.3, -math.pi/2 + 0.3) # Exemple: +/- ~17 degrés autour de -90 deg


    def interrupt_navigation(self):
        """Arrête la commande de navigation en cours d'exécution (navigation par clic sur carte)."""
        if self.navigation_state != 'idle':

            self.navigation_state = 'idle'
            self.turning_timer.stop()
            self.moving_timer.stop()
            self.motor1_pub.publish(Int16(data=0))
            self.motor2_pub.publish(Int16(data=0))
            print("Navigation par carte interrompue.")


    def extract_contour(self, points):
        if len(points) < 3:
            return []
        try:
            points_array = np.array(list(points))
            if points_array.shape[0] < 3:
                return []
            hull = ConvexHull(points_array)
            contour_points = [tuple(points_array[i]) for i in hull.vertices]
            return contour_points
        except Exception as e:
            if "QH6013" in str(e) and len(points) >= 2:
                 return list(points)
            return []


    def paintEvent(self, event):
        qp = QPainter(self)
        qp.setRenderHint(QPainter.Antialiasing)

        center_x_screen = self.width() / 2.0
        center_y_screen = self.height() / 2.0

        qp.save()

        qp.translate(center_x_screen, center_y_screen)
        qp.translate(self.offset)
        qp.rotate(self.rotation_angle)
        qp.translate(-center_x_screen, -center_y_screen)

        # === Début: Dessin de la grille en forme de toile d'araignée ===
        grid_pen = QPen(QColor(70, 80, 150), 1)
        qp.setPen(grid_pen)

        radial_spacing = self.radial_spacing_base
        if self.scale < 50:
            radial_spacing = 2.0
        elif self.scale < 20:
            radial_spacing = 5.0
        elif self.scale > 200:
            radial_spacing = 0.5
        elif self.scale > 500:
            radial_spacing = 0.2

        max_dist_x_from_center = max(center_x_screen, self.width() - center_x_screen)
        max_dist_y_from_center = max(center_y_screen, self.height() - center_y_screen)
        max_radius_screen = math.sqrt(max_dist_x_from_center**2 + max_dist_y_from_center**2)

        current_radius_world = radial_spacing
        while True:
            radius_screen = current_radius_world * self.scale
            if radius_screen > max_radius_screen * 1.1:
                break
            qp.drawEllipse(QPointF(center_x_screen, center_y_screen), radius_screen, radius_screen)
            current_radius_world += radial_spacing
            if radial_spacing <= 1e-6:
                 break
            if current_radius_world * self.scale < 1:
                 break

        for i in range(self.num_radial_lines):
            angle_degrees = i * (360.0 / self.num_radial_lines)
            angle_rad = math.radians(angle_degrees)
            end_x = center_x_screen + max_radius_screen * math.cos(angle_rad)
            end_y = center_y_screen + max_radius_screen * math.sin(angle_rad)
            qp.drawLine(QPointF(center_x_screen, center_y_screen), QPointF(end_x, end_y))

        # === Fin: Dessin de la grille en forme de toile d'araignée ===

        if self.contour_points:
             qp.setPen(QPen(Qt.green, 3))
             qp.setBrush(QColor(90, 90, 90, 230))
             polygon = QPolygonF()
             for p in self.contour_points:
                 screen_x = center_x_screen + p[0] * self.scale
                 screen_y = center_y_screen - p[1] * self.scale
                 polygon.append(QPointF(screen_x, screen_y))
             qp.drawPolygon(polygon)

        qp.setBrush(QColor(255, 0, 0))
        qp.setPen(QPen(Qt.red, 2))

        # Draw stable points
        point_size = 4
        for x, y in self.stable_points:
            screen_x = center_x_screen + x * self.scale
            screen_y = center_y_screen - y * self.scale
            qp.drawEllipse(QPointF(screen_x, screen_y), point_size / 2.0, point_size / 2.0)

        # --- Relier les points rouges proches par une ligne ---
        close_points_pen = QPen(QColor(200, 200, 200), 3)
        qp.setPen(close_points_pen)

        stable_points_list = list(self.stable_points)
        for p1, p2 in itertools.combinations(stable_points_list, 2):
            dist = math.sqrt((p2[0] - p1[0])**2 + (p2[1] - p1[1])**2)
            if dist <= self.proximity_threshold:
                screen_x1 = center_x_screen + p1[0] * self.scale
                screen_y1 = center_y_screen - p1[1] * self.scale
                screen_x2 = center_x_screen + p2[0] * self.scale
                screen_y2 = center_y_screen - p2[1] * self.scale
                qp.drawLine(QPointF(screen_x1, screen_y1), QPointF(screen_x2, screen_y2))

        # --- Dessiner l'image du robot ---
        if not self.robot_image.isNull():
            current_robot_size_pixels = (self.base_robot_display_size_pixels / 100.0) * self.scale

            scaled_robot_image = self.robot_image.scaled(int(current_robot_size_pixels), int(current_robot_size_pixels),
                                                          Qt.KeepAspectRatio, Qt.SmoothTransformation)

            image_width = scaled_robot_image.width()
            image_height = scaled_robot_image.height()

            draw_x = center_x_screen - image_width / 2.0
            draw_y = center_y_screen - image_height / 2.0
            qp.drawPixmap(int(draw_x), int(draw_y), scaled_robot_image)
        # --- Fin Dessin de l'image du robot ---

        # --- Dessiner l'indicateur triangulaire bleu avec dégradé ---
        qp.setPen(Qt.NoPen)

        if not self.robot_image.isNull():
            triangle_base_width = (self.base_robot_display_size_pixels * self.indicator_size_factor / 100.0) * self.scale
            triangle_height = (self.base_robot_display_size_pixels * self.indicator_size_factor * 1.2 / 100.0) * self.scale

            triangle = QPolygonF()
            triangle.append(QPointF(center_x_screen, center_y_screen))
            triangle.append(QPointF(center_x_screen + triangle_height, center_y_screen - triangle_base_width / 2.0))
            triangle.append(QPointF(center_x_screen + triangle_height, center_y_screen + triangle_base_width / 2.0))

            gradient_center = QPointF(center_x_screen, center_y_screen)
            gradient_radius = triangle_height * 1.2
            gradient = QtGui.QRadialGradient(gradient_center, gradient_radius)

            base_color = self.indicator_color
            gradient.setColorAt(0.0, base_color)
            gradient.setColorAt(1.0, QColor(base_color.red(), base_color.green(), base_color.blue(), 0))

            gradient.setColorAt(0.5, QColor(base_color.red(), base_color.green(), base_color.blueF(), 150))
            qp.setBrush(QtGui.QBrush(gradient))

            qp.drawPolygon(triangle)

        qp.setBrush(QColor(0, 255, 255))
        marker_size = 8
        for world_x, world_y in self.clicked_points:
            screen_x = center_x_screen + world_x * self.scale
            screen_y = center_y_screen - world_y * self.scale
            qp.drawEllipse(QPointF(screen_x, screen_y), marker_size / 2.0, marker_size / 2.0)
            
        qp.restore()

        # Draw scale bar (these are drawn relative to the widget, not the transformed map)
        scale_bar_length_pixels = 50
        real_distance = scale_bar_length_pixels / self.scale
        scale_text = f"{2*real_distance:.2f} m"

        scale_bar_y = self.height() - 30
        scale_bar_x = self.width() - 80

        scale_pen = QPen(Qt.white, 2)
        text_pen = QPen(Qt.white, 1)

        qp.setPen(scale_pen)
        qp.drawLine(scale_bar_x, scale_bar_y, scale_bar_x + scale_bar_length_pixels, scale_bar_y)
        qp.drawLine(scale_bar_x, scale_bar_y - 3, scale_bar_x, scale_bar_y + 3)
        qp.drawLine(scale_bar_x + scale_bar_length_pixels, scale_bar_y - 3, scale_bar_x + scale_bar_length_pixels, scale_bar_y + 3)

        qp.setPen(text_pen)
        font_metrics = qp.fontMetrics()
        text_width = font_metrics.horizontalAdvance(scale_text)
        text_x = scale_bar_x + (scale_bar_length_pixels - text_width) / 2
        text_y = scale_bar_y - 5
        qp.drawText(QPointF(text_x, text_y), scale_text)


    def update_lidar(self, data: LaserScan):
        if not self.isVisible():
            return

        self.lidar_data = data
        current_scan_points = set()
        angle = data.angle_min
        scan_has_frontal_obstacle = False
        scan_has_rear_obstacle = False
        scan_has_left_obstacle = False # AJOUT
        scan_has_right_obstacle = False # AJOUT


        for r in data.ranges:
            if data.range_min < r < data.range_max:
                # Convertir en coordonnées cartésiennes (x devant, y à gauche)
                x = r * math.cos(angle)
                y = r * math.sin(angle)
                point = (round(x, 2), round(y, 2))
                current_scan_points.add(point)

                if abs(angle) < 0.26 and r < self.obstacle_distance_threshold:
                     scan_has_frontal_obstacle = True

                if (angle > math.pi - 0.26 or angle < -math.pi + 0.26) and r < self.obstacle_distance_threshold:
                    scan_has_rear_obstacle = True

                if self.left_angular_range[0] < angle < self.left_angular_range[1] and r < self.obstacle_distance_threshold_side:
                     scan_has_left_obstacle = True

                if self.right_angular_range[0] < angle < self.right_angular_range[1] and r < self.obstacle_distance_threshold_side:
                    scan_has_right_obstacle = True


            angle += data.angle_increment

        self.frontal_obstacle_detected = scan_has_frontal_obstacle
        self.rear_obstacle_detected = scan_has_rear_obstacle
        self.left_obstacle_detected = scan_has_left_obstacle
        self.right_obstacle_detected = scan_has_right_obstacle



        if hasattr(self, 'main_ui') and self.main_ui is not None:
             if self.main_ui.navMal_radio.isChecked():
                 if self.navigation_state == 'idle':
                      is_moving_forward_manually = hasattr(self.main_ui, 'speed') and self.main_ui.speed > 0
                      is_moving_backward_manually = hasattr(self.main_ui, 'speed') and self.main_ui.speed < 0
                      is_turning_left_manually = hasattr(self.main_ui, 'turn_speed') and self.main_ui.turn_speed < 0 and self.main_ui.speed == 0
                      is_turning_right_manually = hasattr(self.main_ui, 'turn_speed') and self.main_ui.turn_speed > 0 and self.main_ui.speed == 0


                      stop_condition = False
                      if is_moving_forward_manually and self.frontal_obstacle_detected:
                          stop_condition = True
                      elif is_moving_backward_manually and self.rear_obstacle_detected:
                          stop_condition = True
                      elif is_turning_left_manually and self.left_obstacle_detected:
                          stop_condition = True
                      elif is_turning_right_manually and self.right_obstacle_detected:
                          stop_condition = True


                      if stop_condition:
                           # Arrêter les moteurs
                          self.motor1_pub.publish(Int16(data=0))
                          self.motor2_pub.publish(Int16(data=0))
                          # Mettre à jour les vitesses stockées dans l'UI principale à 0
                          if hasattr(self.main_ui, 'speed'):
                              self.main_ui.speed = 0
                          if hasattr(self.main_ui, 'turn_speed'):
                              self.main_ui.turn_speed = 0
                          # Optionnel : Déclencher une mise à jour de l'UI pour refléter l'arrêt si nécessaire


        # --- Fin Vérification et arrêt ---


        newly_seen_points = current_scan_points - set(self.point_counts.keys())
        for point in newly_seen_points:
            self.point_counts[point] = 1

        points_to_process = set(self.point_counts.keys())
        for point in points_to_process:
            if point in current_scan_points:
                 self.point_counts[point] = self.point_counts.get(point, 0) + 1
            else:
                self.point_counts[point] = self.point_counts.get(point, 0) * self.decay_rate
                if self.point_counts[point] < 0.5:
                    del self.point_counts[point]

        self.stable_points = {point for point, count in self.point_counts.items() if count >= self.persistence_threshold}
        self.points = list(current_scan_points)
        self.contour_points = self.extract_contour(self.stable_points)
        self.update()


    def wheelEvent(self, event):
        delta = event.angleDelta().y()
        zoom_factor = 1.1 if delta > 0 else (1 / 1.1)
        self.scale *= zoom_factor
        self.scale = max(self.scale_min, min(self.scale, self.scale_max))
        self.update()

    def mousePressEvent(self, event):
        # La vérification du mode manuel a déjà été ajoutée ici
        # Assurez-vous que self.main_ui est bien défini (passé depuis Ui_MainWindow)
        if hasattr(self, 'main_ui') and self.main_ui is not None and self.main_ui.navMal_radio.isChecked():
            if event.button() == Qt.LeftButton:
                click_pos = event.pos()
                screen_x = click_pos.x()
                screen_y = click_pos.y()
                center_x = self.width() / 2.0
                center_y = self.height() / 2.0

                # Convert screen coordinates to world coordinates considering pan and rotation
                translated_x = screen_x - center_x
                translated_y = screen_y - center_y

                pan_corrected_x = translated_x - self.offset.x()
                pan_corrected_y = translated_y - self.offset.y()

                angle_rad = math.radians(-self.rotation_angle)
                rotated_x = pan_corrected_x * math.cos(angle_rad) - pan_corrected_y * math.sin(angle_rad)
                rotated_y = pan_corrected_x * math.sin(angle_rad) + pan_corrected_y * math.cos(angle_rad)

                world_x = rotated_x / self.scale
                world_y = -rotated_y / self.scale

                self.clicked_points.clear()
                self.clicked_points.append((world_x, world_y))
                self.update()

                # L'appel à start_navigation se fait ici, il gérera la logique
                self.start_navigation(world_x, world_y)
            elif event.button() == Qt.MiddleButton:
                self.rotating = True
                self.last_mouse_pos_rotate = event.pos()
            elif event.button() == Qt.RightButton:
                self.last_mouse_pos_pan = event.pos()
        elif event.button() == Qt.MiddleButton: # Permettre la rotation même en mode auto
             self.rotating = True
             self.last_mouse_pos_rotate = event.pos()
        elif event.button() == Qt.RightButton: # Permettre le panning même en mode auto
             if self.last_mouse_pos_pan is not None:
                 delta = event.pos() - self.last_mouse_pos_pan
                 self.offset += delta
                 self.last_mouse_pos_pan = event.pos()
                 self.update()


    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.LeftButton:
             # Le panning avec le bouton gauche n'est autorisé qu'en mode manuel
             if hasattr(self, 'main_ui') and self.main_ui is not None and self.main_ui.navMal_radio.isChecked():
                 if self.last_mouse_pos_pan is not None:
                     delta = event.pos() - self.last_mouse_pos_pan
                     self.offset += delta
                     self.last_mouse_pos_pan = event.pos()
                     self.update()

        elif event.buttons() & Qt.MiddleButton and self.rotating and self.last_mouse_pos_rotate is not None:
            center = QPointF(self.width() / 2.0, self.height() / 2.0)
            vec1 = self.last_mouse_pos_rotate - center
            vec2 = event.pos() - center
            angle1 = math.atan2(vec1.y(), vec1.x())
            angle2 = math.atan2(vec2.y(), vec2.x())
            delta_angle_rad = angle2 - angle1

            self.rotation_angle += math.degrees(delta_angle_rad)
            self.rotation_angle = self.rotation_angle % 360.0

            self.last_mouse_pos_rotate = event.pos()
            self.update()
        elif event.buttons() & Qt.RightButton: # Panning avec bouton droit (autorisé même en auto)
            if self.last_mouse_pos_pan is not None:
                delta = event.pos() - self.last_mouse_pos_pan
                self.offset += delta
                self.last_mouse_pos_pan = event.pos()
                self.update()


    def start_navigation(self, target_x, target_y):
        """Démarre la séquence de navigation vers la cible (déclenchée par clic sur carte)."""
        # Interrompre toute navigation par carte existante
        self.interrupt_navigation()

        # S'assurer que le mode est manuel pour démarrer la navigation par carte
        if hasattr(self, 'main_ui') and self.main_ui is not None and self.main_ui.navMal_radio.isChecked():
             if self.navigation_state == 'idle':
                 dx = target_x
                 dy = target_y
                 # Calculer l'angle cible par rapport à l'orientation actuelle du robot (0 degrees = devant)
                 # En supposant que l'origine est le robot et qu'il regarde en +x sur la carte:
                 self.target_angle = math.atan2(dy, dx)
                 self.target_distance = math.sqrt(dx**2 + dy**2)

                 # Si la cible est très proche, ne pas lancer la navigation
                 if self.target_distance < 0.05:
                      self.clicked_points.clear()
                      self.update()
                      return

                 self.navigation_state = 'turning'
                 # Durée de rotation basée sur l'angle absolu à atteindre
                 self.turning_duration = abs(self.target_angle) / self.angular_speed

                 self.navigation_start_time = time.time()
                 self.turning_timer.start(50) # Intervalle du timer en ms
                 # print(f"Démarrage navigation par carte: Cible ({target_x:.2f}, {target_y:.2f}), Angle cible: {math.degrees(self.target_angle):.2f} deg, Distance cible: {self.target_distance:.2f} m")
             else:
                pass
                # print("Navigation déjà en cours ou non à l'état idle.")
        else:
            pass
            # print("Navigation par carte non autorisée en mode automatique.")


    def execute_turn(self):
        """Exécute l'étape de rotation de la navigation par carte."""
        if self.navigation_state == 'turning':
            elapsed_time = time.time() - self.navigation_start_time

            if elapsed_time < self.turning_duration:
                # La direction de rotation est donnée par le signe de l'angle cible
                turning_direction = math.copysign(1, self.target_angle)
                turning_speed = int(40 * turning_direction) # Ajustez la vitesse de rotation si nécessaire
                self.motor1_pub.publish(Int16(data=turning_speed))
                self.motor2_pub.publish(Int16(data=-turning_speed))
            else:
                 # Fin de la rotation
                 self.motor1_pub.publish(Int16(data=0))
                 self.motor2_pub.publish(Int16(data=0))
                 self.turning_timer.stop()
                 self.navigation_state = 'moving'
                 self.navigation_start_time = time.time()
                 self.forward_duration = self.target_distance / self.linear_speed

                 # Vérifier s'il y a un obstacle frontal avant de commencer l'avance après rotation (navigation par carte)
                 if self.frontal_obstacle_detected:
                    self.navigation_state = 'idle'
                    self.clicked_points.clear()
                    self.update()
                 else:
                    self.moving_timer.start(50)
        else:
            self.turning_timer.stop()


    def execute_move(self):
        """Exécute l'étape d'avance de la navigation par carte."""
        if self.navigation_state == 'moving':
            # Vérifier en permanence les obstacles frontaux pendant l'avance de la navigation par carte
            # Pour l'instant, cette méthode ne gère que l'avance dans la navigation par carte.
            # Si vous ajoutiez de la marche arrière dans la navigation par carte, il faudrait aussi vérifier les obstacles arrière ici.
            if self.frontal_obstacle_detected:
                self.motor1_pub.publish(Int16(data=0))
                self.motor2_pub.publish(Int16(data=0))
                self.moving_timer.stop()
                self.navigation_state = 'idle'
                self.clicked_points.clear()
                self.update()
                return

            elapsed_time = time.time() - self.navigation_start_time
            if elapsed_time < self.forward_duration:
                forward_speed = int(50)
                self.motor1_pub.publish(Int16(data=forward_speed))
                self.motor2_pub.publish(Int16(data=forward_speed))
            else:
                self.motor1_pub.publish(Int16(data=0))
                self.motor2_pub.publish(Int16(data=0))

                self.moving_timer.stop()
                self.navigation_state = 'idle'
                self.clicked_points.clear()
                self.update()
        else:
            self.moving_timer.stop()


    def mouseReleaseEvent(self, event):
        # Maintenir la logique existante pour les relâchements de boutons
        if event.button() == Qt.LeftButton:
            pass
        elif event.button() == Qt.MiddleButton:
            self.rotating = False
            self.last_mouse_pos_rotate = None
        elif event.button() == Qt.RightButton:
            self.last_mouse_pos_pan = None
            pass

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MiddleButton:
            self.scale = self.initial_scale
            self.offset = QPointF(0, 0)

            self.rotation_angle = 0.0
            self.update()

    def calculate_centroid(self, points):
        """Calcule le centroïde d'une liste de points."""
        if not points:
            return None
        x_sum = 0
        y_sum = 0
        valid_points_count = 0
        for p in points:
            if isinstance(p, (tuple, list)) and len(p) == 2 and all(isinstance(coord, (int, float)) for coord in p):
                x_sum += p[0]
                y_sum += p[1]
                valid_points_count += 1
            else:
                pass
        if valid_points_count > 0:
            return x_sum / valid_points_count, y_sum / valid_points_count
        return None


    def world_to_screen(self, world_x, world_y):
        """Convertit des coordonnées du monde en coordonnées de l'écran."""
        center_x_screen = self.width() / 2.0
        center_y_screen = self.height() / 2.0

        scaled_x = world_x * self.scale
        scaled_y = world_y * self.scale

        angle_rad = math.radians(self.rotation_angle)
        rotated_x = scaled_x * math.cos(angle_rad) - scaled_y * math.sin(angle_rad)
        rotated_y = scaled_x * math.sin(angle_rad) + scaled_y * math.cos(angle_rad)

        panned_x = rotated_x + self.offset.x()
        panned_y = rotated_y + self.offset.y()

        screen_x = center_x_screen + panned_x
        screen_y = center_y_screen - panned_y

        return screen_x, screen_y