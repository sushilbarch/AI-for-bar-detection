import sys
from pathlib import Path
from PyQt5 import QtWidgets, QtGui, QtCore
import cv2
from core.detection import detect_bars, draw_preview
from core.bbs_logic import bars_to_dataframe
from export.excel_writer import save_bbs_excel
from export.dxf_writer import save_bars_dxf

APP_TITLE = "Auto BBS Generator (Image → CAD → Excel)"
BASE_DIR = Path(__file__).resolve().parent

class ImageLabel(QtWidgets.QLabel):
    def set_cv_image(self, img):
        h, w = img.shape[:2]
        bytes_per_line = 3 * w
        qimg = QtGui.QImage(img.data, w, h, bytes_per_line, QtGui.QImage.Format.Format_BGR888)
        pix = QtGui.QPixmap.fromImage(qimg)
        self.setPixmap(pix.scaled(self.size(), QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation))

class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_TITLE)
        self.resize(1100, 700)
        self.bars = []
        self.current_image = None
        self.current_image_path = None
        self.scale_ratio = 50.0
        self.project_name = "Demo Project"

        tabs = QtWidgets.QTabWidget()
        self.setCentralWidget(tabs)

        # Tab 1: Upload & Detect
        self.img_label = ImageLabel()
        self.img_label.setMinimumHeight(400)
        open_btn = QtWidgets.QPushButton("Open Image/PDF")
        detect_btn = QtWidgets.QPushButton("Run Detection")
        scale_input = QtWidgets.QDoubleSpinBox()
        scale_input.setRange(1.0, 500.0); scale_input.setValue(self.scale_ratio); scale_input.setPrefix("1:")
        scale_input.valueChanged.connect(self._update_scale)

        top_bar = QtWidgets.QHBoxLayout()
        top_bar.addWidget(open_btn); top_bar.addWidget(detect_btn)
        top_bar.addWidget(QtWidgets.QLabel("Scale")); top_bar.addWidget(scale_input); top_bar.addStretch()

        v1 = QtWidgets.QVBoxLayout(); v1.addLayout(top_bar); v1.addWidget(self.img_label)
        tab1 = QtWidgets.QWidget(); tab1.setLayout(v1); tabs.addTab(tab1, "Upload & Detect")

        # Tab 2: BBS Table
        self.table = QtWidgets.QTableWidget(0, 8)
        self.table.setHorizontalHeaderLabels(["Mark","Member","Bar Φ (mm)","Shape","No.","L (mm)","Total (m)","Wt (kg)"])
        self.table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        v2 = QtWidgets.QVBoxLayout(); v2.addWidget(self.table)
        tab2 = QtWidgets.QWidget(); tab2.setLayout(v2); tabs.addTab(tab2, "BBS Table")

        # Tab 3: Export
        export_excel_btn = QtWidgets.QPushButton("Export Excel (.xlsx)")
        export_dxf_btn = QtWidgets.QPushButton("Export DXF (.dxf)")
        pname_edit = QtWidgets.QLineEdit(self.project_name)
        form = QtWidgets.QFormLayout()
        form.addRow("Project Name", pname_edit)
        form.addRow(export_excel_btn); form.addRow(export_dxf_btn)
        tab3 = QtWidgets.QWidget(); tab3.setLayout(form); tabs.addTab(tab3, "Export")

        open_btn.clicked.connect(self.open_image)
        detect_btn.clicked.connect(self.run_detection)
        export_excel_btn.clicked.connect(self.export_excel)
        export_dxf_btn.clicked.connect(self.export_dxf)
        pname_edit.textChanged.connect(self._set_project)

        self.statusBar().showMessage("Ready")

    def _set_project(self, s): self.project_name = s
    def _update_scale(self, v): self.scale_ratio = v

    def open_image(self):
        path, _ = QtWidgets.QFileDialog.getOpenFileName(self, "Open Drawing/Image", str(BASE_DIR/"samples"),
            "Images (*.png *.jpg *.jpeg *.bmp);;PDF Files (*.pdf)")
        if not path: return
        if path.lower().endswith(".pdf"):
            QtWidgets.QMessageBox.information(self, "PDF note", "PDF preview not implemented yet. Convert to image for now.")
            return
        self.current_image_path = path
        img = cv2.imread(path)
        if img is None:
            QtWidgets.QMessageBox.warning(self, "Error", "Failed to load image."); return
        self.current_image = img
        self.img_label.set_cv_image(img)
        self.statusBar().showMessage(f"Loaded: {path}")

    def run_detection(self):
        if not self.current_image_path:
            QtWidgets.QMessageBox.warning(self, "No image", "Open an image first."); return
        self.bars = detect_bars(self.current_image_path, self.scale_ratio)
        preview = draw_preview(self.current_image_path, self.bars)
        self.img_label.set_cv_image(preview)
        self.populate_table()
        self.statusBar().showMessage(f"Detected {len(self.bars)} bars")

    def populate_table(self):
        df = bars_to_dataframe(self.bars)
        self.table.setRowCount(len(df))
        keys = ["Mark","Member","Bar Φ (mm)","Shape","No.","L (mm)","Total (m)","Wt (kg)"]
        for r, row in df.iterrows():
            for c, key in enumerate(keys):
                item = QtWidgets.QTableWidgetItem(str(row[key]))
                if r == 0: item.setBackground(QtGui.QColor("#eef6ff"))
                self.table.setItem(r, c, item)

    def export_excel(self):
        if not self.bars:
            QtWidgets.QMessageBox.warning(self, "No data", "Run detection first."); return
        out_dir = BASE_DIR/"outputs"; out_dir.mkdir(exist_ok=True)
        out_path = out_dir/f"BBS_{self.project_name.replace(' ','_')}.xlsx"
        df = bars_to_dataframe(self.bars)
        save_bbs_excel(df, str(out_path), project_name=self.project_name, author="AutoBBS")
        QtWidgets.QMessageBox.information(self, "Saved", f"Excel saved to\n{out_path}")

    def export_dxf(self):
        if not self.bars:
            QtWidgets.QMessageBox.warning(self, "No data", "Run detection first."); return
        out_dir = BASE_DIR/"outputs"; out_dir.mkdir(exist_ok=True)
        out_path = out_dir/f"BBS_{self.project_name.replace(' ','_')}.dxf"
        save_bars_dxf(str(out_path), self.bars)
        QtWidgets.QMessageBox.information(self, "Saved", f"DXF saved to\n{out_path}")

def main():
    app = QtWidgets.QApplication(sys.argv); win = MainWindow(); win.show(); sys.exit(app.exec_())

if __name__ == "__main__": main()
