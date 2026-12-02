# styles.py
# YOUR AAMIR Download Manager - Theme Engine
# POWERED BY YOUR AAMIR

DARK_THEME = """
QMainWindow, QDialog {
    background-color: #0B0E14;
    color: #E2E8F0;
    font-family: "Segoe UI", Arial, sans-serif;
}

/* Sidebar */
#Sidebar {
    background-color: #111622;
    border-right: 1px solid #1E293B;
}

#BrandTitle {
    color: #FFD700;
    font-size: 18px;
    font-weight: bold;
    letter-spacing: 1px;
}

#BrandSubtitle {
    color: #00D2FF;
    font-size: 10px;
    font-weight: bold;
    letter-spacing: 1.5px;
}

QPushButton#NavButton {
    background-color: transparent;
    color: #94A3B8;
    text-align: left;
    padding: 12px 18px;
    border: none;
    border-radius: 6px;
    font-size: 13px;
    font-weight: 600;
}

QPushButton#NavButton:hover {
    background-color: #1E293B;
    color: #00D2FF;
}

QPushButton#NavButton:checked {
    background-color: #162238;
    color: #FFD700;
    border-left: 4px solid #00D2FF;
}

/* Top Toolbar & Cards */
#TopBar, #Card {
    background-color: #111622;
    border: 1px solid #1E293B;
    border-radius: 8px;
}

QLineEdit, QComboBox, QSpinBox, QTimeEdit {
    background-color: #0B0E14;
    color: #FFFFFF;
    border: 1px solid #2D3748;
    border-radius: 6px;
    padding: 8px 12px;
    font-size: 13px;
}

QLineEdit:focus, QComboBox:focus, QSpinBox:focus {
    border: 1px solid #00D2FF;
}

/* Action Buttons */
QPushButton#PrimaryBtn {
    background-color: #00D2FF;
    color: #0B0E14;
    font-weight: bold;
    border: none;
    border-radius: 6px;
    padding: 9px 18px;
    font-size: 13px;
}

QPushButton#PrimaryBtn:hover {
    background-color: #38BDF8;
}

QPushButton#GoldBtn {
    background-color: #FFD700;
    color: #0B0E14;
    font-weight: bold;
    border: none;
    border-radius: 6px;
    padding: 8px 14px;
    font-size: 12px;
}

QPushButton#GoldBtn:hover {
    background-color: #FACC15;
}

QPushButton#ControlBtn {
    background-color: #1E293B;
    color: #E2E8F0;
    border: 1px solid #334155;
    border-radius: 5px;
    padding: 6px 12px;
    font-size: 12px;
}

QPushButton#ControlBtn:hover {
    border-color: #00D2FF;
    color: #00D2FF;
}

QPushButton#DangerBtn {
    background-color: #3B1219;
    color: #FCA5A5;
    border: 1px solid #7F1D1D;
    border-radius: 5px;
    padding: 6px 12px;
    font-size: 12px;
}

QPushButton#DangerBtn:hover {
    background-color: #7F1D1D;
    color: #FFFFFF;
}

/* Table */
QTableWidget {
    background-color: #111622;
    alternate-background-color: #151C2C;
    color: #E2E8F0;
    gridline-color: #1E293B;
    border: 1px solid #1E293B;
    border-radius: 8px;
    selection-background-color: #1E3A5F;
    selection-color: #FFD700;
}

QHeaderView::section {
    background-color: #0B0E14;
    color: #00D2FF;
    padding: 10px;
    border: none;
    border-bottom: 2px solid #FFD700;
    font-weight: bold;
    font-size: 12px;
}

/* Progress Bar */
QProgressBar {
    background-color: #0B0E14;
    border: 1px solid #2D3748;
    border-radius: 5px;
    text-align: center;
    color: #FFFFFF;
    font-weight: bold;
    font-size: 11px;
}

QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00D2FF, stop:1 #FFD700);
    border-radius: 4px;
}

/* Status Bar */
QStatusBar {
    background-color: #0B0E14;
    color: #94A3B8;
    border-top: 1px solid #1E293B;
}
"""

LIGHT_THEME = """
QMainWindow, QDialog {
    background-color: #F1F5F9;
    color: #0F172A;
    font-family: "Segoe UI", Arial, sans-serif;
}

#Sidebar {
    background-color: #FFFFFF;
    border-right: 1px solid #CBD5E1;
}

#BrandTitle {
    color: #B45309;
    font-size: 18px;
    font-weight: bold;
    letter-spacing: 1px;
}

#BrandSubtitle {
    color: #0284C7;
    font-size: 10px;
    font-weight: bold;
    letter-spacing: 1.5px;
}

QPushButton#NavButton {
    background-color: transparent;
    color: #475569;
    text-align: left;
    padding: 12px 18px;
    border: none;
    border-radius: 6px;
    font-size: 13px;
    font-weight: 600;
}

QPushButton#NavButton:hover {
    background-color: #E2E8F0;
    color: #0284C7;
}

QPushButton#NavButton:checked {
    background-color: #E0F2FE;
    color: #B45309;
    border-left: 4px solid #0284C7;
}

#TopBar, #Card {
    background-color: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
}

QLineEdit, QComboBox, QSpinBox, QTimeEdit {
    background-color: #F8FAFC;
    color: #0F172A;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 8px 12px;
    font-size: 13px;
}

QLineEdit:focus, QComboBox:focus, QSpinBox:focus {
    border: 1px solid #0284C7;
}

QPushButton#PrimaryBtn {
    background-color: #0284C7;
    color: #FFFFFF;
    font-weight: bold;
    border: none;
    border-radius: 6px;
    padding: 9px 18px;
    font-size: 13px;
}

QPushButton#PrimaryBtn:hover {
    background-color: #0369A1;
}

QPushButton#GoldBtn {
    background-color: #D97706;
    color: #FFFFFF;
    font-weight: bold;
    border: none;
    border-radius: 6px;
    padding: 8px 14px;
    font-size: 12px;
}

QPushButton#ControlBtn {
    background-color: #E2E8F0;
    color: #1E293B;
    border: 1px solid #CBD5E1;
    border-radius: 5px;
    padding: 6px 12px;
    font-size: 12px;
}

QPushButton#DangerBtn {
    background-color: #FEE2E2;
    color: #991B1B;
    border: 1px solid #FCA5A5;
    border-radius: 5px;
    padding: 6px 12px;
    font-size: 12px;
}

QTableWidget {
    background-color: #FFFFFF;
    alternate-background-color: #F8FAFC;
    color: #0F172A;
    gridline-color: #E2E8F0;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    selection-background-color: #BAE6FD;
    selection-color: #0F172A;
}

QHeaderView::section {
    background-color: #F1F5F9;
    color: #0284C7;
    padding: 10px;
    border: none;
    border-bottom: 2px solid #D97706;
    font-weight: bold;
    font-size: 12px;
}

QProgressBar {
    background-color: #E2E8F0;
    border: 1px solid #CBD5E1;
    border-radius: 5px;
    text-align: center;
    color: #0F172A;
    font-weight: bold;
    font-size: 11px;
}

QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0284C7, stop:1 #D97706);
    border-radius: 4px;
}

QStatusBar {
    background-color: #FFFFFF;
    color: #475569;
    border-top: 1px solid #CBD5E1;
}
"""
