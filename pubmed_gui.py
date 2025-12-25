import sys
import os
import traceback
from PyQt6.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QTextEdit,
    QFileDialog, QLineEdit, QCheckBox, QProgressBar,
    QVBoxLayout, QHBoxLayout, QGridLayout, QMessageBox
)
from PyQt6.QtCore import QThread, pyqtSignal
from pubmed_crawler import crawl_pubmed


APP_QSS = """
* { font-family: "Segoe UI", "Microsoft YaHei", Arial; }
QWidget { background: #0D1117; color: #E6EDF3; }
QLabel { color: #E6EDF3; font-size: 14px; }
QPushButton {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                stop:0 #3B82F6, stop:1 #8B5CF6);
    border: none; border-radius: 10px; padding: 10px 14px; color: white;
}
QTextEdit {
    background: #161B22; border: 1px solid #30363D; border-radius: 8px;
}
QProgressBar {
    background: #161B22; border: 1px solid #30363D;
    border-radius: 8px; text-align: center;
}
QProgressBar::chunk {
    background-color: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                                       stop:0 #3B82F6, stop:1 #8B5CF6);
}
"""


class Worker(QThread):
    log = pyqtSignal(str)
    progress = pyqtSignal(int, int)

    def __init__(self, kw, out_dir, fields, headless):
        super().__init__()
        self.kw = kw
        self.out_dir = out_dir
        self.fields = fields
        self.headless = headless

    def run(self):
        crawl_pubmed(
            keyword=self.kw,
            out_dir=self.out_dir,
            fields=self.fields,
            headless=self.headless,
            progress_callback=lambda c, t: self.progress.emit(c, t),
            log_callback=lambda m: self.log.emit(m),
        )


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PubMed 自动爬取工具")
        self.resize(1100, 700)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        self.keyword = QLineEdit()
        self.out_dir = QLineEdit()

        btn_dir = QPushButton("选择输出文件夹")
        btn_dir.clicked.connect(self.choose_dir)

        self.headless = QCheckBox("无头模式")

        self.checks = {}
        grid = QGridLayout()
        fields = [
            "Title", "Authors", "Journal", "Impact_Factor",
            "MI", "H指数", "年文章数", "Publish_date",
            "Abstract", "Keywords"
        ]
        for i, f in enumerate(fields):
            cb = QCheckBox(f)
            cb.setChecked(True)
            self.checks[f] = cb
            grid.addWidget(cb, i // 5, i % 5)

        self.progress = QProgressBar()
        self.log = QTextEdit()
        self.log.setReadOnly(True)

        btn_start = QPushButton("开始爬取")
        btn_start.clicked.connect(self.start)

        layout.addWidget(QLabel("PubMed 检索关键词（URL 编码）"))
        layout.addWidget(self.keyword)

        h = QHBoxLayout()
        h.addWidget(self.out_dir)
        h.addWidget(btn_dir)
        layout.addLayout(h)

        layout.addLayout(grid)
        layout.addWidget(self.headless)
        layout.addWidget(self.progress)
        layout.addWidget(QLabel("运行日志 / Debug"))
        layout.addWidget(self.log)
        layout.addWidget(btn_start)

        self.setLayout(layout)

    def choose_dir(self):
        d = QFileDialog.getExistingDirectory(self, "选择输出目录")
        if d:
            self.out_dir.setText(d)

    def start(self):
        if not self.keyword.text():
            QMessageBox.warning(self, "错误", "请输入关键词")
            return

        fields = {k: v.isChecked() for k, v in self.checks.items()}

        self.worker = Worker(
            self.keyword.text(),
            self.out_dir.text() or os.getcwd(),
            fields,
            self.headless.isChecked(),
        )

        self.worker.log.connect(self.log.append)
        self.worker.progress.connect(self.update_progress)
        self.worker.start()

    def update_progress(self, cur, total):
        self.progress.setMaximum(total)
        self.progress.setValue(cur)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(APP_QSS)
    w = MainWindow()
    w.show()
    sys.exit(app.exec())
