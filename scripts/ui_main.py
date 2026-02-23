# ui_main.txt
import time
import os
import datetime
from sensor_msgs.msg import LaserScan, Image
from PyQt5 import QtCore, QtWidgets
from PyQt5.QtCore import QTimer
from ultralytics import YOLO
import traceback
import rospy
import sys
import subprocess

from ui_setup import (
    create_font,
    setup_title_widget,
    setup_central_widget,
    setup_cam_map_widget,
    setup_video_maps,
    setup_lidar_widget,
    zones_reconnaissance,
    listes_reconnaissance,
    objets1,
    objets2,
    objets3,
    objets4,
    objets5,
    setup_status_cmd_widget,
    setup_status_widget,
    setup_title_rbt_ctrl,
    setup_btn_widget,
    slider,
    on_value_changed,
    setup_nav_select_widget,
    infos,
    setup_status_widget_2,
    logo
)
from ros_handlers import (
    ros_init,
    activation_callback,
    nav_mode_changed,
    video_subscriber,
    motor1_subscriber,
    motor2_subscriber,
    motor1_speed_callback,
    motor2_speed_callback,
    lidar_subscriber
)
from button_handlers import (
    pressed_btn,
    unpressed_btn,
    toggle_start_stop,
    forward_pressed,
    backward_pressed,
    right_pressed,
    left_pressed,
    stop_pressed,
    camera_button_pressed,
    camera_button_released,
    lidar_button_pressed,
    lidar_button_released
)
from movement import move
from status_updates import set_label_status, update_communication_status
from object_detection import process_and_display_image, image_callback
from generate_report import generate_pdf_report


