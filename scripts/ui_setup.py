from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtWidgets import QVBoxLayout, QSlider, QLabel
from map import LidarWidget
from emoji import get_emoji_dict
from PyQt5.QtCore import Qt
import os

def create_font(size=15, bold=True, weight=75):
    font = QtGui.QFont()
    font.setPointSize(size)
    font.setBold(bold)
    font.setWeight(weight)
    return font

def setup_title_widget(self: 'Ui_MainWindow'):
    self.tittle_widget = QtWidgets.QWidget(self.centralwidget)
    self.tittle_widget.setMinimumSize(QtCore.QSize(0, 50))
    self.tittle_widget.setMaximumSize(QtCore.QSize(16777215, 50))
    self.tittle_widget.setStyleSheet("background-color: #121212;\nborder-radius: 20px")
    self.verticalLayout_9 = QtWidgets.QVBoxLayout(self.tittle_widget)
    self.projectTittle_label = QtWidgets.QLabel(self.tittle_widget)
    self.projectTittle_label.setStyleSheet("background-color: transparent; font-size: 25px; font-weight: bold; color: #FFFFFF;")
    self.projectTittle_label.setAlignment(QtCore.Qt.AlignCenter)

    self.projectTittle_label.setObjectName("projectTittle_label")
    self.verticalLayout_9.addWidget(self.projectTittle_label)

def setup_central_widget(self: 'Ui_MainWindow'):
    self.central_widget = QtWidgets.QWidget(self.centralwidget)
    self.central_widget.setStyleSheet("background-color: #000000;\nborder-radius: 20px")
    self.horizontalLayout = QtWidgets.QHBoxLayout(self.central_widget)

    self.setup_cam_map_widget()
    self.setup_status_cmd_widget()

    self.horizontalLayout.addWidget(self.CamMap_widget)
    self.horizontalLayout.addWidget(self.StatusCmd_widget)

def setup_cam_map_widget(self: 'Ui_MainWindow'):
    self.CamMap_widget = QtWidgets.QWidget(self.central_widget)
    self.CamMap_widget.setStyleSheet("background-color: #121212;\nborder-radius: 20px")
    self.verticalLayout_2 = QtWidgets.QVBoxLayout(self.CamMap_widget)

    self.camMaps_widget = QtWidgets.QWidget(self.CamMap_widget)
    self.camMaps_widget.setStyleSheet("background-color: #181818; border-radius: 20px")

    self.infos_widget = QtWidgets.QWidget(self.CamMap_widget)
    self.infos_widget.setMaximumSize(QtCore.QSize(16777215, 275))
    self.infos_widget.setStyleSheet("background-color: #181818; border-radius: 20px")

    self.verticalLayout_2.addWidget(self.camMaps_widget)
    self.verticalLayout_2.addWidget(self.infos_widget)
    self.setup_video_maps()
    self.setup_lidar_widget()
    self.zones_reconnaissance()

    # Lists
    self.object_labels = [
        self.obj1_1, self.obj1_2,
        self.obj2_1, self.obj2_2,
        self.obj3_1, self.obj3_2,
        self.obj4_1, self.obj4_2,
        self.obj5_1, self.obj5_2
    ]
    self.icon_labels = [
        self.icon1_1, self.icon1_2,
        self.icon2_1, self.icon2_2,
        self.icon3_1, self.icon3_2,

        self.icon4_1, self.icon4_2,
        self.icon5_1, self.icon5_2
    ]
    # Set to keep track of names of objects already displayed
    self.displayed_object_names = set()

    # Dictionary mapping object names to emojis (can be extended)
    self.object_emojis = get_emoji_dict()

def setup_video_maps(self: 'Ui_MainWindow'):
    self.verticalLayout_CamMaps = QtWidgets.QHBoxLayout(self.camMaps_widget)

    self.video_label = QtWidgets.QLabel(self.camMaps_widget)
    self.video_label.setStyleSheet("background-color: #181818;\nborder-radius: 20px; color: #FFFFFF;")
    self.video_label.setAlignment(QtCore.Qt.AlignCenter)
    self.video_label.setMinimumSize(QtCore.QSize(0, 400))

    self.maps = QtWidgets.QWidget(self.camMaps_widget)
    self.maps.setStyleSheet("background-color: #212121; border-radius: 20px")
    self.verticalLayout_CamMaps.addWidget(self.video_label)
    self.verticalLayout_CamMaps.addWidget(self.maps)

