import os
import sys
from pathlib import Path
from datetime import date

from PyQt5.QtCore import QPoint, QSignalBlocker, QTimer
from PyQt5.QtWidgets import QMenu, QMessageBox, QSystemTrayIcon
from overview import Overview

from components import ThemedOptionCardPlane
from icons import IconDictionary
from PyQt5.QtGui import QColor, QIcon, QPainter, QPixmap
from PyQt5.QtCore import Qt, pyqtSignal, QCoreApplication
from PyQt5.QtWidgets import QGraphicsDropShadowEffect, QMainWindow, QTextEdit
from settings_parser import SettingsParser
from todos_parser import TODOParser

from siui.components.widgets import (
    SiCheckBox,
    SiDenseHContainer,
    SiDenseVContainer,
    SiLabel,
    SiSimpleButton,
    SiSvgLabel,
    SiSwitch,
    SiToggleButton,
)
from siui.core.animation import SiExpAnimation
from siui.core.color import Color
from siui.core.globals import NewGlobal, SiGlobal
from siui.gui.tooltip import ToolTipWindow

# 共享应用状态
SiGlobal.todo_list = NewGlobal()

# 创建锁定位置变量
SiGlobal.todo_list.position_locked = False

# 创建设置文件解析器并写入全局变量
data_dir = Path(sys.executable if getattr(sys, "frozen", False) else __file__).resolve().parent
SiGlobal.todo_list.settings_parser = SettingsParser(data_dir / "options.ini")
SiGlobal.todo_list.todos_parser = TODOParser(data_dir / "todos.ini")

def lock_position(state):
    SiGlobal.todo_list.position_locked = state


# 主题颜色
def load_colors(is_dark=True):
    if is_dark is True:  # 深色主题
        # 加载图标
        SiGlobal.siui.icons.update(IconDictionary(color="#e1d9e8").icons)

        # 设置颜色
        SiGlobal.siui.colors["THEME"] = "#e1d9e8"
        SiGlobal.siui.colors["PANEL_THEME"] = "#0F85D3"
        SiGlobal.siui.colors["BACKGROUND_COLOR"] = "#252229"
        SiGlobal.siui.colors["BACKGROUND_DARK_COLOR"] = SiGlobal.siui.colors["INTERFACE_BG_A"]
        SiGlobal.siui.colors["BORDER_COLOR"] = "#3b373f"
        SiGlobal.siui.colors["TOOLTIP_BG"] = "ef413a47"
        SiGlobal.siui.colors["SVG_A"] = SiGlobal.siui.colors["THEME"]

        SiGlobal.siui.colors["THEME_TRANSITION_A"] = "#52389a"
        SiGlobal.siui.colors["THEME_TRANSITION_B"] = "#9c4e8b"

        SiGlobal.siui.colors["TEXT_A"] = "#FFFFFF"
        SiGlobal.siui.colors["TEXT_B"] = "#e1d9e8"
        SiGlobal.siui.colors["TEXT_C"] = Color.transparency(SiGlobal.siui.colors["THEME"], 0.75)
        SiGlobal.siui.colors["TEXT_D"] = Color.transparency(SiGlobal.siui.colors["THEME"], 0.6)
        SiGlobal.siui.colors["TEXT_E"] = Color.transparency(SiGlobal.siui.colors["THEME"], 0.5)

        SiGlobal.siui.colors["SWITCH_DEACTIVATE"] = "#D2D2D2"
        SiGlobal.siui.colors["SWITCH_ACTIVATE"] = "#100912"

        SiGlobal.siui.colors["BUTTON_HOVER"] = "#10FFFFFF"
        SiGlobal.siui.colors["BUTTON_FLASH"] = "#20FFFFFF"

        SiGlobal.siui.colors["SIMPLE_BUTTON_BG"] = Color.transparency(SiGlobal.siui.colors["THEME"], 0.1)

        SiGlobal.siui.colors["TOGGLE_BUTTON_OFF_BG"] = Color.transparency(SiGlobal.siui.colors["THEME"], 0)
        SiGlobal.siui.colors["TOGGLE_BUTTON_ON_BG"] = Color.transparency(SiGlobal.siui.colors["THEME"], 0.1)

    else:  # 亮色主题
        # 加载图标
        SiGlobal.siui.icons.update(IconDictionary(color="#0F85D3").icons)

        # 设置颜色
        SiGlobal.siui.colors["THEME"] = "#0F85D3"
        SiGlobal.siui.colors["PANEL_THEME"] = "#0F85D3"
        SiGlobal.siui.colors["BACKGROUND_COLOR"] = "#F3F3F3"
        SiGlobal.siui.colors["BACKGROUND_DARK_COLOR"] = "#e8e8e8"
        SiGlobal.siui.colors["BORDER_COLOR"] = "#d0d0d0"
        SiGlobal.siui.colors["TOOLTIP_BG"] = "#F3F3F3"
        SiGlobal.siui.colors["SVG_A"] = SiGlobal.siui.colors["THEME"]

        SiGlobal.siui.colors["THEME_TRANSITION_A"] = "#2abed8"
        SiGlobal.siui.colors["THEME_TRANSITION_B"] = "#2ad98e"

        SiGlobal.siui.colors["TEXT_A"] = "#1f1f2f"
        SiGlobal.siui.colors["TEXT_B"] = Color.transparency(SiGlobal.siui.colors["TEXT_A"], 0.85)
        SiGlobal.siui.colors["TEXT_C"] = Color.transparency(SiGlobal.siui.colors["TEXT_A"], 0.75)
        SiGlobal.siui.colors["TEXT_D"] = Color.transparency(SiGlobal.siui.colors["TEXT_A"], 0.6)
        SiGlobal.siui.colors["TEXT_E"] = Color.transparency(SiGlobal.siui.colors["TEXT_A"], 0.5)

        SiGlobal.siui.colors["SWITCH_DEACTIVATE"] = "#bec1c7"
        SiGlobal.siui.colors["SWITCH_ACTIVATE"] = "#F3F3F3"

        SiGlobal.siui.colors["BUTTON_HOVER"] = Color.transparency(SiGlobal.siui.colors["THEME"], 0.0625)
        SiGlobal.siui.colors["BUTTON_FLASH"] = Color.transparency(SiGlobal.siui.colors["THEME"], 0.43)

        SiGlobal.siui.colors["SIMPLE_BUTTON_BG"] = Color.transparency(SiGlobal.siui.colors["THEME"], 0.6)

        SiGlobal.siui.colors["TOGGLE_BUTTON_OFF_BG"] = Color.transparency(SiGlobal.siui.colors["THEME"], 0)
        SiGlobal.siui.colors["TOGGLE_BUTTON_ON_BG"] = Color.transparency(SiGlobal.siui.colors["THEME"], 0.1)

    SiGlobal.siui.reloadAllWindowsStyleSheet()