class Ui_MainWindow(QtCore.QObject):
    latest_image_msg = None
    display_timer = None
    lidar_data_received = QtCore.pyqtSignal(LaserScan)
    current_slider_value = 30

    unique_detections = {}
    reports_base_dir = "camera_reports"
    object_images_folder_name = "images"
    report_output_dir = None
    report_csv_filename = None
    report_pdf_filename = None

    motor1_pub = None
    motor2_pub = None
    command_publisher = None
    pub = None

    base_speed = 30
    max_speed = 127
    acceleration_rate = 20
    speed = 0
    turn_speed = 0
    last_press_time = {}

    last_camera_time = None
    last_lidar_time = None
    last_motor1_time = None
    last_motor2_time = None
    ros_communication_ok = True
    current_motor1_speed = "non reçu"
    current_motor2_speed = "non reçu"

    prev_frame_time = 0
    new_frame_time = 0
    fps = 0

    lidar_display = None

    is_reporting_active = False

    time_timer = None


    def setupUi(self, MainWindow):
        MainWindow.setObjectName("MainWindow")
        MainWindow.resize(1400, 850)
        MainWindow.setMinimumSize(QtCore.QSize(1400, 850))
        MainWindow.setStyleSheet("background-color: #000000;\nborder-radius: 20px")

        self.centralwidget = QtWidgets.QWidget(MainWindow)
        self.centralwidget.setObjectName("centralwidget")
        self.verticalLayout = QtWidgets.QVBoxLayout(self.centralwidget)

        self.unique_detections = {}

        self.report_output_dir = None
        self.report_csv_filename = None
        self.report_pdf_filename = None


        self.setup_title_widget()
        self.setup_central_widget()

        self.verticalLayout.addWidget(self.tittle_widget)
        self.verticalLayout.addWidget(self.central_widget)

        MainWindow.setCentralWidget(self.centralwidget)
        self.retranslateUi(MainWindow)
        QtCore.QMetaObject.connectSlotsByName(MainWindow)

        if self.lidar_display:
            self.lidar_data_received.connect(self.lidar_display.update_lidar)

        self.latest_image_msg = None
        self.display_timer = QtCore.QTimer()
        self.display_timer.timeout.connect(self.process_and_display_image)
        self.display_timer.setInterval(100)

        self.ros_init()
        self.video_subscriber()
        self.motor1_subscriber()
        self.motor2_subscriber()
        self.lidar_subscriber()

        self.time_timer = QTimer()
        self.time_timer.timeout.connect(self.update_title_time)
        self.time_timer.start(1000)

        if hasattr(self, 'pb5_31') and self.pb5_31:
             self.pb5_31.clicked.connect(self.open_reports_folder)


        try:
            model_path = os.path.join(os.path.dirname(__file__), 'yolov10n.pt')
            if not os.path.exists(model_path):
                 self.object_model = YOLO('yolov10n.pt')
            else:
                 self.object_model = YOLO(model_path)

            self.class_names = self.object_model.names
        except Exception as e:
            self.object_model = None
            self.class_names = {}
            rospy.logerr(f"Failed to load YOLO model: {e}")
            traceback.print_exc()


        self.status_timer = QTimer()
        self.status_timer.timeout.connect(self.update_communication_status)
        self.status_timer.start(1000)


    def initialize_report_session(self):
        self.unique_detections = {}
        timestamp = datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        self.report_output_dir = os.path.join(self.reports_base_dir, f"report_{timestamp}")
        self.report_csv_filename = os.path.join(self.report_output_dir, "unique_detections_report.csv")
        self.report_pdf_filename = os.path.join(self.report_output_dir, "camera_detection_report_with_images.pdf")

        try:
            os.makedirs(self.reports_base_dir, exist_ok=True)
            os.makedirs(self.report_output_dir, exist_ok=True)
        except OSError as e:
            rospy.logerr(f"Failed to create report directory {self.report_output_dir}: {e}")
            self.report_output_dir = None
            self.report_csv_filename = None
            self.report_pdf_filename = None


    def finalize_report_and_generate_pdf(self):
        if self.report_csv_filename and self.report_output_dir:
            self.save_unique_detections_to_csv()
            if os.path.exists(self.report_csv_filename):
                generate_pdf_report(self.report_csv_filename, self.report_pdf_filename)
            else:
                rospy.logwarn("CSV file not found, skipping PDF generation.")
        else:
            rospy.logerr("Report file paths not set up correctly. Cannot finalize report or generate PDF.")

    def open_reports_folder(self):
        reports_path = self.reports_base_dir
        if not os.path.exists(reports_path):
            try:
                os.makedirs(reports_path, exist_ok=True)
                rospy.loginfo(f"Created reports directory: {reports_path}")
            except OSError as e:
                rospy.logerr(f"Failed to create reports directory: {e}")
                return 

        try:
            if sys.platform == "win32":
                os.startfile(reports_path)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", reports_path])
            else: 
                subprocess.Popen(["xdg-open", reports_path]) 
        except FileNotFoundError:
            rospy.logerr(f"Could not find command to open folder on {sys.platform}. Please open '{reports_path}' manually.")
        except Exception as e:
            rospy.logerr(f"Error opening reports folder: {e}")


    def update_title_time(self):
        now = datetime.datetime.now()
        french_months = [
            "", "Janvier", "Février", "Mars", "Avril", "Mai", "Juin",
            "Juillet", "Août", "Septembre", "Octobre", "Novembre", "Décembre"
        ]
        formatted_date_time = now.strftime("%H-%M-%S") + "   " + \
                              now.strftime("%d") + "." + \
                              french_months[now.month] + "." + \
                              now.strftime("%Y")
        self.projectTittle_label.setText(formatted_date_time)


    def retranslateUi(self, MainWindow):
        _translate = QtCore.QCoreApplication.translate
        MainWindow.setWindowTitle(_translate("MainWindow", "MainWindow"))
        self.RbtCtrl_label.setText(_translate("MainWindow", "Control mode"))
        self.navMal_radio.setText(_translate("MainWindow", "Manual"))
        self.navAuto_radio.setText(_translate("MainWindow", "Auto."))
        self.nom1.setText(_translate("MainWindow", "Brice"))
        self.nom2.setText(_translate("MainWindow", "Marvin"))
        self.nom3.setText(_translate("MainWindow", "Koudjo"))
        self.nom3.setStyleSheet("font-weight: bold; color: white")
        self.nom4.setText(_translate("MainWindow", "Juvenal"))
        self.nom5.setText(_translate("MainWindow", "Paul"))
        self.nom6.setText(_translate("MainWindow", "Nathan"))
        self.nom7.setText(_translate("MainWindow", "Damien"))
        self.nom8.setText(_translate("MainWindow", "Yanis"))

        self.fil1.setText(_translate("MainWindow", "SEE4"))
        self.fil2.setText(_translate("MainWindow", "SEE4"))
        self.fil3.setText(_translate("MainWindow", "MT4"))
        self.fil4.setText(_translate("MainWindow", "IATIC4"))
        self.fil5.setText(_translate("MainWindow", "SEE4"))
        self.fil6.setText(_translate("MainWindow", "SEE4"))
        self.fil7.setText(_translate("MainWindow", "SEE4"))
        self.fil8.setText(_translate("MainWindow", "SNPI"))


    def set_label_status(self, label, status):
        set_label_status(self, label, status)

    def update_communication_status(self):
        update_communication_status(self)

    def ros_init(self):
        ros_init(self)

    def activation_callback(self, msg):
        activation_callback(self, msg)

    def nav_mode_changed(self):
        nav_mode_changed(self)

    def video_subscriber(self):
        video_subscriber(self)

    def motor1_subscriber(self):
        motor1_subscriber(self)

    def motor2_subscriber(self):
        motor2_subscriber(self)

    def motor1_speed_callback(self, msg):
        motor1_speed_callback(self, msg)

    def motor2_speed_callback(self, msg):
        motor2_speed_callback(self, msg)

    def lidar_callback(self, msg: LaserScan):
        self.last_lidar_time = time.time()
        self.lidar_data_received.emit(msg)

    def lidar_subscriber(self):
        lidar_subscriber(self)

    def pressed_btn(self):
        pressed_btn(self)

    def unpressed_btn(self):
        unpressed_btn(self)

    def toggle_start_stop(self, checked):
        toggle_start_stop(self, checked)

    def forward_pressed(self):
        forward_pressed(self)

    def backward_pressed(self):
        backward_pressed(self)

    def right_pressed(self):
        right_pressed(self)

    def left_pressed(self):
        left_pressed(self)

    def stop_pressed(self):
        stop_pressed(self)

    def camera_button_pressed(self):
        camera_button_pressed(self)

    def camera_button_released(self):
        camera_button_released(self)

    def lidar_button_pressed(self):
        lidar_button_pressed(self)

    def lidar_button_released(self):
        lidar_button_released(self)


    def move(self, key):
        move(self, key)

    @staticmethod
    def create_font(size=15, bold=True, weight=75):
        return create_font(size, bold, weight)

    def setup_title_widget(self):
        setup_title_widget(self)

    def setup_central_widget(self):
        setup_central_widget(self)

    def setup_cam_map_widget(self):
        setup_cam_map_widget(self)

    def setup_video_maps(self):
        setup_video_maps(self)

    def setup_lidar_widget(self):
        setup_lidar_widget(self)

    def zones_reconnaissance(self):
        zones_reconnaissance(self)

    def listes_reconnaissance(self):
        listes_reconnaissance(self)

    def objets1(self):
        objets1(self)

    def objets2(self):
        objets2(self)
    def objets3(self):
        objets3(self)

    def objets4(self):
        objets4(self)

    def objets5(self):
        objets5(self)

    def setup_status_cmd_widget(self):
        setup_status_cmd_widget(self)

    def setup_status_widget(self):
        setup_status_widget(self)

    def setup_title_rbt_ctrl(self):
        setup_title_rbt_ctrl(self)

    def setup_btn_widget(self):
        setup_btn_widget(self)

    def slider(self):
        slider(self)

    def on_value_changed(self, value):
        on_value_changed(self, value)
        self.current_slider_value = value
        if not self.navAuto_radio.isChecked():
            commanded_speed = 0

            if abs(self.speed) > 0:
                 commanded_speed = self.speed

            if commanded_speed != 0:
                 new_motor_speed_abs = int((self.current_slider_value / 100.0) * self.max_speed)
                 new_motor_speed_abs = min(new_motor_speed_abs, self.max_speed)
                 new_motor_speed = new_motor_speed_abs * (1 if commanded_speed > 0 else -1)
                 self.motor1_pub.publish(new_motor_speed)
                 self.motor2_pub.publish(new_motor_speed)

            elif abs(self.turn_speed) > 0 and self.speed == 0:
                 new_turn_speed_abs = int((self.current_slider_value / 100.0) * (self.max_speed / 2))
                 new_turn_speed = new_turn_speed_abs * (1 if self.turn_speed > 0 else -1)
                 if self.turn_speed > 0:
                     self.motor1_pub.publish(new_turn_speed)
                     self.motor2_pub.publish(-new_turn_speed)
                 else:
                     self.motor1_pub.publish(-new_turn_speed)
                     self.motor2_pub.publish(new_turn_speed)


    def setup_nav_select_widget(self):
        setup_nav_select_widget(self)

    def infos(self):
        infos(self)

    def setup_status_widget_2(self):
        setup_status_widget_2(self)

    def logo(self):
        logo(self)

    def process_and_display_image(self):
        process_and_display_image(self)

    def image_callback(self, msg: Image):
        image_callback(self, msg)

    def save_unique_detections_to_csv(self):
        report_filename = self.report_csv_filename
        image_full_dir = os.path.join(self.report_output_dir, self.object_images_folder_name)

        if not report_filename or not self.report_output_dir:
            rospy.logerr("Report file path not set up correctly. Cannot save unique detections.")
            return


        if not os.path.exists(image_full_dir):
             try:
                 os.makedirs(image_full_dir)
             except OSError as e:
                 rospy.logerr(f"Error creating image directory {image_full_dir}: {e}")
                 pass


        if not self.unique_detections:
            rospy.logwarn("Pas d\'objet enregistré.")
            return

        try:
            with open(report_filename, 'w', newline='') as f:
                f.write("Timestamp,ObjectName,Confidence,X1,Y1,X2,Y2,ImagePath\n")
                for obj_name in sorted(self.unique_detections.keys()):
                    data = self.unique_detections[obj_name]
                    image_path = data.get('image_path', '')
                    line = f"{data['timestamp']},{obj_name},{data['confidence']:.2f},{data['x1']},{data['y1']},{data['x2']},{data['y2']},{image_path}\n"
                    f.write(line)
        except IOError as e:
             rospy.logerr(f"Echec d\'écriture dans:  {report_filename}: {e}")
        except Exception as e:
             rospy.logerr(f"An unexpected error occurred while saving unique detections: {e}")
             traceback.print_exc()


    def close_report_file(self):
        if self.is_reporting_active and self.report_csv_filename:
             rospy.loginfo("Saving report on application exit...")
             self.save_unique_detections_to_csv()
             self.is_reporting_active = False