def setup_lidar_widget(self: 'Ui_MainWindow'):
    self.lidar_display = LidarWidget()
    self.lidar_display.main_ui = self # Ajoutez cette ligne pour passer la référence
    layout = QVBoxLayout(self.maps)
    layout.addWidget(self.lidar_display)
    self.maps.setLayout(layout)
    self.lidar_display.setMinimumSize(QtCore.QSize(16777215, 500))

def zones_reconnaissance(self: 'Ui_MainWindow'):
    self.zone1 = QtWidgets.QWidget(self.infos_widget)
    self.zone1.setStyleSheet("background-color: #202527; border-radius: 20px")

    self.zone2 = QtWidgets.QWidget(self.infos_widget)
    self.zone2.setStyleSheet("background-color:\n#101517; border-radius: 20px")

    self.zone3 = QtWidgets.QWidget(self.infos_widget)
    self.zone3.setStyleSheet("background-color: #202527; border-radius: 20px")

    self.zone4 = QtWidgets.QWidget(self.infos_widget)
    self.zone4.setStyleSheet("background-color: #101517; border-radius: 20px")

    self.zone5 = QtWidgets.QWidget(self.infos_widget)
    self.zone5.setStyleSheet("background-color: #202527;\nborder-radius: 20px")

    self.zonesLayout = QtWidgets.QHBoxLayout(self.infos_widget)
    self.zonesLayout.addWidget(self.zone1)
    self.zonesLayout.addWidget(self.zone2)
    self.zonesLayout.addWidget(self.zone3)
    self.zonesLayout.addWidget(self.zone4)
    self.zonesLayout.addWidget(self.zone5)

    self.listes_reconnaissance()

def listes_reconnaissance(self: 'Ui_MainWindow'):
    self.liste1_1 = QtWidgets.QWidget(self.zone1)
    self.liste1_2 = QtWidgets.QWidget(self.zone1)

    self.liste2_1 = QtWidgets.QWidget(self.zone2)
    self.liste2_2 = QtWidgets.QWidget(self.zone2)


    self.liste3_1 = QtWidgets.QWidget(self.zone3)
    self.liste3_2 = QtWidgets.QWidget(self.zone3)

    self.liste4_1 = QtWidgets.QWidget(self.zone4)
    self.liste4_2 = QtWidgets.QWidget(self.zone4)

    self.liste5_1 = QtWidgets.QWidget(self.zone5)
    self.liste5_2 = QtWidgets.QWidget(self.zone5)
    self.liste5_3 = QtWidgets.QWidget(self.zone5)
    self.liste5_3.setMinimumSize(QtCore.QSize(16777215, 40))


    self.pb5_31 = QtWidgets.QPushButton(self.liste5_3)
    self.pb5_31.setMinimumSize(QtCore.QSize(16777215, 40))
    self.pb5_31.setText("Browse")
    self.pb5_31.setStyleSheet("background-color: gray;" \
                                "font-weight: bold; color: White")

    self.pb5_3 = QtWidgets.QPushButton(self.liste5_3)
    self.pb5_3.setMinimumSize(QtCore.QSize(16777215, 40))
    self.pb5_3.setText("EXIT")
    self.pb5_3.setStyleSheet("background-color: darkred;font-size: 20px;" \
                                "font-weight: bold; color: white")
    

    self.listes1_Layout = QtWidgets.QVBoxLayout(self.zone1)
    self.listes2_Layout = QtWidgets.QVBoxLayout(self.zone2)
    self.listes3_Layout = QtWidgets.QVBoxLayout(self.zone3)
    self.listes4_Layout = QtWidgets.QVBoxLayout(self.zone4)
    self.listes5_Layout = QtWidgets.QVBoxLayout(self.zone5)

    self.btn_arrange = QtWidgets.QHBoxLayout(self.liste5_3)
    self.btn_arrange.addWidget(self.pb5_31)
    self.btn_arrange.addWidget(self.pb5_3)

    self.listes1_Layout.addWidget(self.liste1_1)
    self.listes1_Layout.addWidget(self.liste1_2)

    self.listes2_Layout.addWidget(self.liste2_1)
    self.listes2_Layout.addWidget(self.liste2_2)

    self.listes3_Layout.addWidget(self.liste3_1)
    self.listes3_Layout.addWidget(self.liste3_2)

    self.listes4_Layout.addWidget(self.liste4_1)
    self.listes4_Layout.addWidget(self.liste4_2)

    self.listes5_Layout.addWidget(self.liste5_1)
    self.listes5_Layout.addWidget(self.liste5_2)
    self.listes5_Layout.addWidget(self.liste5_3)

    self.objets1()
    self.objets2()
    self.objets3()

    self.objets4()
    self.objets5()