# 加载主题颜色
load_colors(is_dark=False)


class SingleSettingOption(SiDenseVContainer):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.setSpacing(2)

        self.title = SiLabel(self)
        self.title.setFont(SiGlobal.siui.fonts["S_BOLD"])
        self.title.setAutoAdjustSize(True)

        self.description = SiLabel(self)
        self.description.setFont(SiGlobal.siui.fonts["S_NORMAL"])
        self.description.setAutoAdjustSize(True)

        self.addWidget(self.title)
        self.addWidget(self.description)
        self.addPlaceholder(4)

    def setTitle(self, title: str, description: str):
        self.title.setText(title)
        self.description.setText(description)

    def reloadStyleSheet(self):
        super().reloadStyleSheet()

        self.title.setStyleSheet("color: {}".format(SiGlobal.siui.colors["TEXT_B"]))
        self.description.setStyleSheet("color: {}".format(SiGlobal.siui.colors["TEXT_D"]))


class SingleTODOOption(SiDenseHContainer):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.setShrinking(True)

        self.check_box = SiCheckBox(self)
        self.check_box.resize(12, 12)
        self.check_box.setText(" ")

        self.text_label = SiLabel(self)
        self.text_label.resize(500 - 48 - 48 - 32, 32)
        self.text_label.setTextFormat(Qt.PlainText)
        self.text_label.setWordWrap(True)
        self.text_label.setAutoAdjustSize(True)
        self.text_label.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.text_label.setFixedStyleSheet("padding-top: 2px; padding-bottom: 2px")

        self.delete_button = SiSimpleButton(self)
        self.delete_button.resize(32, 32)
        self.delete_button.setHint("删除已完成任务")
        self.delete_button.hide()
        self.delete_menu = QMenu(self)
        self.delete_menu.setFont(SiGlobal.siui.fonts["S_NORMAL"])
        self.delete_menu.addAction("删除任务及完成记录")
        self.delete_button.clicked.connect(self.confirmDelete)

        self.addWidget(self.check_box)
        self.addWidget(self.text_label)
        self.addWidget(self.delete_button, "right")

        self.move = self.moveTo

        # 初始化时自动载入样式表
        self.reloadStyleSheet()

    def reloadStyleSheet(self):
        super().reloadStyleSheet()

        self.text_label.setStyleSheet("color: {}".format(SiGlobal.siui.colors["TEXT_B"]))

        colors = SiGlobal.siui.colors
        self.delete_button.attachment().load(SiGlobal.siui.icons["fi-rr-trash"])
        self.delete_menu.setStyleSheet(f"""
            QMenu {{ background: {colors['BACKGROUND_COLOR']}; color: {colors['TEXT_B']};
                     border: 1px solid {colors['BORDER_COLOR']}; padding: 4px; }}
            QMenu::item {{ padding: 7px 14px; border-radius: 4px; }}
            QMenu::item:selected {{ background: {colors['TOGGLE_BUTTON_ON_BG']}; }}
        """)

    def confirmDelete(self):
        self.delete_menu.popup(self.delete_button.mapToGlobal(QPoint(0, self.delete_button.height())))

    def sync(self):
        checked = bool(self.task.completed_at)
        self.delete_button.setVisible(checked)
        with QSignalBlocker(self.check_box):
            self.check_box.setChecked(checked)
        font = self.text_label.font()
        font.setStrikeOut(checked)
        self.text_label.setFont(font)

    def setText(self, text: str):
        self.text_label.setText(text)

    def adjustSize(self):
        self.setFixedHeight(max(32, self.text_label.height()))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.text_label.setFixedWidth(max(1, event.size().width() - 48 - self.delete_button.width() - 8))
        self.text_label.adjustSize()
        self.adjustSize()


