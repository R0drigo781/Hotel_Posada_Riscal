from PyQt5 import QtWidgets, QtGui, QtCore
from utils.utils import get_image_path

class DialogoMensaje(QtWidgets.QDialog):
    def __init__(self, tipo, texto, titulo="Mensaje", parent=None):
        super().__init__(parent)
        self.setWindowTitle(titulo)
        self.setFixedSize(400, 140)
        self.setStyleSheet("background-color: white;")

        layout = QtWidgets.QHBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)

        icon_path = {
            "éxito": get_image_path("Check.png"),
            "error": get_image_path("Cruz.png"),
            "advertencia": get_image_path("Cruz.png"),
        }.get(tipo.lower(), get_image_path("Check.png"))

        icono = QtWidgets.QLabel()
        pixmap = QtGui.QPixmap(icon_path).scaled(48, 48, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)
        icono.setPixmap(pixmap)
        icono.setFixedSize(48, 48)
        icono.setAlignment(QtCore.Qt.AlignCenter)

        label = QtWidgets.QLabel(texto)
        label.setStyleSheet("color: black; font: 10pt 'Roboto';")
        label.setWordWrap(True)
        label.setAlignment(QtCore.Qt.AlignVCenter | QtCore.Qt.AlignLeft)

        vertical = QtWidgets.QVBoxLayout()
        vertical.addWidget(label)

        btn_ok = QtWidgets.QPushButton("OK")
        btn_ok.setStyleSheet("""
            QPushButton {
                background-color: white;
                color: black;
                border: 1px solid gray;
                padding: 5px 10px;
                font: 10pt 'Roboto';
            }
            QPushButton:hover {
                background-color: #f0f0f0;
            }
        """)
        btn_ok.clicked.connect(self.accept)
        vertical.addWidget(btn_ok, alignment=QtCore.Qt.AlignRight)

        layout.addWidget(icono, alignment=QtCore.Qt.AlignVCenter)
        layout.addLayout(vertical)