def objets1(self: 'Ui_MainWindow'):
    self.icon1_1 = QtWidgets.QLabel(self.liste1_1)
    self.icon1_1.setStyleSheet("font-size: 50px;\ncolor: White;")
    self.obj1_1 = QtWidgets.QLabel(self.liste1_1)
    self.obj1_1.setStyleSheet("color: White;\nfont-size: 20px; font-weight: bold")

    self.icon1_2 = QtWidgets.QLabel(self.liste1_2)
    self.icon1_2.setStyleSheet("font-size: 50px; color: White;")
    self.obj1_2 = QtWidgets.QLabel(self.liste1_2)
    self.obj1_2.setStyleSheet("color: White; font-size: 20px; font-weight: bold")

    self.obj11_Layout = QtWidgets.QHBoxLayout(self.liste1_1)
    self.obj12_Layout = QtWidgets.QHBoxLayout(self.liste1_2)

    self.obj11_Layout.addWidget(self.icon1_1)
    self.obj11_Layout.addWidget(self.obj1_1)
    self.obj12_Layout.addWidget(self.icon1_2)
    self.obj12_Layout.addWidget(self.obj1_2)

def objets2(self: 'Ui_MainWindow'):
    self.icon2_1 = QtWidgets.QLabel(self.liste2_1)
    self.icon2_1.setStyleSheet("font-size: 50px; color: White;")
    self.obj2_1 = QtWidgets.QLabel(self.liste2_1)
    self.obj2_1.setStyleSheet("color: White;\nfont-size: 20px; font-weight: bold")

    self.icon2_2 = QtWidgets.QLabel(self.liste2_2)
    self.icon2_2.setStyleSheet("font-size: 50px;\ncolor: White;")
    self.obj2_2 = QtWidgets.QLabel(self.liste2_2)
    self.obj2_2.setStyleSheet("color: White; font-size: 20px;\nfont-weight: bold")

    self.obj21_Layout = QtWidgets.QHBoxLayout(self.liste2_1)
    self.obj22_Layout = QtWidgets.QHBoxLayout(self.liste2_2)

    self.obj21_Layout.addWidget(self.icon2_1)
    self.obj21_Layout.addWidget(self.obj2_1)
    self.obj22_Layout.addWidget(self.icon2_2)
    self.obj22_Layout.addWidget(self.obj2_2)

def objets3(self: 'Ui_MainWindow'):
    self.icon3_1 = QtWidgets.QLabel(self.liste3_1)
    self.icon3_1.setStyleSheet("font-size: 50px; color: White;")
    self.obj3_1 = QtWidgets.QLabel(self.liste3_1)
    self.obj3_1.setStyleSheet("color: White; font-size: 20px; font-weight: bold")

    self.icon3_2 = QtWidgets.QLabel(self.liste3_2)
    self.icon3_2.setStyleSheet("font-size: 50px;\ncolor: White;")
    self.obj3_2 = QtWidgets.QLabel(self.liste3_2)
    self.obj3_2.setStyleSheet("color: White; font-size: 20px; font-weight: bold")

    self.obj31_Layout = QtWidgets.QHBoxLayout(self.liste3_1)
    self.obj32_Layout = QtWidgets.QHBoxLayout(self.liste3_2)

    self.obj31_Layout.addWidget(self.icon3_1)
    self.obj31_Layout.addWidget(self.obj3_1)
    self.obj32_Layout.addWidget(self.icon3_2)
    self.obj32_Layout.addWidget(self.obj3_2)

