
# YOUR NOVA - Modern Theme Engine
# Powered by YOUR AAMIR

DARK_THEME = """
QMainWindow, QDialog, QWidget {
    background-color: #090D18;
    color: #E8EDF7;
    font-family: "Segoe UI", Arial, sans-serif;
}

#Sidebar {
    background-color: #10182A;
    border-right: 1px solid #253451;
}

#BrandTitle {
    color: #FFD166;
    font-size: 22px;
    font-weight: bold;
    letter-spacing: 2px;
}

#BrandSubtitle {
    color: #39D5FF;
    font-size: 10px;
    font-weight: bold;
    letter-spacing: 2px;
}

#TopBar, #Card {
    background-color: #121D32;
    border: 1px solid #263956;
    border-radius: 12px;
}

QPushButton#NavButton {
    background-color: transparent;
    color: #AAB8CE;
    text-align: left;
    padding: 13px 17px;
    border: none;
    border-radius: 8px;
    font-size: 13px;
    font-weight: 600;
}

QPushButton#NavButton:hover {
    background-color: #1B2B46;
    color: #39D5FF;
}

QPushButton#NavButton:checked {
    background-color: #203957;
    color: #FFD166;
    border-left: 4px solid #39D5FF;
}

QLineEdit, QComboBox, QSpinBox, QTimeEdit, QTextEdit {
    background-color: #0B1220;
    color: #FFFFFF;
    border: 1px solid #30425F;
    border-radius: 8px;
    padding: 9px 12px;
    font-size: 13px;
    selection-background-color: #176B91;
}

QLineEdit:focus, QComboBox:focus, QSpinBox:focus,
QTimeEdit:focus, QTextEdit:focus {
    border: 1px solid #39D5FF;
}

QComboBox QAbstractItemView {
    background-color: #121D32;
    color: #FFFFFF;
    selection-background-color: #203957;
    border: 1px solid #39D5FF;
}

QPushButton#PrimaryBtn {
    background-color: #16B9E8;
    color: #07111D;
    font-weight: bold;
    border: none;
    border-radius: 8px;
    padding: 10px 18px;
    font-size: 13px;
}

QPushButton#PrimaryBtn:hover {
    background-color: #57D8FF;
}

QPushButton#GoldBtn {
    background-color: #FFD166;
    color: #17120A;
    font-weight: bold;
    border: none;
    border-radius: 8px;
    padding: 9px 15px;
    font-size: 12px;
}

QPushButton#GoldBtn:hover {
    background-color: #FFE29A;
}

QPushButton#ControlBtn {
    background-color: #1B2B46;
    color: #E8EDF7;
    border: 1px solid #354B6B;
    border-radius: 7px;
    padding: 7px 13px;
    font-size: 12px;
}

QPushButton#ControlBtn:hover {
    border-color: #39D5FF;
    color: #39D5FF;
}

QPushButton#DangerBtn {
    background-color: #401B2A;
    color: #FFB4C0;
    border: 1px solid #8F344B;
    border-radius: 7px;
    padding: 7px 13px;
    font-size: 12px;
}

QPushButton#DangerBtn:hover {
    background-color: #8F263F;
    color: #FFFFFF;
}

QTableWidget {
    background-color: #111B2D;
    alternate-background-color: #162238;
    color: #E8EDF7;
    gridline-color: #263956;
    border: 1px solid #263956;
    border-radius: 10px;
    selection-background-color: #234568;
    selection-color: #FFD166;
}

QHeaderView::section {
    background-color: #0B1220;
    color: #39D5FF;
    padding: 11px;
    border: none;
    border-bottom: 2px solid #FFD166;
    font-weight: bold;
    font-size: 12px;
}

QProgressBar {
    background-color: #0B1220;
    border: 1px solid #30425F;
    border-radius: 6px;
    text-align: center;
    color: #FFFFFF;
    font-weight: bold;
    font-size: 11px;
    min-height: 13px;
}

QProgressBar::chunk {
    background: qlineargradient(
        x1:0, y1:0, x2:1, y2:0,
        stop:0 #16B9E8, stop:1 #FFD166
    );
    border-radius: 5px;
}

QStatusBar {
    background-color: #090D18;
    color: #AAB8CE;
    border-top: 1px solid #263956;
}

QScrollBar:vertical {
    background: #0B1220;
    width: 10px;
    margin: 0;
}

QScrollBar::handle:vertical {
    background: #354B6B;
    border-radius: 5px;
    min-height: 25px;
}

QScrollBar::handle:vertical:hover {
    background: #39D5FF;
}

QToolTip {
    background-color: #1B2B46;
    color: #FFFFFF;
    border: 1px solid #39D5FF;
    padding: 5px;
}
"""

