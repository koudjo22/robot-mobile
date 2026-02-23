# button_handlers.txt
from std_msgs.msg import Bool

def pressed_btn(self: 'Ui_MainWindow'):
    self.Fwd_btn.setText("↑")
    self.back_btn.setText("↓")
    self.stop_btn.setText("STOP")
    self.left_btn.setText("←")
    self.Right_btn.setText("→")

    self.Right_btn.setStyleSheet("background-color: green;\ncolor: #FFFFFF; font-size: 30px; font-weight: bold")
    self.Fwd_btn.setStyleSheet("background-color: green; color: #FFFFFF; font-size: 30px; font-weight: bold")
    self.left_btn.setStyleSheet("background-color: green; color: #FFFFFF; font-size: 30px; font-weight: bold")
    self.back_btn.setStyleSheet("background-color: green; color: #FFFFFF; font-size: 30px; font-weight: bold")
    self.stop_btn.setStyleSheet("background-color: darkred; color: #FFFFFF; font-size: 20px; font-weight: bold")

    self.Fwd_btn.setChecked(True)
    self.back_btn.setChecked(True)
    self.stop_btn.setChecked(True)
    self.left_btn.setChecked(True)
    self.Right_btn.setChecked(True)

    self.Fwd_btn.clicked.connect(self.forward_pressed)
    self.back_btn.clicked.connect(self.backward_pressed)
    self.stop_btn.clicked.connect(self.stop_pressed)
    self.left_btn.clicked.connect(self.left_pressed)
    self.Right_btn.clicked.connect(self.right_pressed)

def unpressed_btn(self: 'Ui_MainWindow'):
    self.Fwd_btn.setChecked(False)
    self.back_btn.setChecked(False)
    self.left_btn.setChecked(False)
    self.Right_btn.setChecked(False)

    self.Fwd_btn.setText("")
    self.back_btn.setText("")
    self.stop_btn.setText("START")
    self.left_btn.setText("")
    self.Right_btn.setText("")

    self.Right_btn.setStyleSheet("background-color: #424242;\ncolor: #FFFFFF;")
    self.Fwd_btn.setStyleSheet("background-color: #424242; color: #FFFFFF;")
    self.left_btn.setStyleSheet("background-color: #424242; color: #FFFFFF;")
    self.back_btn.setStyleSheet("background-color: #424242; color: #FFFFFF;")
    self.stop_btn.setStyleSheet("background-color: #1976D2; color: #FFFFFF; font-size: 20px; font-weight: bold")

    try:
        self.Fwd_btn.clicked.disconnect()
    except TypeError:
        pass
    try:
        self.back_btn.clicked.disconnect()
    except TypeError:
        pass
    try:
        self.left_btn.clicked.disconnect()
    except TypeError:
        pass
    try:
        self.Right_btn.clicked.disconnect()
    except TypeError:
        pass
    # Disconnect stop_btn from stop_pressed if it's connected
    try:
        self.stop_btn.clicked.disconnect(self.stop_pressed)
    except TypeError:
        pass


    self.stop_btn.setChecked(False)

def toggle_start_stop(self: 'Ui_MainWindow', checked):
    if self.navAuto_radio.isChecked():
        if self.stop_btn.text() == "START":
            # Passage en mode actif → robot ON et début de l'enregistrement du rapport
            self.stop_btn.setText("STOP")
            self.stop_btn.setStyleSheet("background-color: darkred; color: #FFFFFF;\nfont-size: 20px;\nfont-weight: bold")
            self.speed = 0
            self.turn_speed = 0
            self.last_press_time.clear()
            self.motor1_pub.publish(0)
            self.motor2_pub.publish(0)

            self.pub.publish(Bool(data=True))  # Active le robot
            self.is_reporting_active = True # Start reporting
            self.initialize_report_session() # Initialize a new report session

        else:
            # Passage en mode inactif → robot OFF et arrêt de l'enregistrement du rapport
            self.stop_btn.setText("START")
            self.stop_btn.setStyleSheet("background-color: #1976D2; color: #FFFFFF; font-size: 20px; font-weight: bold")

            self.pub.publish(Bool(data=False))
            self.is_reporting_active = False # Stop reporting
            # Call the new method to save CSV and generate PDF
            self.finalize_report_and_generate_pdf()


    else:
        # Manual mode
        self.lidar_display.interrupt_navigation()
        self.stop_pressed()


def forward_pressed(self: 'Ui_MainWindow'):
    self.lidar_display.interrupt_navigation()
    self.move('forward')

def backward_pressed(self: 'Ui_MainWindow'):
    self.lidar_display.interrupt_navigation()
    self.move('backward')

def right_pressed(self: 'Ui_MainWindow'):
    self.lidar_display.interrupt_navigation()
    self.move('right')

def left_pressed(self: 'Ui_MainWindow'):
    self.lidar_display.interrupt_navigation()
    self.move('left')

def stop_pressed(self: 'Ui_MainWindow'):
    self.lidar_display.interrupt_navigation()
    if not self.navAuto_radio.isChecked():
        self.move('stop')
    else:
        pass

def camera_button_pressed(self: 'Ui_MainWindow'):
    self.Cam_btn.setStyleSheet("border: 1px solid\n#FFFFFF; color: #FFFFFF; background-color: #555555; text-align: left; border-radius: 5px;")

def camera_button_released(self: 'Ui_MainWindow'):
    self.Cam_btn.setStyleSheet("border: 1px solid #FFFFFF; color: #FFFFFF; background-color: #333333; text-align: left; border-radius: 5px;")

def lidar_button_pressed(self: 'Ui_MainWindow'):
    self.lidar_btn.setStyleSheet("border: 0.5px solid #FFFFFF; color: #FFFFFF; background-color: #555555; text-align: left; border-radius: 5px;")

def lidar_button_released(self: 'Ui_MainWindow'):
    self.lidar_btn.setStyleSheet("border: 0.5px solid #FFFFFF; color: #FFFFFF; background-color: #333333; text-align: left; border-radius: 5px;")