def objets4(self: 'Ui_MainWindow'):
    self.icon4_1 = QtWidgets.QLabel(self.liste4_1)
    self.icon4_1.setStyleSheet("font-size:\n50px;\ncolor: White;")
    self.obj4_1 = QtWidgets.QLabel(self.liste4_1)
    self.obj4_1.setStyleSheet("color: White; font-size: 20px; font-weight: bold")

    self.icon4_2 = QtWidgets.QLabel(self.liste4_2)
    self.icon4_2.setStyleSheet("font-size: 50px; color: White;")
    self.obj4_2 = QtWidgets.QLabel(self.liste4_2)
    self.obj4_2.setStyleSheet("color: White;\nfont-size: 20px; font-weight: bold")

    self.obj41_Layout = QtWidgets.QHBoxLayout(self.liste4_1)
    self.obj42_Layout = QtWidgets.QHBoxLayout(self.liste4_2)

    self.obj41_Layout.addWidget(self.icon4_1)
    self.obj41_Layout.addWidget(self.obj4_1)
    self.obj42_Layout.addWidget(self.icon4_2)
    self.obj42_Layout.addWidget(self.obj4_2)

def objets5(self: 'Ui_MainWindow'):
    self.icon5_1 = QtWidgets.QLabel(self.liste5_1)
    self.icon5_1.setStyleSheet("font-size: 50px; color: White")
    self.obj5_1 = QtWidgets.QLabel(self.liste5_1)
    self.obj5_1.setStyleSheet("color: White; font-size: 20px;\nfont-weight: bold")

    self.icon5_2 = QtWidgets.QLabel(self.liste5_1)
    self.icon5_2.setStyleSheet("font-size: 50px;\ncolor: White")
    self.obj5_2 = QtWidgets.QLabel(self.liste5_1)
    self.obj5_2.setStyleSheet("color: White; font-size: 20px; font-weight: bold")

    self.obj51_Layout = QtWidgets.QHBoxLayout(self.liste5_1)
    self.obj52_Layout = QtWidgets.QHBoxLayout(self.liste5_2)

    self.obj51_Layout.addWidget(self.icon5_1)
    self.obj51_Layout.addWidget(self.obj5_1)
    self.obj52_Layout.addWidget(self.icon5_2)
    self.obj52_Layout.addWidget(self.obj5_2)

def setup_status_cmd_widget(self: 'Ui_MainWindow'):
    self.StatusCmd_widget = QtWidgets.QWidget(self.central_widget)
    self.StatusCmd_widget.setMaximumSize(QtCore.QSize(350, 16777215))
    self.StatusCmd_widget.setStyleSheet("background-color: #121212; border-radius: 20px")
    self.verticalLayout_3 = QtWidgets.QVBoxLayout(self.StatusCmd_widget)

    self.setup_status_widget()
    self.setup_status_widget_2()
    self.logo()

    self.verticalLayout_3.addWidget(self.status_widget)
    self.verticalLayout_3.addWidget(self.status_widget_2)
    self.verticalLayout_3.addWidget(self.logo)

def setup_status_widget(self: 'Ui_MainWindow'):

    self.status_widget = QtWidgets.QWidget(self.StatusCmd_widget)
    self.status_widget.setStyleSheet("background-color: #181818;\nborder-radius: 20px")
    self.verticalLayout_6 = QtWidgets.QVBoxLayout(self.status_widget)

    self.setup_title_rbt_ctrl()
    self.setup_btn_widget()
    self.slider()
    self.setup_nav_select_widget()
    self.infos()

    self.verticalLayout_6.addWidget(self.title_RbtCtrl)
    self.verticalLayout_6.addWidget(self.navSelect_widget)
    self.verticalLayout_6.addWidget(self.Btn_widget)
    self.verticalLayout_6.addWidget(self.slider_widget)
    self.verticalLayout_6.addWidget(self.info)

