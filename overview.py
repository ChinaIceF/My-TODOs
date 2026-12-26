from collections import defaultdict
from html import escape

from PyQt5.QtCore import QPoint, Qt
from PyQt5.QtWidgets import QMenu, QTextBrowser

from components import ThemedOptionCardPlane
from siui.components.widgets import SiLabel, SiSimpleButton
from siui.core.globals import SiGlobal


class Overview(ThemedOptionCardPlane):
    def __init__(self, parent):
        super().__init__(parent)
        self.setTitle("任务总览")
        self.setUseSignals(True)
        self.today = self.selected = None
        self.date_button = SiSimpleButton(self)
        self.date_button.resize(158, 32)
        self.date_button.setHint("选择完成日期")
        self.date_button.clicked.connect(self.chooseDay)
        self.header().addWidget(self.date_button, "right")
        self.menu = QMenu(self)
        self.menu.setFont(SiGlobal.siui.fonts["S_NORMAL"])

        self.summary = SiLabel(self)
        self.summary.setFont(SiGlobal.siui.fonts["S_NORMAL"])
        self.summary.setFixedHeight(24)
        self.details = QTextBrowser(self)
        self.details.setFont(SiGlobal.siui.fonts["S_NORMAL"])
        self.details.document().setDocumentMargin(0)
        self.details.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.body().setAdjustWidgetsSize(True)
        self.body().setSpacing(16)
        self.body().addWidget(self.summary)
        self.body().addWidget(self.details)
        self.footer().setFixedHeight(24)

    def reloadStyleSheet(self):
        colors = SiGlobal.siui.colors
        self.setThemeColor(colors["PANEL_THEME"])
        super().reloadStyleSheet()
        self.date_button.attachment().load(SiGlobal.siui.icons["fi-rr-calendar"])
        self.summary.setStyleSheet(f"color: {colors['TEXT_B']}")
        self.details.setStyleSheet(f"""
            QTextBrowser {{ border: none; background: transparent; color: {colors['TEXT_B']}; }}
            QScrollBar:vertical {{ width: 6px; background: transparent; }}
            QScrollBar::handle:vertical {{ background: {colors['TEXT_E']}; border-radius: 3px; min-height: 20px; }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: transparent; }}
        """)
        self.menu.setStyleSheet(f"""
            QMenu {{ background: {colors['BACKGROUND_COLOR']}; color: {colors['TEXT_B']};
                     border: 1px solid {colors['BORDER_COLOR']}; padding: 4px; }}
            QMenu::item {{ padding: 7px 14px; border-radius: 4px; }}
            QMenu::item:selected {{ background: {colors['TOGGLE_BUTTON_ON_BG']}; }}
        """)

    def refresh(self, today, tasks):
        self.pending = []
        self.completed = defaultdict(list)
        for task in tasks:
            if task.day:
                self.completed[task.day].append(task)
            else:
                self.pending.append(task)
        if self.selected == self.today or self.selected not in self.completed:
            self.selected = today
        self.today = today
        count = len(self.completed[today])
        total = len(tasks) - len(self.pending)
        self.summary.setText(f"待办 {len(self.pending)} 项　　今日完成 {count} 项　　累计完成 {total} 项")
        self.render()

    def chooseDay(self):
        self.menu.clear()
        days = [self.today] + sorted(set(self.completed) - {self.today}, reverse=True)
        for day in days:
            label = "今天" if day == self.today else day
            action = self.menu.addAction(f"{label}　·　完成 {len(self.completed[day])} 项")
            action.setData(day)
        action = self.menu.exec_(self.date_button.mapToGlobal(QPoint(0, self.date_button.height())))
        if action:
            self.selected = action.data()
            self.render()

    def render(self):
        day = self.selected
        self.date_button.attachment().setText(("今天 " if day == self.today else "") + day)
        self.date_button.adjustSize()
        self.header().adjustWidgetsGeometry()
        done = sorted(self.completed[day], key=lambda task: task.completed_at, reverse=True)
        rows = [f"<b>已完成 · {len(done)}</b>"]
        if not done:
            rows.append("<p>今天还没有完成记录</p>")
        for task in done:
            rows.append(f"<p>{task.completed_at[11:16]}　{self.task_text(task)}</p>")
        if day == self.today and self.pending:
            rows.append(f"<p><b>待办 · {len(self.pending)}</b></p>")
            rows.extend(f"<p>○　{self.task_text(task)}</p>" for task in self.pending)
        self.details.setHtml("".join(rows))
        self.details.document().setTextWidth(self.width() - 2 * self.spacing() - 8)
        height = int(self.details.document().size().height()) + 8
        self.details.setFixedHeight(min(height, 288))
        self.body().setFixedHeight(self.summary.height() + 16 + self.details.height())
        self.adjustSize()
        self.details.verticalScrollBar().setValue(0)

    @staticmethod
    def task_text(task):
        return escape(task.text).replace("\n", "<br>")