class AppHeaderPanel(SiLabel):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.background_label = SiLabel(self)
        self.background_label.setFixedStyleSheet("border-radius: 8px")

        self.container_h = SiDenseHContainer(self)
        self.container_h.setAlignCenter(True)
        self.container_h.setFixedHeight(48)
        self.container_h.setSpacing(0)

        self.icon = SiSvgLabel(self)
        self.icon.resize(32, 32)
        self.icon.setSvgSize(16, 16)

        self.unfold_button = SiToggleButton(self)
        self.unfold_button.setFixedHeight(32)
        self.unfold_button.attachment().setText("0个待办事项")
        self.unfold_button.setChecked(True)

        self.overview_button = SiToggleButton(self)
        self.overview_button.resize(32, 32)
        self.overview_button.setHint("任务总览")
        self.overview_button.setChecked(False)

        self.settings_button = SiToggleButton(self)
        self.settings_button.resize(32, 32)
        self.settings_button.setHint("设置")
        self.settings_button.setChecked(False)

        self.add_todo_button = SiToggleButton(self)
        self.add_todo_button.resize(32, 32)
        self.add_todo_button.setHint("添加新待办")
        self.add_todo_button.setChecked(False)

        self.container_h.addPlaceholder(16)
        self.container_h.addWidget(self.icon)
        self.container_h.addPlaceholder(4)
        self.container_h.addWidget(self.unfold_button)

        self.minimize_button = SiSimpleButton(self)
        self.minimize_button.resize(32, 32)
        self.minimize_button.setHint("最小化到系统托盘")
        self.close_button = SiSimpleButton(self)
        self.close_button.resize(32, 32)
        self.close_button.setHint("退出 My-TODOs")
        for button in (self.close_button, self.minimize_button, self.settings_button,
                       self.add_todo_button, self.overview_button):
            self.container_h.addPlaceholder(8, "right")
            self.container_h.addWidget(button, "right")

        # 按钮加入全局变量
        SiGlobal.todo_list.todo_list_unfold_button = self.unfold_button
        SiGlobal.todo_list.add_todo_unfold_button = self.add_todo_button
        SiGlobal.todo_list.settings_unfold_button = self.settings_button

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.background_label.resize(event.size().width(), 48)
        self.container_h.resize(event.size().width(), 48)

    def reloadStyleSheet(self):
        super().reloadStyleSheet()
        # 按钮颜色
        self.overview_button.setStateColor(SiGlobal.siui.colors["TOGGLE_BUTTON_OFF_BG"],
                                           SiGlobal.siui.colors["TOGGLE_BUTTON_ON_BG"])
        self.overview_button.attachment().load(SiGlobal.siui.icons["fi-rr-home"])
        self.unfold_button.setStateColor(SiGlobal.siui.colors["TOGGLE_BUTTON_OFF_BG"],
                                         SiGlobal.siui.colors["TOGGLE_BUTTON_ON_BG"])
        self.settings_button.setStateColor(SiGlobal.siui.colors["TOGGLE_BUTTON_OFF_BG"],
                                           SiGlobal.siui.colors["TOGGLE_BUTTON_ON_BG"])
        self.add_todo_button.setStateColor(SiGlobal.siui.colors["TOGGLE_BUTTON_OFF_BG"],
                                           SiGlobal.siui.colors["TOGGLE_BUTTON_ON_BG"])

        self.minimize_button.attachment().load(SiGlobal.siui.icons["fi-rr-minus"])
        self.close_button.attachment().load(SiGlobal.siui.icons["fi-rr-cross"])
        # svg 图标
        self.settings_button.attachment().load(SiGlobal.siui.icons["fi-rr-menu-burger"])
        self.add_todo_button.attachment().load(SiGlobal.siui.icons["fi-rr-apps-add"])
        self.icon.load('<?xml version="1.0" encoding="UTF-8"?><svg xmlns="http://www.w3.org/2000/svg" id="Layer_1" '
                       'data-name="Layer 1" viewBox="0 0 24 24" width="512" height="512"><path d="M0,8v-1C0,4.243,'
                       '2.243,2,5,2h1V1c0-.552,.447-1,1-1s1,.448,1,1v1h8V1c0-.552,.447-1,1-1s1,.448,1,1v1h1c2.757,0,'
                       '5,2.243,5,5v1H0Zm24,2v9c0,2.757-2.243,5-5,5H5c-2.757,0-5-2.243-5-5V10H24Zm-6.168,'
                       '3.152c-.384-.397-1.016-.409-1.414-.026l-4.754,4.582c-.376,.376-1.007,'
                       '.404-1.439-.026l-2.278-2.117c-.403-.375-1.035-.354-1.413,.052-.376,.404-.353,1.037,.052,'
                       '1.413l2.252,2.092c.566,.567,1.32,.879,2.121,.879s1.556-.312,2.108-.866l4.74-4.568c.397-.383,'
                       '.409-1.017,.025-1.414Z" fill="{}" /></svg>'.format(SiGlobal.siui.colors["SVG_A"]).encode())

        self.background_label.setStyleSheet("""background-color: {}; border: 1px solid {}""".format(
            SiGlobal.siui.colors["BACKGROUND_COLOR"], SiGlobal.siui.colors["BORDER_COLOR"]))
        self.unfold_button.setStyleSheet("color: {}".format(SiGlobal.siui.colors["TEXT_B"]))


