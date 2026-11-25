"""
Text widget (scrolling by default) with a small 'tag' API for coloured spans and highlights.
"""
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QTextCharFormat, QColor, QTextCursor, QTextDocument, QFontDatabase, QFont
from PySide6.QtWidgets import QPlainTextEdit, QTextEdit


class WbScrolledText(QPlainTextEdit):
    """
    QPlainTextEdit with:
      - set_text/get_text/clear
      - tag_configure(name, foreground, background) + append_text(text, tag) for coloured text
      - highlight ranges (search results) using extra selections: add_highlight / clear_highlights
      - text_modified signal (any user/programmatic change)
    """
    text_modified = Signal()

    def __init__(self, parent=None, *, text=None, wrap=True, height_lines=None, read_only=False, mono=True):
        super().__init__(parent)
        self._tags: dict[str, QTextCharFormat] = {}
        self._highlights: dict[str, list] = {}
        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.WidgetWidth if wrap else QPlainTextEdit.LineWrapMode.NoWrap)
        if mono:
            self.setFont(QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont))
        if read_only:
            self.setReadOnly(True)
        if height_lines:
            self.set_height_lines(height_lines)
        if text is not None:
            self.set_text(text)
        self.textChanged.connect(self.text_modified)

    def set_height_lines(self, lines: int):
        fm = self.fontMetrics()
        self.setMinimumHeight(int(fm.lineSpacing() * lines + 12))

    def set_fixed_lines(self, lines: int):
        """ Fix the height to the number of lines """
        self.setFixedHeight(int(self.fontMetrics().lineSpacing() * lines + 12))

    def set_font_size(self, size: int):
        f = QFont(self.font())
        f.setPointSize(size)
        self.setFont(f)

    # --- text ---
    def get_text(self) -> str:
        return self.toPlainText()

    def set_text(self, text: str | None):
        self._highlights.clear()
        self.setExtraSelections([])
        self.setPlainText(text or "")

    def clear_text(self):
        self.set_text("")

    def tag_configure(self, name, foreground=None, background=None, bold=False):
        fmt = QTextCharFormat()
        if foreground:
            fmt.setForeground(QColor(str(foreground)))
        if background:
            fmt.setBackground(QColor(str(background)))
        if bold:
            fmt.setFontWeight(QFont.Weight.Bold)
        self._tags[str(name)] = fmt

    def append_text(self, text: str, tag: str | None = None, newline=False):
        """
        Insert text at the end (optionally coloured by tag). Does not move the user's scroll position
        unless they are already at the end.
        """
        sb = self.verticalScrollBar()
        at_end = sb.value() >= sb.maximum() - 2
        cur = QTextCursor(self.document())
        cur.movePosition(QTextCursor.MoveOperation.End)
        fmt = self._tags.get(str(tag)) if tag else None
        if fmt is not None:
            cur.insertText(text + ("\n" if newline else ""), fmt)
        else:
            cur.insertText(text + ("\n" if newline else ""))
        if at_end:
            sb.setValue(sb.maximum())

    def see_end(self):
        sb = self.verticalScrollBar()
        sb.setValue(sb.maximum())

    def text_length(self) -> int:
        return self.document().characterCount() - 1

    # --- highlights ---
    def add_highlight(self, tag: str, start: int, end: int):
        sel = QTextEdit.ExtraSelection()
        cur = QTextCursor(self.document())
        cur.setPosition(start)
        cur.setPosition(end, QTextCursor.MoveMode.KeepAnchor)
        sel.cursor = cur
        sel.format = self._tags.get(str(tag), QTextCharFormat())
        self._highlights.setdefault(tag, []).append(sel)
        self._refresh_highlights()

    def set_highlights(self, tag: str, ranges):
        """ Replace all highlights for a tag with the given (start, end) ranges (bulk - efficient). """
        sels = []
        fmt = self._tags.get(str(tag), QTextCharFormat())
        for start, end in ranges:
            sel = QTextEdit.ExtraSelection()
            cur = QTextCursor(self.document())
            cur.setPosition(start)
            cur.setPosition(end, QTextCursor.MoveMode.KeepAnchor)
            sel.cursor = cur
            sel.format = fmt
            sels.append(sel)
        self._highlights[tag] = sels
        self._refresh_highlights()

    def clear_highlights(self, tag: str | None = None):
        if tag is None:
            self._highlights.clear()
        else:
            self._highlights.pop(tag, None)
        self._refresh_highlights()

    def _refresh_highlights(self):
        allsel = []
        for sels in self._highlights.values():
            allsel.extend(sels)
        self.setExtraSelections(allsel)

    def find_all(self, term: str, case_sensitive=False) -> list[tuple[int, int]]:
        """ @return list of (start, end) character positions """
        result = []
        if not term:
            return result
        flags = QTextDocument.FindFlag(0)
        if case_sensitive:
            flags |= QTextDocument.FindFlag.FindCaseSensitively
        cur = QTextCursor(self.document())
        while True:
            cur = self.document().find(term, cur, flags)
            if cur.isNull():
                break
            result.append((cur.selectionStart(), cur.selectionEnd()))
        return result

    def scroll_to_position(self, pos: int):
        cur = QTextCursor(self.document())
        cur.setPosition(pos)
        self.setTextCursor(cur)
        self.centerCursor()


# Compat alias (EditText was the Tk 'text with modified callback')
EditText = WbScrolledText
