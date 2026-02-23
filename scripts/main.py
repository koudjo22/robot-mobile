#!/usr/bin/env python3
import sys
import os
script_dir = os.path.dirname(__file__)
if script_dir not in sys.path:
    sys.path.append(script_dir)

import rospy
from PyQt5 import QtWidgets, QtGui
from ui_main import Ui_MainWindow

if __name__ == "__main__":
    try:
        rospy.init_node('qt_robot_gui', anonymous=True)
    except rospy.exceptions.ROSInitException as e:
        sys.exit(1)

    app = QtWidgets.QApplication(sys.argv)
    MainWindow = QtWidgets.QMainWindow()
    ui = Ui_MainWindow()

    icon_path = os.path.join(script_dir, 'appLogo.png')
    if os.path.exists(icon_path):
        app_icon = QtGui.QIcon(icon_path)
        MainWindow.setWindowIcon(app_icon)
    else:
        rospy.logwarn(f"Application icon not found at : {icon_path}")

    ui.setupUi(MainWindow)

    if hasattr(ui, 'pb5_3') and ui.pb5_3:
        ui.pb5_3.clicked.connect(app.quit)

    app.aboutToQuit.connect(lambda: rospy.signal_shutdown("GUI shutting down"))
    app.aboutToQuit.connect(ui.close_report_file)

    MainWindow.showFullScreen()
    ui.video_subscriber()
    ui.motor1_subscriber()
    ui.motor2_subscriber()
    ui.lidar_subscriber()

    exit_code = app.exec_()


    sys.exit(exit_code)