LIGHT_THEME = """
QMainWindow, QDialog, QWidget {
    background-color: #F2F6FC;
    color: #17243A;
    font-family: "Segoe UI", Arial, sans-serif;
}

#Sidebar {
    background-color: #FFFFFF;
    border-right: 1px solid #D5DFED;
}

#BrandTitle {
    color: #B7791F;
    font-size: 22px;
    font-weight: bold;
    letter-spacing: 2px;
}

#BrandSubtitle {
    color: #0284C7;
    font-size: 10px;
    font-weight: bold;
    letter-spacing: 2px;
}

#TopBar, #Card {
    background-color: #FFFFFF;
    border: 1px solid #D5DFED;
    border-radius: 12px;
}

QPushButton#NavButton {
    background-color: transparent;
    color: #52627A;
    text-align: left;
    padding: 13px 17px;
    border: none;
    border-radius: 8px;
    font-size: 13px;
    font-weight: 600;
}

QPushButton#NavButton:hover {
    background-color: #E8F3FC;
    color: #0284C7;
}

QPushButton#NavButton:checked {
    background-color: #DCEFFC;
    color: #A16207;
    border-left: 4px solid #0284C7;
}

QLineEdit, QComboBox, QSpinBox, QTimeEdit, QTextEdit {
    background-color: #FFFFFF;
    color: #17243A;
    border: 1px solid #CBD7E6;
    border-radius: 8px;
    padding: 9px 12px;
    font-size: 13px;
}

QLineEdit:focus, QComboBox:focus, QSpinBox:focus,
QTimeEdit:focus, QTextEdit:focus {
    border: 1px solid #0284C7;
}

QComboBox QAbstractItemView {
    background-color: #FFFFFF;
    color: #17243A;
    selection-background-color: #DCEFFC;
    border: 1px solid #0284C7;
}

QPushButton#PrimaryBtn {
    background-color: #0284C7;
    color: #FFFFFF;
    font-weight: bold;
    border: none;
    border-radius: 8px;
    padding: 10px 18px;
    font-size: 13px;
}

QPushButton#PrimaryBtn:hover {
    background-color: #0369A1;
}

QPushButton#GoldBtn {
    background-color: #D99A24;
    color: #FFFFFF;
    font-weight: bold;
    border: none;
    border-radius: 8px;
    padding: 9px 15px;
    font-size: 12px;
}

QPushButton#GoldBtn:hover {
    background-color: #B7791F;
}

QPushButton#ControlBtn {
    background-color: #E8EEF6;
    color: #24344D;
    border: 1px solid #CBD7E6;
    border-radius: 7px;
    padding: 7px 13px;
    font-size: 12px;
}

QPushButton#ControlBtn:hover {
    border-color: #0284C7;
    color: #0284C7;
}

QPushButton#DangerBtn {
    background-color: #FCE7EB;
    color: #9F1239;
    border: 1px solid #F3B5C2;
    border-radius: 7px;
    padding: 7px 13px;
    font-size: 12px;
}

QPushButton#DangerBtn:hover {
    background-color: #F3B5C2;
}

QTableWidget {
    background-color: #FFFFFF;
    alternate-background-color: #F5F8FC;
    color: #17243A;
    gridline-color: #E0E7F0;
    border: 1px solid #D5DFED;
    border-radius: 10px;
    selection-background-color: #DCEFFC;
    selection-color: #17243A;
}

QHeaderView::section {
    background-color: #EDF3FA;
    color: #0284C7;
    padding: 11px;
    border: none;
    border-bottom: 2px solid #D99A24;
    font-weight: bold;
    font-size: 12px;
}

QProgressBar {
    background-color: #E8EEF6;
    border: 1px solid #CBD7E6;
    border-radius: 6px;
    text-align: center;
    color: #17243A;
    font-weight: bold;
    font-size: 11px;
    min-height: 13px;
}

QProgressBar::chunk {
    background: qlineargradient(
        x1:0, y1:0, x2:1, y2:0,
        stop:0 #0284C7, stop:1 #D99A24
    );
    border-radius: 5px;
}

QStatusBar {
    background-color: #FFFFFF;
    color: #52627A;
    border-top: 1px solid #D5DFED;
}

QScrollBar:vertical {
    background: #EDF3FA;
    width: 10px;
    margin: 0;
}

QScrollBar::handle:vertical {
    background: #B7C7DA;
    border-radius: 5px;
    min-height: 25px;
}

QScrollBar::handle:vertical:hover {
    background: #0284C7;
}

QToolTip {
    background-color: #FFFFFF;
    color: #17243A;
    border: 1px solid #0284C7;
    padding: 5px;
}
"""