class TODOListPanel(ThemedOptionCardPlane):
    todoAmountChanged = pyqtSignal(int)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.setTitle("全部待办")
        self.setUseSignals(True)

        self.no_todo_label = SiLabel(self)
        self.no_todo_label.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.no_todo_label.setAutoAdjustSize(True)
        self.no_todo_label.setText("当前没有待办哦")
        self.no_todo_label.setAlignment(Qt.AlignCenter)
        self.no_todo_label.hide()

        self.body().setUseMoveTo(False)
        self.body().setShrinking(True)
        self.body().setAdjustWidgetsSize(True)

        self.footer().setFixedHeight(64)
        self.footer().setSpacing(8)
        self.footer().setAlignCenter(True)

        self.complete_all_button = SiSimpleButton(self)
        self.complete_all_button.resize(32, 32)
        self.complete_all_button.setHint("全部完成")
        self.complete_all_button.clicked.connect(self._onCompleteAllButtonClicked)

        self.footer().addWidget(self.complete_all_button, "right")

        self.store = SiGlobal.todo_list.todos_parser
        self.today = date.today().isoformat()

    def updateTODOAmount(self):
        rows = self.body().widgets_top
        pending = sum(not row.task.completed_at for row in rows)
        self.todoAmountChanged.emit(pending)
        self.setTitle(f"全部待办    ·    今日完成 {len(rows) - pending} 项")
        self.no_todo_label.setVisible(not rows)

    def reloadStyleSheet(self):
        self.setThemeColor(SiGlobal.siui.colors["PANEL_THEME"])
        super().reloadStyleSheet()

        self.no_todo_label.setStyleSheet("color: {}".format(SiGlobal.siui.colors["TEXT_E"]))
        self.complete_all_button.attachment().load(SiGlobal.siui.icons["fi-rr-list-check"])

    def _onCompleteAllButtonClicked(self):
        self.setCompleted(list(self.body().widgets_top), True)

    def setCompleted(self, rows, checked):
        self.refreshDay()
        current = [row for row in rows if row.task.day in (None, self.today)]
        try:
            self.store.set_completed([row.task for row in current], checked)
        except OSError as error:
            QMessageBox.warning(self, "未能保存任务", str(error))
        for row in current:
            row.sync()
        self.updateTODOAmount()

    def deleteCompleted(self, row):
        self.refreshDay()
        if row not in self.body().widgets_top or not row.task.completed_at:
            return
        try:
            self.store.delete_completed(row.task)
        except OSError as error:
            QMessageBox.warning(self, "未能删除任务", str(error))
            return
        self.removeRow(row)
        self.adjustSize()
        self.updateTODOAmount()

    def removeRow(self, row):
        self.body().removeWidget(row)
        row.hide()
        row.deleteLater()

    def addRow(self, task):
        row = SingleTODOOption(self)
        row.task = task
        self.body().addWidget(row)
        row.setText(task.text)
        row.sync()
        row.check_box.toggled.connect(lambda checked: self.setCompleted([row], checked))
        row.delete_menu.triggered.connect(lambda action: self.deleteCompleted(row))
        row.show()
        row.adjustSize()

    def adjustSize(self):
        self.body().adjustSize()
        super().adjustSize()

    def refreshDay(self):
        today = date.today().isoformat()
        if today == self.today:
            return
        self.today = today
        for row in list(self.body().widgets_top):
            if row.task.day and row.task.day != today:
                self.removeRow(row)
        if SiGlobal.todo_list.todo_list_unfold_button.isChecked():
            self.adjustSize()
        self.updateTODOAmount()

    def showEvent(self, a0):
        super().showEvent(a0)
        self.updateTODOAmount()
        self.setForceUseAnimations(True)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.no_todo_label.resize(event.size().width(), 150)