def setup_title_rbt_ctrl(self: 'Ui_MainWindow'):
    self.title_RbtCtrl = QtWidgets.QWidget(self.status_widget)
    self.title_RbtCtrl.setMaximumSize(QtCore.QSize(16777215, 40))
    self.title_RbtCtrl.setStyleSheet("background-color: #212121;\nborder-radius: 20px;")
    self.verticalLayout_5 = QtWidgets.QVBoxLayout(self.title_RbtCtrl)
    self.RbtCtrl_label = QtWidgets.QLabel(self.title_RbtCtrl)
    self.RbtCtrl_label.setObjectName("RbtCtrl_label")
    self.RbtCtrl_label.setStyleSheet("background-color: transparent; font-size: 25px;\nfont-weight: bold; color: #FFFFFF;")
    self.RbtCtrl_label.setAlignment(QtCore.Qt.AlignCenter)
    self.verticalLayout_5.addWidget(self.RbtCtrl_label)

def setup_btn_widget(self: 'Ui_MainWindow'):
    self.Btn_widget = QtWidgets.QWidget(self.status_widget)
    self.Btn_widget.setMinimumSize(QtCore.QSize(0, 190))
    self.Btn_widget.setStyleSheet("background-color: #121212; border-radius: 20px")
    self.Btn_widget.setFont(self.create_font())
    self.horizontalLayout_4 = QtWidgets.QHBoxLayout(self.Btn_widget)
    self.BtnPad_widget = QtWidgets.QWidget(self.Btn_widget)
    self.BtnPad_widget.setStyleSheet("background-color: #2E2E2E; border-radius: 20px")
    self.gridLayout_2 = QtWidgets.QGridLayout(self.BtnPad_widget)
    self.gridLayout = QtWidgets.QGridLayout()

    self.Fwd_btn = QtWidgets.QPushButton(self.BtnPad_widget)

    self.Fwd_btn.setMinimumSize(QtCore.QSize(80, 80))
    self.Fwd_btn.setStyleSheet("background-color: #424242; color: #FFFFFF;")
    self.back_btn = QtWidgets.QPushButton(self.BtnPad_widget)
    self.back_btn.setMinimumSize(QtCore.QSize(80, 80))
    self.back_btn.setStyleSheet("background-color: #424242; color: #FFFFFF;")
    self.stop_btn = QtWidgets.QPushButton(self.BtnPad_widget)
    self.stop_btn.setMinimumSize(QtCore.QSize(50, 70))
    self.stop_btn.setStyleSheet("background-color: darkred; color: #FFFFFF;")
    self.left_btn = QtWidgets.QPushButton(self.BtnPad_widget)
    self.left_btn.setMinimumSize(QtCore.QSize(80, 80))
    self.left_btn.setStyleSheet("background-color: #424242; color: #FFFFFF;")
    self.Right_btn = QtWidgets.QPushButton(self.BtnPad_widget)
    self.Right_btn.setMinimumSize(QtCore.QSize(80, 80))
    self.Right_btn.setStyleSheet("background-color: #424242; color: #FFFFFF;")

    self.gridLayout.addWidget(self.Fwd_btn, 0, 1, 1, 1)
    self.gridLayout.addWidget(self.back_btn, 2, 1, 1, 1)

    self.gridLayout.addWidget(self.stop_btn, 1, 1, 1, 1)
    self.gridLayout.addWidget(self.left_btn, 1, 0, 1, 1)
    self.gridLayout.addWidget(self.Right_btn, 1, 2, 1, 1)
    self.gridLayout_2.addLayout(self.gridLayout, 0, 0, 1, 1)
    self.horizontalLayout_4.addWidget(self.BtnPad_widget)

