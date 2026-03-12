import sys
from PySide6.QtWidgets import QApplication, QMainWindow
from spellchecker.spellchecker import SpellChecker
from spellchecker.gui import SpellCheckEditor

class MainWindow(QMainWindow):
    def __init__(self, checker):
        super().__init__()
        self.setWindowTitle("✨ SpellChecker")
        self.setGeometry(300, 150, 900, 600)
        self.setStyleSheet("background-color: #F5F7FA;")

        # Main editor widget
        self.editor_widget = SpellCheckEditor(checker)
        self.setCentralWidget(self.editor_widget)

if __name__ == "__main__":
    # Load small/common lexicon
    with open("lexicon.txt", "r", encoding="utf-8") as f:
        lexicon = [line.strip().lower() for line in f if line.strip()]

    checker = SpellChecker(lexicon, k=50)  # adjust k for speed/accuracy

    app = QApplication(sys.argv)
    window = MainWindow(checker)
    window.show()
    sys.exit(app.exec())