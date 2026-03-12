import re
from PySide6.QtWidgets import (
    QApplication, QTextEdit, QLabel, QVBoxLayout, QWidget, QMenu
)
from PySide6.QtGui import QTextCharFormat, QTextCursor
from PySide6.QtCore import Qt


class SpellCheckEditor(QWidget):

    def __init__(self, checker):
        super().__init__()

        self.checker = checker

        self.setWindowTitle("Spell Checker Editor")
        self.resize(700, 500)

        # ---------- Title ----------
        self.title = QLabel("Spell Checker Editor")
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setStyleSheet("""
        font-size:18pt;
        font-weight:bold;
        color:#4A90E2;
        """)

        # ---------- Text Editor ----------
        self.editor = QTextEdit()
        self.editor.setAcceptRichText(False)

        self.editor.textChanged.connect(self.check_spelling)

        self.editor.setContextMenuPolicy(Qt.CustomContextMenu)
        self.editor.customContextMenuRequested.connect(self.show_context_menu)

        self.editor.setStyleSheet("""
        QTextEdit {
            font-size:14pt;
            border:2px solid #4A90E2;
            border-radius:10px;
            padding:12px;
            color:black;
            background:white;
        }
        """)

        # ---------- Status ----------
        self.lbl_words = QLabel("Total words: 0")
        self.lbl_status = QLabel("Misspelled words: 0")

        self.lbl_words.setStyleSheet("font-size:11pt; color:#444;")
        self.lbl_status.setStyleSheet("font-size:11pt; color:#444;")

        # ---------- Layout ----------
        layout = QVBoxLayout()
        layout.addWidget(self.title)
        layout.addWidget(self.editor)
        layout.addWidget(self.lbl_words)
        layout.addWidget(self.lbl_status)

        self.setLayout(layout)

        self.misspelled_ranges = []

    # ---------- Spell Check ----------
    def check_spelling(self):

        text = self.editor.toPlainText()

        selections = []
        self.misspelled_ranges = []
        misspelled_count = 0

        words = re.findall(r"\b[\w']+\b", text)
        self.lbl_words.setText(f"Total words: {len(words)}")

        for m in re.finditer(r"\b[\w']+\b", text):

            word = m.group()

            if not self.checker.check(word.lower()):

                cursor = self.editor.textCursor()
                cursor.setPosition(m.start())
                cursor.setPosition(m.end(), QTextCursor.KeepAnchor)

                fmt = QTextCharFormat()
                fmt.setUnderlineColor(Qt.red)
                fmt.setUnderlineStyle(QTextCharFormat.SpellCheckUnderline)

                selection = QTextEdit.ExtraSelection()
                selection.cursor = cursor
                selection.format = fmt

                selections.append(selection)

                self.misspelled_ranges.append((m.start(), m.end(), word))
                misspelled_count += 1

        self.editor.setExtraSelections(selections)

        self.lbl_status.setText(f"Misspelled words: {misspelled_count}")

    # ---------- Context Menu ----------
    def show_context_menu(self, pos):

        cursor = self.editor.cursorForPosition(pos)
        position = cursor.position()

        for start, end, word in self.misspelled_ranges:

            if start <= position < end:

                suggestions = self.checker.suggest(word)[:5]

                menu = QMenu(self)

                # FIXED STYLE
                menu.setStyleSheet("""
                QMenu {
                    background-color: white;
                    border: 1px solid #4A90E2;
                    border-radius:6px;
                }

                QMenu::item {
                    background-color: transparent;
                    color: black;
                    padding: 6px 25px;
                }

                QMenu::item:selected {
                    background-color: #4A90E2;
                    color: white;
                }

                QMenu::item:disabled {
                    color: gray;
                }
                """)

                if suggestions:

                    for s in suggestions:
                        action = menu.addAction(s)

                        action.triggered.connect(
                            lambda _, sug=s, st=start, en=end:
                            self.replace_word(sug, st, en)
                        )

                else:
                    no_action = menu.addAction("No suggestions")
                    no_action.setEnabled(False)

                menu.exec(self.editor.mapToGlobal(pos))
                return

        # Normal menu for correct words
        menu = self.editor.createStandardContextMenu()
        menu.exec(self.editor.mapToGlobal(pos))

    # ---------- Replace Word ----------
    def replace_word(self, suggestion, start, end):

        cursor = self.editor.textCursor()

        cursor.setPosition(start)
        cursor.setPosition(end, QTextCursor.KeepAnchor)

        cursor.insertText(suggestion)

        self.check_spelling()