def slider(self: 'Ui_MainWindow'):
    self.slider_widget = QtWidgets.QWidget(self.status_widget)
    self.slider_widget.setStyleSheet("background-color: #2E2E2E;\nborder-radius: 20px")
    self.slider_widget.setMaximumSize(QtCore.QSize(16777215, 100))

    self.slider = QSlider(Qt.Horizontal, self.slider_widget)
    self.slider.setMinimum(0)
    self.slider.setMaximum(100)
    self.slider.setValue(30)
    self.slider.setTickPosition(QSlider.TicksBelow)
    self.slider.setTickInterval(30)

    self.label = QLabel("30%", self.slider_widget)
    self.label.setStyleSheet("color: white")
    self.label.setAlignment(Qt.AlignCenter)

    self.slider.valueChanged.connect(self.on_value_changed)


    self.Layout = QtWidgets.QVBoxLayout(self.slider_widget)
    self.Layout.addWidget(self.slider)
    self.Layout.addWidget(self.label)

def on_value_changed(self: 'Ui_MainWindow', value):
    self.label.setText(f"{value}%")

def setup_nav_select_widget(self: 'Ui_MainWindow'):
    self.navSelect_widget = QtWidgets.QWidget(self.status_widget)
    self.navSelect_widget.setStyleSheet("background-color: #121212;\nborder-radius: 20px")
    self.navSelect_widget.setMaximumSize(QtCore.QSize(16777215, 60))
    self.verticalLayout_4 = QtWidgets.QVBoxLayout(self.navSelect_widget)

    self.radioPad_widget = QtWidgets.QWidget(self.navSelect_widget)
    self.radioPad_widget.setStyleSheet("background-color:\n#181818; border-radius: 20px")
    self.radioPad_widget.setMaximumSize(QtCore.QSize(16777215, 50))
    self.horizontalLayout_3 = QtWidgets.QHBoxLayout(self.radioPad_widget)
    self.navMal_radio = QtWidgets.QRadioButton(self.radioPad_widget)
    self.navAuto_radio = QtWidgets.QRadioButton(self.radioPad_widget)
    self.navMal_radio.setStyleSheet("color: #FFFFFF;")
    self.navAuto_radio.setStyleSheet("color: #FFFFFF;")
    self.horizontalLayout_3.addWidget(self.navMal_radio)
    self.horizontalLayout_3.addWidget(self.navAuto_radio)
    self.verticalLayout_4.addWidget(self.radioPad_widget)

