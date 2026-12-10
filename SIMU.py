import sys
import numpy as np

#Tambien puede correr lo programas directamente#
"""INSTALAR LIBRERIAS:
pip install numpy scipy matplotlib pyqt5 pyqtgraph pillow pandas pyserial

PARA VERIFICAR
pip list
"""

from PyQt5.QtWidgets import (
    QApplication,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QPushButton,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QComboBox,
    QMessageBox,
    QFileDialog,
    QHeaderView
)

from PyQt5.QtGui import QColor

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.figure import Figure

K = 8.99e9

class Charge:

    def __init__(self, x, y, q):

        self.x = x
        self.y = y
        self.q = q


class FieldCanvas(FigureCanvasQTAgg):

    def __init__(self, charges, simulator=None):

        self.fig = Figure(
            figsize=(14, 10),
            facecolor="white"
        )

        self.ax = self.fig.add_subplot(111)

        super().__init__(self.fig)

        self.charges = charges
        self.simulator = simulator
        self.selected = None

        self.draw_field()

        self.mpl_connect(
            "button_press_event",
            self.on_press
        )

        self.mpl_connect(
            "motion_notify_event",
            self.on_motion
        )

        self.mpl_connect(
            "button_release_event",
            self.on_release
        )

    def compute_field(self):

        x = np.linspace(-5,5,180)
        y = np.linspace(-5,5,180)

        X,Y = np.meshgrid(x,y)

        Ex = np.zeros_like(X)
        Ey = np.zeros_like(Y)

        for c in self.charges:

            dx = X-c.x
            dy = Y-c.y

            r = np.sqrt(dx**2+dy**2)

            r = np.maximum(r,0.05)

            Ex += K*c.q*dx/r**3
            Ey += K*c.q*dy/r**3

        return X,Y,Ex,Ey

    def compute_potential(self):

        x = np.linspace(-5,5,180)
        y = np.linspace(-5,5,180)

        X,Y = np.meshgrid(x,y)

        V = np.zeros_like(X)

        for c in self.charges:

            r = np.sqrt(
                (X-c.x)**2 +
                (Y-c.y)**2
            )

            r = np.maximum(r,0.05)

            V += K*c.q/r

        return X,Y,V

    def coulomb_forces(self):

        forces = []

        for i,c1 in enumerate(self.charges):

            Fx = 0
            Fy = 0

            for j,c2 in enumerate(self.charges):

                if i == j:
                    continue

                dx = c1.x-c2.x
                dy = c1.y-c2.y

                r = np.sqrt(dx**2+dy**2)

                r = max(r,0.05)

                F = K*c1.q*c2.q/r**2

                Fx += F*dx/r
                Fy += F*dy/r

            forces.append((Fx,Fy))

        return forces

    def draw_field(self):

        self.fig.clear()

        gs = self.fig.add_gridspec(
            1,
            2,
            width_ratios=[0.04,0.96]
        )

        cax = self.fig.add_subplot(gs[0])
        self.ax = self.fig.add_subplot(gs[1])

        X,Y,Ex,Ey = self.compute_field()

        _,_,V = self.compute_potential()

        contour = self.ax.contourf(
            X,
            Y,
            V,
            60,
            cmap="coolwarm"
        )

        self.fig.colorbar(
            contour,
            cax=cax
        )

        self.ax.streamplot(
            X,
            Y,
            Ex,
            Ey,
            density=2,
            color="black"
        )

        for c in self.charges:

            color = "red" if c.q > 0 else "blue"

            self.ax.scatter(
                c.x,
                c.y,
                s=350,
                c=color,
                edgecolors="black"
            )

        self.ax.set_xlim(-5,5)
        self.ax.set_ylim(-5,5)

        self.ax.set_aspect(
            "equal"
        )

        self.ax.set_title(
            "SIMULADOR DE CAMPOS ELÉCTRICOS",
            fontsize=18
        )

        self.fig.subplots_adjust(
            left=0.04,
            right=0.98,
            top=0.95,
            bottom=0.05
        )

        self.draw()

    def on_press(self,event):

        if event.xdata is None:
            return

        for c in self.charges:

            d = np.sqrt(
                (event.xdata-c.x)**2 +
                (event.ydata-c.y)**2
            )

            if d < 0.3:

                self.selected = c
                return

    def on_motion(self,event):

        if self.selected is None:
            return

        if event.xdata is None:
            return

        self.selected.x = event.xdata
        self.selected.y = event.ydata

        self.draw_field()

        if self.simulator:
            self.simulator.refresh_table()

    def on_release(self,event):

        self.selected = None
