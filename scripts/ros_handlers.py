import rospy
import time
from std_msgs.msg import String, Int16, Bool
from sensor_msgs.msg import Image, LaserScan
from map import LidarWidget

def ros_init(self: 'Ui_MainWindow'):

    self.motor1_pub = rospy.Publisher('/motor1_speed', Int16, queue_size=10)
    self.motor2_pub = rospy.Publisher('/motor2_speed', Int16, queue_size=10)
    self.command_publisher = rospy.Publisher('/nav_mode_commands', String, queue_size=10)
    self.base_speed = 30
    self.max_speed = 127
    self.acceleration_rate = 20
    self.speed = 0
    self.turn_speed = 0
    self.last_press_time = {}

    self.navMal_radio.toggled.connect(self.nav_mode_changed)
    self.navAuto_radio.toggled.connect(self.nav_mode_changed)

    self.navMal_radio.setChecked(True)
    self.nav_mode_changed()
    self.pub = rospy.Publisher('/robot_active', Bool, queue_size=10)
    rospy.Subscriber('/robot_active', Bool, self.activation_callback)

def activation_callback(self: 'Ui_MainWindow', msg):
    # Juste pour vérifier que ça marche
    pass

# Dans ros_handlers.txt (partie de la fonction nav_mode_changed)
def nav_mode_changed(self: 'Ui_MainWindow'):
    if self.navMal_radio.isChecked():
        mode = "manual"
        self.navAuto_radio.setStyleSheet("font-size: 15px;\nfont-weight: normal;\ncolor: #FFFFFF;")
        self.navMal_radio.setStyleSheet("font-size: 20px;\nfont-weight: bold; color: #FFFFFF;")
        self.stop_pressed()
        self.pressed_btn()

    else: # Si self.navAuto_radio.isChecked() est True
        mode = "auto"
        self.lidar_display.interrupt_navigation()
        self.navMal_radio.setStyleSheet("font-size: 15px; font-weight: normal; color: #FFFFFF;")
        self.navAuto_radio.setStyleSheet("font-size: 20px;  font-weight: bold; color: #FFFFFF;")
        self.speed = 0
        self.turn_speed = 0
        self.last_press_time.clear()
        self.motor1_pub.publish(0)
        self.motor2_pub.publish(0)
        self.unpressed_btn()
        self.stop_btn.setText("START")
        try:
            self.stop_btn.clicked.disconnect()
        except TypeError:
            pass
        self.stop_btn.clicked.connect(self.toggle_start_stop)

    # Commenter ou supprimer les lignes suivantes pour ne plus envoyer la commande nav_mode
    # command_msg = String()
    # command_msg.data = f"nav_mode:{mode}"
    # self.command_publisher.publish(command_msg)

def video_subscriber(self: 'Ui_MainWindow'):
    rospy.Subscriber('video_feed', Image, self.image_callback)

def motor1_subscriber(self: 'Ui_MainWindow'):
    rospy.Subscriber('motor1_speed', Int16, self.motor1_speed_callback)

def motor2_subscriber(self: 'Ui_MainWindow'):
    rospy.Subscriber('motor2_speed', Int16, self.motor2_speed_callback)

def motor1_speed_callback(self: 'Ui_MainWindow', msg):
    self.last_motor1_time = time.time()
    vitesse_recue = msg.data
    self.current_motor1_speed = vitesse_recue
    self.motor1_info.setText(str(vitesse_recue))

def motor2_speed_callback(self: 'Ui_MainWindow', msg):
    self.last_motor2_time = time.time()
    vitesse_recue = msg.data
    self.current_motor2_speed = vitesse_recue
    self.motor2_info.setText(str(vitesse_recue))

def lidar_callback(self: 'Ui_MainWindow', msg):
    self.last_lidar_time = time.time()
    if isinstance(self.lidar_display, LidarWidget):
        self.lidar_display.update_lidar(msg)
    else:
        rospy.logwarn("Lidar display object is no longer valid.")

def lidar_subscriber(self: 'Ui_MainWindow'):
    rospy.Subscriber('/scan', LaserScan, self.lidar_callback)