class AddNewTODOPanel(ThemedOptionCardPlane):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.setTitle("添加新待办")
        self.setUseSignals(True)

        self.confirm_button = SiSimpleButton(self)
        self.confirm_button.resize(32, 32)
        self.confirm_button.setHint("确认并添加")

        self.cancel_button = SiSimpleButton(self)
        self.cancel_button.resize(32, 32)
        self.cancel_button.setHint("取消")

        self.header().addWidget(self.cancel_button, "right")
        self.header().addWidget(self.confirm_button, "right")

        self.instruction = SiLabel(self)
        self.instruction.setFont(SiGlobal.siui.fonts["S_BOLD"])
        self.instruction.setText("请输入待办内容")

        self.text_edit = QTextEdit(self)
        self.text_edit.setFixedHeight(70)
        self.text_edit.setFont(SiGlobal.siui.fonts["S_NORMAL"])
        self.text_edit.lineWrapMode()

        self.body().setAdjustWidgetsSize(True)
        self.body().setSpacing(4)
        self.body().addWidget(self.instruction)
        self.body().addWidget(self.text_edit)

    def adjustSize(self):
        self.resize(self.width(), 200)

    def reloadStyleSheet(self):
        self.setThemeColor(SiGlobal.siui.colors["PANEL_THEME"])
        super().reloadStyleSheet()

        self.confirm_button.attachment().load(SiGlobal.siui.icons["fi-rr-check"])
        self.cancel_button.attachment().load(SiGlobal.siui.icons["fi-rr-cross"])
        self.instruction.setStyleSheet("color: {}".format(SiGlobal.siui.colors["TEXT_B"]))
        self.text_edit.setStyleSheet(
            """
            border: 1px solid {};
            background-color: {};
            border-radius: 4px;
            padding-left: 8px; padding-right: 8px;
            color: {}
            """.format(SiGlobal.siui.colors["BORDER_COLOR"],
                       SiGlobal.siui.colors["BACKGROUND_DARK_COLOR"],
                       SiGlobal.siui.colors["TEXT_B"])
        )

    def showEvent(self, a0):
        super().showEvent(a0)
        self.setForceUseAnimations(True)


class SettingsPanel(ThemedOptionCardPlane):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.setTitle("设置")
        self.setUseSignals(True)

        # 启用深色模式
        self.use_dark_mode = SingleSettingOption(self)
        self.use_dark_mode.setTitle("深色模式", "在深色主题的计算机上提供更佳的视觉效果")

        self.button_use_dark_mode = SiSwitch(self)
        self.button_use_dark_mode.setFixedHeight(32)
        self.button_use_dark_mode.toggled.connect(load_colors)
        self.button_use_dark_mode.toggled.connect(
            lambda b: SiGlobal.todo_list.settings_parser.modify("USE_DARK_MODE", b))
        self.button_use_dark_mode.setChecked(SiGlobal.todo_list.settings_parser.options["USE_DARK_MODE"])

        self.use_dark_mode.addWidget(self.button_use_dark_mode)
        self.use_dark_mode.addPlaceholder(16)

        # 锁定位置
        self.fix_position = SingleSettingOption(self)
        self.fix_position.setTitle("锁定位置", "阻止拖动窗口以保持位置不变")

        self.button_fix_position = SiSwitch(self)
        self.button_fix_position.setFixedHeight(32)
        self.button_fix_position.toggled.connect(lock_position)
        self.button_fix_position.toggled.connect(
            lambda b: SiGlobal.todo_list.settings_parser.modify("FIXED_POSITION", b))
        self.button_fix_position.setChecked(SiGlobal.todo_list.settings_parser.options["FIXED_POSITION"])

        self.fix_position.addWidget(self.button_fix_position)
        self.fix_position.addPlaceholder(16)

        # 第三方资源
        self.third_party_res = SingleSettingOption(self)
        self.third_party_res.setTitle("第三方资源", "本项目使用了 FlatIcon 提供的图标")

        self.button_to_flaticon = SiSimpleButton(self)
        self.button_to_flaticon.setFixedHeight(32)
        self.button_to_flaticon.attachment().setText("前往 FlatIcon")
        self.button_to_flaticon.clicked.connect(lambda: os.system("start https://flaticon.com/"))
        self.button_to_flaticon.adjustSize()

        self.third_party_res.addWidget(self.button_to_flaticon)
        self.third_party_res.addPlaceholder(16)

        # 许可
        self.license = SingleSettingOption(self)
        self.license.setTitle("开源许可证", "本项目采用 GNU General Public License v3.0")

        self.button_license = SiSimpleButton(self)
        self.button_license.setFixedHeight(32)
        self.button_license.attachment().setText("在 Github 上查看")
        self.button_license.clicked.connect(
            lambda: os.system("start https://github.com/ChinaIceF/My-TODOs/blob/main/LICENSE"))
        self.button_license.adjustSize()

        self.license.addWidget(self.button_license)
        self.license.addPlaceholder(16)

        # 关于
        self.about = SingleSettingOption(self)
        self.about.setTitle("关于此软件", "制作者 霏泠Ice 保留所有权利")

        about_button_set = SiDenseHContainer(self)
        about_button_set.setFixedHeight(32)

        self.button_github = SiSimpleButton(self)
        self.button_github.setFixedHeight(32)
        self.button_github.attachment().setText("Github 主页")
        self.button_github.clicked.connect(lambda: os.system("start https://github.com/ChinaIceF"))
        self.button_github.adjustSize()

        self.button_bilibili = SiSimpleButton(self)
        self.button_bilibili.setFixedHeight(32)
        self.button_bilibili.attachment().setText("哔哩哔哩 主页")
        self.button_bilibili.clicked.connect(lambda: os.system("start https://space.bilibili.com/390832893"))
        self.button_bilibili.adjustSize()

        about_button_set.addWidget(self.button_github)
        about_button_set.addWidget(self.button_bilibili)

        self.about.addWidget(about_button_set)
        self.about.addPlaceholder(16)

        # 赞助
        self.donation = SingleSettingOption(self)
        self.donation.setTitle("赞助作者", "为爱发电，您的支持是我最大的动力")

        self.button_donation = SiSimpleButton(self)
        self.button_donation.setFixedHeight(32)
        self.button_donation.attachment().setText("在 Github 上扫码赞助")
        self.button_donation.clicked.connect(lambda: os.system("start https://github.com/ChinaIceF/My-TODOs?tab=readme-ov-file#%E8%B5%9E%E5%8A%A9"))
        self.button_donation.adjustSize()

        self.donation.addWidget(self.button_donation)
        self.donation.addPlaceholder(16)

        # SiliconUI
        self.silicon_ui = SiDenseVContainer(self)
        self.silicon_ui.setAlignCenter(True)

        self.button_silicon_ui = SiSimpleButton(self)
        self.button_silicon_ui.attachment().setFont(SiGlobal.siui.fonts["S_NORMAL"])
        self.button_silicon_ui.attachment().setText("基于 PyQt-SiliconUI 编写")
        self.button_silicon_ui.adjustSize()
        self.button_silicon_ui.clicked.connect(lambda: os.system("start https://github.com/ChinaIceF/PyQt-SiliconUI"))

        self.silicon_ui.addWidget(self.button_silicon_ui)

        # 添加到body
        self.body().setAdjustWidgetsSize(True)
        self.body().addWidget(self.use_dark_mode)
        self.body().addWidget(self.fix_position)
        self.body().addWidget(self.third_party_res)
        self.body().addWidget(self.license)
        self.body().addWidget(self.about)
        self.body().addWidget(self.donation)
        self.body().addWidget(self.silicon_ui)
        self.body().addPlaceholder(16)

    def reloadStyleSheet(self):
        self.setThemeColor(SiGlobal.siui.colors["PANEL_THEME"])
        super().reloadStyleSheet()

        self.button_to_flaticon.setColor(SiGlobal.siui.colors["SIMPLE_BUTTON_BG"])
        self.button_license.setColor(SiGlobal.siui.colors["SIMPLE_BUTTON_BG"])
        self.button_github.setColor(SiGlobal.siui.colors["SIMPLE_BUTTON_BG"])
        self.button_bilibili.setColor(SiGlobal.siui.colors["SIMPLE_BUTTON_BG"])
        self.button_donation.setColor(SiGlobal.siui.colors["SIMPLE_BUTTON_BG"])
        self.button_silicon_ui.attachment().setStyleSheet("color: {}".format(SiGlobal.siui.colors["TEXT_E"]))

    def showEvent(self, a0):
        super().showEvent(a0)
        self.setForceUseAnimations(True)