class Simulator(QWidget):

    def __init__(self):

        super().__init__()

        self.setWindowTitle(
            "Simulador Multipolar"
        )

        self.resize(1800,900)

        self.charges = []

        self.create_ui()

        self.load_config()

    def create_ui(self):

        layout = QHBoxLayout()

        self.canvas = FieldCanvas(
            self.charges,
            self
        )

        layout.addWidget(
            self.canvas,
            12
        )

        panel = QVBoxLayout()

        self.combo = QComboBox()

        self.combo.addItems([
            "Monopolo",
            "Dipolo",
            "Tripolo",
            "Cuadrupolo",
            "Hexapolo",
            "Octopolo",
            "10 Cargas"
        ])

        panel.addWidget(
            self.combo
        )

        btn = QPushButton(
            "Cargar Configuración"
        )

        btn.clicked.connect(
            self.load_config
        )

        panel.addWidget(btn)

        self.table = QTableWidget()

        self.table.setColumnCount(4)

        self.table.setHorizontalHeaderLabels([
            "Carga",
            "X",
            "Y",
            "q(nC)"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        panel.addWidget(self.table)

        btn_update = QPushButton(
            "Actualizar"
        )

        btn_update.clicked.connect(
            self.update_from_table
        )

        panel.addWidget(btn_update)

        btn_add = QPushButton(
            "Agregar carga"
        )

        btn_add.clicked.connect(
            self.add_charge
        )

        panel.addWidget(btn_add)

        btn_delete = QPushButton(
            "Eliminar última"
        )

        btn_delete.clicked.connect(
            self.delete_charge
        )

        panel.addWidget(btn_delete)

        layout.addLayout(
            panel,
            2
        )

        self.setLayout(layout)

    # =====================================
    # ESTE MÉTODO FALTABA
    # =====================================

    def load_config(self):

        opcion = self.combo.currentText()

        if opcion == "Monopolo":

            self.charges[:] = [
                Charge(0,0,1e-9)
            ]

        elif opcion == "Dipolo":

            self.charges[:] = [
                Charge(-1,0,1e-9),
                Charge(1,0,-1e-9)
            ]

        elif opcion == "Tripolo":

            self.charges[:] = [
                Charge(-1,0,1e-9),
                Charge(1,0,-1e-9),
                Charge(0,1,1e-9)
            ]

        elif opcion == "Cuadrupolo":

            self.charges[:] = [
                Charge(-1,1,1e-9),
                Charge(1,1,-1e-9),
                Charge(-1,-1,-1e-9),
                Charge(1,-1,1e-9)
            ]

        elif opcion == "Hexapolo":

            self.charges[:] = [

                Charge(-2,0,1e-9),

                Charge(-1,1,-1e-9),
                Charge(-1,-1,1e-9),

                Charge(1,1,-1e-9),
                Charge(1,-1,1e-9),

                Charge(2,0,-1e-9)
            ]

        elif opcion == "Octopolo":

            self.charges[:] = [

                Charge(-2,2,1e-9),
                Charge(0,2,-1e-9),
                Charge(2,2,1e-9),

                Charge(-2,0,-1e-9),
                Charge(2,0,-1e-9),

                Charge(-2,-2,1e-9),
                Charge(0,-2,-1e-9),
                Charge(2,-2,1e-9)
            ]

        else:

            self.charges[:] = []

            for i in range(10):

                self.charges.append(

                    Charge(
                        -2 + (i % 5),
                        2 if i < 5 else -2,
                        1e-9 if i % 2 == 0 else -1e-9
                    )
                )

        self.refresh_table()

        self.canvas.draw_field()

    def refresh_table(self):

        self.table.blockSignals(True)

        self.table.setRowCount(
            len(self.charges)
        )

        for i,c in enumerate(self.charges):

            self.table.setItem(
                i,0,
                QTableWidgetItem(str(i+1))
            )

            self.table.setItem(
                i,1,
                QTableWidgetItem(f"{c.x:.3f}")
            )

            self.table.setItem(
                i,2,
                QTableWidgetItem(f"{c.y:.3f}")
            )

            self.table.setItem(
                i,3,
                QTableWidgetItem(f"{c.q*1e9:.3f}")
            )

        self.table.blockSignals(False)

    def update_from_table(self):

        try:

            for fila,c in enumerate(self.charges):

                c.x = float(
                    self.table.item(fila,1).text()
                )

                c.y = float(
                    self.table.item(fila,2).text()
                )

                c.q = float(
                    self.table.item(fila,3).text()
                ) * 1e-9

            self.canvas.draw_field()

        except Exception as e:

            QMessageBox.warning(
                self,
                "Error",
                str(e)
            )

    def add_charge(self):

        self.charges.append(
            Charge(0,0,1e-9)
        )

        self.refresh_table()

        self.canvas.draw_field()

    def delete_charge(self):

        if self.charges:

            self.charges.pop()

        self.refresh_table()

        self.canvas.draw_field()

"""AUTOR: Martin S. Hdz Valdes"""
if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = Simulator()

    window.showMaximized()

    sys.exit(app.exec())