def infos(self: 'Ui_MainWindow'):
    self.info = QtWidgets.QWidget(self.status_widget)
    self.info.setMaximumSize(QtCore.QSize(16777215, 300))
    self.info.setStyleSheet("background-color: #212121;\nborder-radius: 20px")
    self.horizontalLayout_info = QtWidgets.QHBoxLayout(self.info)
    self.compList_info_widget = QtWidgets.QWidget(self.info)
    self.verticalLayout_info_left = QtWidgets.QVBoxLayout(self.compList_info_widget)

    self.status = QtWidgets.QLabel(self.compList_info_widget)
    self.status.setMaximumSize(QtCore.QSize(16777215, 40))
    self.status.setText("État Composants")
    self.status.setStyleSheet("font-size: 20px;\nfont-weight: bold; color: #FFFFFF;")
    self.Cam_btn = QtWidgets.QPushButton(self.compList_info_widget)
    self.Cam_btn.setText("Camera")
    self.Cam_btn.setStyleSheet("border: 1px solid #FFFFFF; color: #FFFFFF; background-color: #333333; text-align: left; border-radius: 5px;")  # Fond gris foncé, texte blanc, bordure arrondie
    self.Cam_btn.setMaximumSize(QtCore.QSize(100, 40))
    self.Cam_btn.pressed.connect(self.camera_button_pressed)
    self.Cam_btn.released.connect(self.camera_button_released)
    self.lidar_btn = QtWidgets.QPushButton(self.compList_info_widget)

    self.lidar_btn.setText("LiDar")
    self.lidar_btn.setStyleSheet("border:  0.5px solid #FFFFFF; color: #FFFFFF; background-color: #333333; text-align: left;\nborder-radius: 5px;")  # Fond gris foncé, texte blanc, bordure arrondie
    self.lidar_btn.setMaximumSize(QtCore.QSize(100, 40))
    self.lidar_btn.pressed.connect(self.lidar_button_pressed)
    self.lidar_btn.released.connect(self.lidar_button_released)

    self.motor1 = QtWidgets.QLabel(self.compList_info_widget)
    self.motor1.setText("Moteur1")
    self.motor1.setMaximumSize(QtCore.QSize(16777215, 30))
    self.motor1.setStyleSheet("color: #FFFFFF;")

    self.motor2 = QtWidgets.QLabel(self.compList_info_widget)
    self.motor2.setText("Moteur2")
    self.motor2.setMaximumSize(QtCore.QSize(16777215, 30))
    self.motor2.setStyleSheet("color: #FFFFFF;")

    self.com_btn = QtWidgets.QLabel(self.compList_info_widget)
    self.com_btn.setText("Robot Com")
    self.com_btn.setMaximumSize(QtCore.QSize(16777215, 30))
    self.com_btn.setStyleSheet("color: #FFFFFF;")

    self.verticalLayout_info_left.addWidget(self.status)
    self.verticalLayout_info_left.addWidget(self.Cam_btn)
    self.verticalLayout_info_left.addWidget(self.lidar_btn)

    self.verticalLayout_info_left.addWidget(self.motor1)
    self.verticalLayout_info_left.addWidget(self.motor2)
    self.verticalLayout_info_left.addWidget(self.com_btn)

    self.horizontalLayout_info.addWidget(self.compList_info_widget)

    self.stateList_info_widget = QtWidgets.QWidget(self.info)
    self.stateList_info_widget.setMaximumSize(QtCore.QSize(90, 16777215))
    self.verticalLayout_info_right = QtWidgets.QVBoxLayout(self.stateList_info_widget)

    self.label_vide_info = QtWidgets.QLabel(self.stateList_info_widget)
    self.label_vide_info.setMaximumSize(QtCore.QSize(16777215, 40))
    self.label_vide_info.setText("")
    self.label_vide_info.setStyleSheet("font-size: 20px;\nfont-weight: bold;\ncolor: #FFFFFF;")
    self.camState_info_label = QtWidgets.QLabel(self.stateList_info_widget)
    self.camState_info_label.setMaximumSize(QtCore.QSize(16777215, 40))
    self.camState_info_label.setStyleSheet("color: #FFFFFF;")

    self.motor1_info = QtWidgets.QLabel(self.stateList_info_widget)
    self.motor1_info.setMaximumSize(QtCore.QSize(16777215, 40))
    self.motor1_info.setStyleSheet("font-weight: bold;")
    self.motor2_info = QtWidgets.QLabel(self.stateList_info_widget)
    self.motor2_info.setMaximumSize(QtCore.QSize(16777215, 40))
    self.motor2_info.setStyleSheet("color: #FFFFFF;")

    self.lidarStatus_info_label = QtWidgets.QLabel(self.stateList_info_widget)
    self.lidarStatus_info_label.setMaximumSize(QtCore.QSize(16777215, 30))
    self.lidarStatus_info_label.setStyleSheet("color: #FFFFFF;")
    self.comState_info_label = QtWidgets.QLabel(self.stateList_info_widget)
    self.comState_info_label.setMaximumSize(QtCore.QSize(16777215, 30))
    self.comState_info_label.setStyleSheet("color: #FFFFFF;")

    self.verticalLayout_info_right.addWidget(self.label_vide_info)
    self.verticalLayout_info_right.addWidget(self.camState_info_label)
    self.verticalLayout_info_right.addWidget(self.lidarStatus_info_label)
    self.verticalLayout_info_right.addWidget(self.motor1_info)

    self.verticalLayout_info_right.addWidget(self.motor2_info)
    self.verticalLayout_info_right.addWidget(self.comState_info_label)

    self.horizontalLayout_info.addWidget(self.stateList_info_widget)