class TODOApplication(QMainWindow):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # 窗口周围留白，供阴影使用
        self.padding = 48
        self.anchor = QPoint(self.x(), self.y())
        self.fixed_position = QPoint(SiGlobal.todo_list.settings_parser.options["FIXED_POSITION_X"],
                                     SiGlobal.todo_list.settings_parser.options["FIXED_POSITION_Y"])

        self.setWindowTitle("My-TODOs")
        # Keep the taskbar as a fallback only when there is no system tray.
        window_type = Qt.Tool if QSystemTrayIcon.isSystemTrayAvailable() else Qt.Window
        self.setWindowFlags(Qt.FramelessWindowHint | window_type)
        self.setAttribute(Qt.WA_TranslucentBackground)  # 设置窗口背景透明

        # 初始化全局变量
        SiGlobal.todo_list.todo_list_unfold_state = True
        SiGlobal.todo_list.add_todo_unfold_state = False

        # 初始化工具提示窗口
        SiGlobal.siui.windows["TOOL_TIP"] = ToolTipWindow()
        SiGlobal.siui.windows["TOOL_TIP"].show()
        SiGlobal.siui.windows["TOOL_TIP"].hide_()
        SiGlobal.siui.windows["MAIN_WINDOW"] = self

        # 创建移动动画
        self.move_animation = SiExpAnimation(self)
        self.move_animation.setFactor(1 / 4)
        self.move_animation.setBias(1)
        self.move_animation.setCurrent([self.x(), self.y()])
        self.move_animation.ticked.connect(self._onMoveAnimationTicked)

        # 创建垂直容器
        self.container_v = SiDenseVContainer(self)
        self.container_v.setFixedWidth(500)
        self.container_v.setSpacing(0)
        self.container_v.setShrinking(True)
        self.container_v.setAlignCenter(True)

        # 构建界面
        # 头
        self.header_panel = AppHeaderPanel(self)
        self.header_panel.setFixedWidth(500 - 2 * self.padding)
        self.header_panel.setFixedHeight(48 + 12)

        # 设置面板
        self.settings_panel = SettingsPanel(self)
        self.settings_panel.setFixedWidth(500 - 2 * self.padding)
        self.settings_panel.adjustSize()

        self.settings_panel_placeholder = SiLabel(self)
        self.settings_panel_placeholder.setFixedHeight(12)
        self._onSettingsButtonToggled(False)

        # 添加新待办面板
        self.add_todo_panel = AddNewTODOPanel(self)
        self.add_todo_panel.setFixedWidth(500 - 2 * self.padding)
        self.add_todo_panel.adjustSize()

        self.add_todo_panel_placeholder = SiLabel(self)
        self.add_todo_panel_placeholder.setFixedHeight(12)
        self._onAddTODOButtonToggled(False)

        self.overview = Overview(self)
        self.overview.setFixedWidth(500 - 2 * self.padding)
        self.overview.resize(self.overview.width(), 0)

        # 全部待办面板
        self.todo_list_panel = TODOListPanel(self)
        self.todo_list_panel.setFixedWidth(500 - 2 * self.padding)

        self.todo_list_panel_placeholder = SiLabel(self)
        self.todo_list_panel_placeholder.setFixedHeight(12)
        self._onShowTODOButtonToggled(True)

        # <- 添加到垂直容器
        self.container_v.addWidget(self.header_panel)
        self.container_v.addWidget(self.settings_panel)
        self.container_v.addWidget(self.settings_panel_placeholder)
        self.container_v.addWidget(self.add_todo_panel)
        self.container_v.addWidget(self.add_todo_panel_placeholder)
        self.container_v.addWidget(self.overview)
        self.container_v.addWidget(self.todo_list_panel)
        self.container_v.addWidget(self.todo_list_panel_placeholder)

        # 绑定界面信号
        self.header_panel.unfold_button.toggled.connect(self._onShowTODOButtonToggled)
        self.header_panel.add_todo_button.toggled.connect(self._onAddTODOButtonToggled)
        self.header_panel.settings_button.toggled.connect(self._onSettingsButtonToggled)

        self.settings_panel.resized.connect(self._onTODOWindowResized)
        self.add_todo_panel.resized.connect(self._onTODOWindowResized)
        self.todo_list_panel.resized.connect(self._onTODOWindowResized)

        self.add_todo_panel.confirm_button.clicked.connect(self._onAddTODOConfirmButtonClicked)
        self.add_todo_panel.cancel_button.clicked.connect(self._onAddTODOCancelButtonClicked)

        self.todo_list_panel.todoAmountChanged.connect(self._onTODOAmountChanged)

        shadow = QGraphicsDropShadowEffect()
        shadow.setColor(QColor(0, 0, 0, 80))
        shadow.setOffset(0, 0)
        shadow.setBlurRadius(48)
        self.setGraphicsEffect(shadow)

        self.resize(500, 800)
        self.move(self.fixed_position.x(), self.fixed_position.y())
        SiGlobal.siui.reloadAllWindowsStyleSheet()

        panel = self.todo_list_panel
        for task in panel.store.active(panel.today):
            panel.addRow(task)
        panel.adjustSize()
        panel.updateTODOAmount()

        self.overview.resized.connect(self._onTODOWindowResized)
        self.overview.setForceUseAnimations(True)
        self.header_panel.overview_button.toggled.connect(self.showOverview)
        self.header_panel.close_button.clicked.connect(self.close)
        self.header_panel.minimize_button.clicked.connect(self.minimizeWindow)
        self.initTray()
        self.day_timer = QTimer(self)
        self.day_timer.timeout.connect(self.checkDay)
        self.day_timer.start(1000)

    def initTray(self):
        icon = QIcon()
        renderer = self.header_panel.icon.svg_widget.renderer()
        for size in (16, 20, 24, 32, 48, 64):
            pixmap = QPixmap(size, size)
            pixmap.fill(Qt.transparent)
            painter = QPainter(pixmap)
            renderer.render(painter)
            painter.end()
            icon.addPixmap(pixmap)
        self.setWindowIcon(icon)
        self.tray = QSystemTrayIcon(icon, self)
        self.tray.setToolTip("My-TODOs")
        self.tray_menu = QMenu(self)
        self.tray_menu.addAction("显示主窗口", self.restoreWindow)
        self.tray_menu.addAction("隐藏到托盘", self.minimizeWindow)
        self.tray_menu.addSeparator()
        self.tray_menu.addAction("退出 My-TODOs", self.close)
        self.tray.setContextMenu(self.tray_menu)
        self.tray.activated.connect(self.trayActivated)

    def trayActivated(self, reason):
        if reason in (QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick):
            self.restoreWindow()

    def restoreWindow(self):
        self.checkDay()
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def minimizeWindow(self):
        if self.tray.isVisible() and QSystemTrayIcon.isSystemTrayAvailable():
            SiGlobal.siui.windows["TOOL_TIP"].hide_()
            self.hide()
        else:
            self.showMinimized()

    def checkDay(self):
        panel = self.todo_list_panel
        previous = panel.today
        panel.refreshDay()
        if previous != panel.today and self.header_panel.overview_button.isChecked():
            self.overview.refresh(panel.today, panel.store.todos)

    def showOverview(self, checked):
        panel = self.todo_list_panel
        if checked:
            self.header_panel.unfold_button.setChecked(False)
            panel.refreshDay()
            self.overview.refresh(panel.today, panel.store.todos)
        else:
            self.overview.resize(self.overview.width(), 0)
            if not self.header_panel.unfold_button.isChecked():
                self.header_panel.unfold_button.setChecked(True)

    def adjustSize(self):
        h = (self.header_panel.height() + 12 +
             self.settings_panel.height() + 12 +
             self.add_todo_panel.height() + 12 +
             self.overview.height() + self.todo_list_panel.height() +
             2 * self.padding)
        self.resize(self.width(), h)
        self.container_v.adjustSize()

    def resizeEvent(self, a0):
        super().resizeEvent(a0)
        self.container_v.move(0, self.padding)

    def showEvent(self, a0):
        super().showEvent(a0)

    def _onTODOWindowResized(self, size):
        w, h = size
        self.adjustSize()

    def _onShowTODOButtonToggled(self, state):
        if state is True:
            self.header_panel.overview_button.setChecked(False)
            self.todo_list_panel_placeholder.setFixedHeight(12)
            self.todo_list_panel.adjustSize()
        else:
            self.todo_list_panel_placeholder.setFixedHeight(0)
            self.todo_list_panel.resize(self.todo_list_panel.width(), 0)

    def _onAddTODOButtonToggled(self, state):
        if state is True:
            self.add_todo_panel_placeholder.setFixedHeight(12)
            self.add_todo_panel.adjustSize()
        else:
            self.add_todo_panel_placeholder.setFixedHeight(0)
            self.add_todo_panel.resize(self.add_todo_panel.width(), 0)

    def _onSettingsButtonToggled(self, state):
        if state is True:
            self.settings_panel_placeholder.setFixedHeight(12)
            self.settings_panel.adjustSize()
        else:
            self.settings_panel_placeholder.setFixedHeight(0)
            self.settings_panel.resize(self.settings_panel.width(), 0)

    def _onTODOAmountChanged(self, amount):
        self.header_panel.unfold_button.attachment().setText(f"待办 {amount} 项")
        self.header_panel.unfold_button.adjustSize()

    def _onAddTODOConfirmButtonClicked(self):
        text = self.add_todo_panel.text_edit.toPlainText().rstrip("\n")
        if text.strip():
            panel = self.todo_list_panel
            panel.refreshDay()
            try:
                task = panel.store.add(text)
            except OSError as error:
                QMessageBox.warning(self, "未能保存任务", str(error))
                return
            panel.addRow(task)
            self.header_panel.unfold_button.setChecked(True)
            panel.adjustSize()
            panel.updateTODOAmount()
        self._onAddTODOCancelButtonClicked()

    def _onAddTODOCancelButtonClicked(self):
        self.add_todo_panel.text_edit.setText("")
        self.header_panel.add_todo_button.setChecked(False)

    def moveTo(self, x, y):
        self.move_animation.setTarget([x, y])
        self.move_animation.try_to_start()

    def moveEvent(self, a0):
        super().moveEvent(a0)
        x, y = a0.pos().x(), a0.pos().y()
        self.move_animation.setCurrent([x, y])

    def _onMoveAnimationTicked(self, pos):
        self.move(int(pos[0]), int(pos[1]))
        if SiGlobal.todo_list.position_locked is False:
            self.fixed_position = self.pos()

    def mousePressEvent(self, event):
        super().mousePressEvent(event)
        if event.button() == Qt.LeftButton:
            self.anchor = event.pos()
            event.accept()

    def mouseMoveEvent(self, event):
        super().mouseMoveEvent(event)
        if not (event.buttons() & Qt.LeftButton):
            return

        new_pos = event.pos() - self.anchor + self.frameGeometry().topLeft()
        x, y = new_pos.x(), new_pos.y()

        self.moveTo(x, y)

    def mouseReleaseEvent(self, a0):
        if SiGlobal.todo_list.position_locked is True:
            self.moveTo(self.fixed_position.x(), self.fixed_position.y())

    def closeEvent(self, a0):
        self.tray.hide()
        super().closeEvent(a0)

        # 写入设置到 options.ini
        SiGlobal.todo_list.settings_parser.modify("FIXED_POSITION_X", self.fixed_position.x())
        SiGlobal.todo_list.settings_parser.modify("FIXED_POSITION_Y", self.fixed_position.y())
        SiGlobal.todo_list.settings_parser.write()

        SiGlobal.siui.windows["TOOL_TIP"].close()
        QCoreApplication.quit()
