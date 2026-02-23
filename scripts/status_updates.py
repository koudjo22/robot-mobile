import time

def set_label_status(self: 'Ui_MainWindow', label, status):
    if status == "OK":
        label.setText("OK")
        label.setStyleSheet("color: #00FF00;")
    elif status == "en cours...":
        label.setText("en cours...")
        label.setStyleSheet("color: #FFA500;")
    elif status == "non recu":
        label.setText("non recu")
        label.setStyleSheet("color: #FF0000;")
    else:
        label.setText(str(status))
        label.setStyleSheet("color: #FFFFFF;\nfont-weight: bold;")

def update_communication_status(self: 'Ui_MainWindow'):
    current_time = time.time()
    camera_status = "non recu"
    motor1_status = "non recu"
    motor2_status = "non recu"
    lidar_status = "non recu"
    ros_status = "non recu"

    # Vérifier l'état de la caméra
    if self.last_camera_time is not None:
        if current_time - self.last_camera_time < 2:
            camera_status = "OK"
        elif current_time - self.last_camera_time < 5:
            camera_status = "en cours..."

    # Vérifier l'état du lidar
    if self.last_lidar_time is not None:
        if current_time - self.last_lidar_time < 2:
            lidar_status = "OK"
        elif current_time - self.last_lidar_time < 5:
            lidar_status = "en cours..."

    # Vérifier l'état des moteurs (avec gestion de l'état initial)
    if self.last_motor1_time is not None:
        if current_time - self.last_motor1_time < 2000:
            motor1_status = self.current_motor1_speed  # Utilisez l'état actuel
        elif current_time - self.last_motor1_time < 5000:
            motor1_status = "en cours..."
    else:
        motor1_status = self.current_motor1_speed  # Utilisez l'état actuel

    if self.last_motor2_time is not None:
        if current_time - self.last_motor2_time < 2000:
            motor2_status = self.current_motor2_speed  # Utilisez l'état actuel
        elif current_time - self.last_motor2_time < 5000:
            motor2_status = "en cours..."
    else:
        motor2_status = self.current_motor2_speed  # Utilisez l'état actuel

    if self.ros_communication_ok:
        ros_status = "OK"
    else:
        ros_status = "non recu"

    self.set_label_status(self.camState_info_label, camera_status)
    self.set_label_status(self.lidarStatus_info_label, lidar_status)
    self.set_label_status(self.motor1_info, motor1_status)
    self.set_label_status(self.motor2_info, motor2_status)
    self.set_label_status(self.comState_info_label,  ros_status)