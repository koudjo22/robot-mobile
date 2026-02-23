
def move(self: 'Ui_MainWindow', direction):
    # On s' assure d'être en mode manuel pour que les boutons aient un effet
    if not self.navAuto_radio.isChecked():
        motor_speed_magnitude = int((self.current_slider_value / 100.0) * self.max_speed)
        motor_speed_magnitude = min(motor_speed_magnitude, self.max_speed)

        if direction == 'forward':
            # Vérifier s'il y a un obstacle frontal détecté par le LiDAR
            if hasattr(self, 'lidar_display') and self.lidar_display is not None and self.lidar_display.frontal_obstacle_detected:
                # Obstacle détecté devant, arrêter les moteurs
                self.speed = 0
                self.motor1_pub.publish(0)
                self.motor2_pub.publish(0)
            else:
                # Pas d'obstacle ou lidar_display non disponible, avancer normalement
                self.speed = motor_speed_magnitude
                self.turn_speed = 0
                self.motor1_pub.publish(self.speed)
                self.motor2_pub.publish(self.speed)

        elif direction == 'backward':
            # Vérifier s'il y a un obstacle arrière détecté par le LiDAR
            if hasattr(self, 'lidar_display') and self.lidar_display is not None and self.lidar_display.rear_obstacle_detected:
                 # Obstacle détecté derrière, arrêter les moteurs
                 self.speed = 0
                 self.motor1_pub.publish(0)
                 self.motor2_pub.publish(0)
            else:
                # Pas d'obstacle arrière, reculer normalement
                self.speed = -motor_speed_magnitude
                self.turn_speed = 0
                self.motor1_pub.publish(self.speed)
                self.motor2_pub.publish(self.speed)

        elif direction == 'left':
            if hasattr(self, 'lidar_display') and self.lidar_display is not None and self.lidar_display.left_obstacle_detected:
                 # Obstacle détecté à gauche, empêcher la rotation
                 self.speed = 0
                 self.turn_speed = 0
                 self.motor1_pub.publish(0)
                 self.motor2_pub.publish(0)
            else:
                # Pas d'obstacle à gauche, tourner normalement
                turn_motor_speed = int((self.current_slider_value / 100.0) * (self.max_speed))
                self.speed = 0
                self.turn_speed = -turn_motor_speed
                self.motor1_pub.publish(turn_motor_speed)
                self.motor2_pub.publish(-turn_motor_speed)

        elif direction == 'right':
            # AJOUT : Vérifier s'il y a un obstacle à droite détecté par le LiDAR
            if hasattr(self, 'lidar_display') and self.lidar_display is not None and self.lidar_display.right_obstacle_detected:
                 # Obstacle détecté à droite, empêcher la rotation
                 self.speed = 0
                 self.turn_speed = 0
                 self.motor1_pub.publish(0)
                 self.motor2_pub.publish(0)
            else:
                # Pas d'obstacle à droite, tourner normalement
                turn_motor_speed = int((self.current_slider_value / 100.0) * (self.max_speed))
                self.speed = 0
                self.turn_speed = turn_motor_speed
                self.motor1_pub.publish(-turn_motor_speed)
                self.motor2_pub.publish(turn_motor_speed)

        elif direction == 'stop':
            self.speed = 0
            self.turn_speed = 0
            self.motor1_pub.publish(0)
            self.motor2_pub.publish(0)