def setup_status_widget_2(self: 'Ui_MainWindow'):
    self.status_widget_2 = QtWidgets.QWidget(self.StatusCmd_widget)
    self.status_widget_2.setMaximumSize(QtCore.QSize(16777215, 300))
    self.status_widget_2.setStyleSheet("background-color: #212121;\nborder-radius: 20px")
    self.horizontalLayout_2 = QtWidgets.QHBoxLayout(self.status_widget_2)
    self.listNoms = QtWidgets.QWidget(self.status_widget_2)
    self.verticalLayout_7 = QtWidgets.QVBoxLayout(self.listNoms)

    self.nom1 = QtWidgets.QLabel(self.listNoms)
    self.nom2 = QtWidgets.QLabel(self.listNoms)
    self.nom3 = QtWidgets.QLabel(self.listNoms)
    self.nom4 = QtWidgets.QLabel(self.listNoms)
    self.nom5 = QtWidgets.QLabel(self.listNoms)
    self.nom6 = QtWidgets.QLabel(self.listNoms)
    self.nom7 = QtWidgets.QLabel(self.listNoms)
    self.nom8 = QtWidgets.QLabel(self.listNoms)

    labels_noms = [self.nom1, self.nom2, self.nom3, self.nom4, self.nom5, self.nom6, self.nom7, self.nom8]
    for label in labels_noms:
        label.setStyleSheet("color: #FFFFFF;")


    self.verticalLayout_7.addWidget(self.nom1)
    self.verticalLayout_7.addWidget(self.nom2)
    self.verticalLayout_7.addWidget(self.nom3)
    self.verticalLayout_7.addWidget(self.nom4)
    self.verticalLayout_7.addWidget(self.nom5)
    self.verticalLayout_7.addWidget(self.nom6)
    self.verticalLayout_7.addWidget(self.nom7)
    self.verticalLayout_7.addWidget(self.nom8)

    self.horizontalLayout_2.addWidget(self.listNoms)

    self.stateList_widget = QtWidgets.QWidget(self.status_widget_2)
    self.stateList_widget.setMaximumSize(QtCore.QSize(90, 16777215))
    self.verticalLayout_8 = QtWidgets.QVBoxLayout(self.stateList_widget)

    self.fil1 = QtWidgets.QLabel(self.stateList_widget)
    self.fil2 = QtWidgets.QLabel(self.stateList_widget)
    self.fil3 = QtWidgets.QLabel(self.stateList_widget)
    self.fil4 = QtWidgets.QLabel(self.stateList_widget)
    self.fil5 = QtWidgets.QLabel(self.stateList_widget)
    self.fil6 = QtWidgets.QLabel(self.stateList_widget)
    self.fil7 = QtWidgets.QLabel(self.stateList_widget)
    self.fil8 = QtWidgets.QLabel(self.stateList_widget)


    labels_fil = [self.fil1, self.fil2, self.fil3, self.fil4, self.fil5, self.fil6, self.fil7, self.fil8]
    for label in labels_fil:
        label.setStyleSheet("color: #FFFFFF;")

    self.verticalLayout_8.addWidget(self.fil1)
    self.verticalLayout_8.addWidget(self.fil2)
    self.verticalLayout_8.addWidget(self.fil3)
    self.verticalLayout_8.addWidget(self.fil4)
    self.verticalLayout_8.addWidget(self.fil5)
    self.verticalLayout_8.addWidget(self.fil6)
    self.verticalLayout_8.addWidget(self.fil7)
    self.verticalLayout_8.addWidget(self.fil8)

    self.horizontalLayout_2.addWidget(self.stateList_widget)

def logo(self: 'Ui_MainWindow'):
    self.logo = QtWidgets.QLabel(self.StatusCmd_widget)
    self.logo.setMaximumSize(QtCore.QSize(16777215, 80))
    self.logo.setAlignment(QtCore.Qt.AlignCenter)
    self.logo.setScaledContents(True)

    logo_path = '/home/ros/catkin_ws/src/robot_control/scripts/logo_ISTY.png'

    if not os.path.exists(logo_path):

        self.logo.setText("Logo non trouvé")
        self.logo.setStyleSheet("color: red;\nfont-weight: bold;")
        return

    pixmap = QtGui.QPixmap(logo_path)

    if pixmap.isNull():
        self.logo.setText("Logo non chargé")
        self.logo.setStyleSheet("color: red; font-weight: bold;")
    else:
        self.logo.setPixmap(pixmap)