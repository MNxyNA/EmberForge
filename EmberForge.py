"""
╔══════════════════════════════════════════════════════════════════════╗
║   EMBER FORGE  v5.0  //  Glass Edition                              ║
║   Minecraft Server Management Console                                ║
║   Объединение ServerManager v4.0 + Glassmorphic Dashboard Demo      ║
╚══════════════════════════════════════════════════════════════════════╝

Зависимости:
    pip install PyQt6 psutil
"""

import sys
import os
import re
import json
import time
import queue
import shutil
import zipfile
import threading
import subprocess
import tempfile
from datetime import datetime
from collections import deque

import psutil

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QSplitter, QLabel, QPushButton, QLineEdit, QTextEdit, QScrollArea,
    QFrame, QGridLayout, QSizePolicy, QFileDialog, QMessageBox,
    QInputDialog, QTabWidget, QStackedWidget, QComboBox, QCheckBox,
    QScrollBar, QDialog, QProgressBar, QToolTip, QCompleter,
    QListWidget, QListWidgetItem, QAbstractItemView, QGraphicsOpacityEffect,
    QGraphicsDropShadowEffect
)
from PyQt6.QtCore import (
    Qt, QTimer, QPropertyAnimation, QEasingCurve, QRect, QRectF,
    QSize, QPoint, pyqtSignal, QThread, QObject, QEvent,
    QRunnable, QThreadPool, pyqtSlot, QVariantAnimation, pyqtProperty
)
from PyQt6.QtGui import (
    QColor, QPainter, QPen, QBrush, QFont, QFontMetrics,
    QPainterPath, QLinearGradient, QGradient, QPalette, QIcon,
    QKeySequence, QShortcut, QTextCharFormat, QTextCursor,
    QSyntaxHighlighter, QTextDocument
)

# ══════════════════════════════════════════════════════════════════════
#  ВЕРСИЯ
# ══════════════════════════════════════════════════════════════════════
APP_VERSION = "5.0"
APP_NAME    = "EMBER FORGE"

TAB_LABELS = [
    ("⬛", "Консоль"),
    ("👥", "Игроки"),
    ("🗄",  "Бэкапы"),
    ("⚙️",  "Конфиг"),
]

# ══════════════════════════════════════════════════════════════════════
#  ЦВЕТОВАЯ СХЕМА — EMBER GLASS PALETTE (объединение обоих проектов)
# ══════════════════════════════════════════════════════════════════════
# Основные фоны — тёмные, с тёплым угольным оттенком из v4.0
BG_ROOT    = "#0c0a09"
BG_CARD    = "#161210"
BG_PANEL   = "#1c1714"
BG_INPUT   = "#0e0b09"
BG_TAB_ON  = "#2e1d14"
BG_HEADER  = "#130e0b"
BG_ROW     = "#141008"
BG_ROW_ALT = "#1a1410"
BG_GLASS   = "#1a1614"   # glassmorphic card bg

# Акценты — янтарный огонь + неоновые
C_AMBER    = "#ff9d3d"
C_AMBER2   = "#cf7a2c"
C_GREEN    = "#a0d840"
C_RED      = "#e84040"
C_YELLOW   = "#e8c840"
C_PURPLE   = "#c080e8"
C_ORANGE   = "#ff6a1f"
C_TEAL     = "#40c8a0"
C_WHITE    = "#fff3e8"
C_TEXT     = "#cabbae"
C_MID      = "#8a7263"
C_DIM      = "#3a2c22"

BORDER     = "#241a14"
BORDER2    = "#3d2c21"
BORDER_ACT = "#a85f25"
BORDER_HOT = "#ff9d3d"

# ══════════════════════════════════════════════════════════════════════
#  HELPER ФУНКЦИИ
# ══════════════════════════════════════════════════════════════════════
def rgba(hex_color: str, alpha: int) -> str:
    """HEX → rgba() строка для полупрозрачных фонов."""
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{alpha})"


def add_glow(widget, color: str, blur: int = 22, alpha: int = 120, y_offset: int = 0):
    """Добавляет неоновое свечение на виджет."""
    effect = QGraphicsDropShadowEffect(widget)
    c = QColor(color)
    c.setAlpha(alpha)
    effect.setColor(c)
    effect.setOffset(0, y_offset)
    effect.setBlurRadius(blur)
    widget.setGraphicsEffect(effect)
    return effect


# ══════════════════════════════════════════════════════════════════════
#  GLOBAL QSS
# ══════════════════════════════════════════════════════════════════════
MAIN_QSS = f"""
QWidget {{
    background-color: {BG_ROOT};
    color: {C_TEXT};
    font-family: "Cascadia Code", "Consolas", "Courier New", monospace;
    font-size: 13px;
}}
QMainWindow {{ background-color: {BG_ROOT}; }}

/* ─── Scrollbars ─── */
QScrollBar:vertical {{
    background: {BG_INPUT}; width: 6px; border: none;
}}
QScrollBar::handle:vertical {{
    background: {rgba(C_AMBER, 100)}; border-radius: 3px; min-height: 20px;
}}
QScrollBar::handle:vertical:hover {{ background: {C_AMBER2}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: none; }}
QScrollBar:horizontal {{ background: {BG_INPUT}; height: 6px; border: none; }}
QScrollBar::handle:horizontal {{
    background: {rgba(C_AMBER, 100)}; border-radius: 3px; min-width: 20px;
}}
QScrollBar::handle:horizontal:hover {{ background: {C_AMBER2}; }}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0; }}

/* ─── QLineEdit ─── */
QLineEdit {{
    background: {BG_INPUT}; color: {C_TEXT};
    border: 1px solid {BORDER2}; border-radius: 6px; padding: 5px 10px;
    selection-background-color: {C_AMBER2};
}}
QLineEdit:focus {{ border: 1px solid {C_AMBER}; }}

/* ─── QTextEdit ─── */
QTextEdit {{
    background: {BG_INPUT}; color: {C_TEXT}; border: none; border-radius: 0;
    selection-background-color: {BG_TAB_ON};
}}

/* ─── Glass Card frame ─── */
QFrame#glassCard {{
    background: {rgba(BG_GLASS, 220)};
    border: 1px solid {BORDER2};
    border-radius: 14px;
}}
QFrame#card {{
    background: {BG_CARD}; border: 1px solid {BORDER2}; border-radius: 8px;
}}
QLabel {{ color: {C_TEXT}; background: transparent; }}

/* ─── QPushButton ─── */
QPushButton {{
    background: {BG_PANEL}; color: {C_TEXT};
    border: 1px solid {BORDER2}; border-radius: 6px;
    padding: 5px 12px; font-weight: bold;
}}
QPushButton:hover {{
    background: {BG_TAB_ON}; border-color: {BORDER_HOT}; color: {C_WHITE};
}}
QPushButton:pressed {{ background: {BG_INPUT}; }}
QPushButton:disabled {{ color: {C_DIM}; border-color: {BORDER}; }}

QPushButton#start_btn {{
    background: #1a2200; color: {C_GREEN}; border: 1px solid #4a6a00;
    font-size: 15px; padding: 10px;
}}
QPushButton#start_btn:hover {{ background: #283000; border-color: {C_GREEN}; }}
QPushButton#stop_btn {{
    background: #1a0606; color: {C_RED}; border: 1px solid #4a1010;
    font-size: 15px; padding: 10px;
}}
QPushButton#stop_btn:hover {{ background: #2a0808; border-color: {C_RED}; }}

QPushButton#amber_btn {{ color: {C_AMBER}; border-color: {BORDER_ACT}; }}
QPushButton#amber_btn:hover {{ background: {BG_TAB_ON}; border-color: {C_AMBER}; }}
QPushButton#green_btn {{ color: {C_GREEN}; border-color: #3a5000; }}
QPushButton#green_btn:hover {{ background: #1a2200; border-color: {C_GREEN}; }}
QPushButton#red_btn {{ color: {C_RED}; border-color: #4a1010; }}
QPushButton#red_btn:hover {{ background: #200808; border-color: {C_RED}; }}
QPushButton#yellow_btn {{ color: {C_YELLOW}; border-color: {BORDER2}; }}
QPushButton#yellow_btn:hover {{ background: {BG_TAB_ON}; border-color: {C_YELLOW}; }}

/* ─── QSplitter ─── */
QSplitter::handle {{ background: {BORDER2}; width: 1px; }}
QSplitter::handle:hover {{ background: {C_AMBER2}; }}

/* ─── QScrollArea ─── */
QScrollArea {{ border: none; background: transparent; }}
QScrollArea > QWidget > QWidget {{ background: transparent; }}

/* ─── QCheckBox ─── */
QCheckBox {{ color: {C_TEXT}; spacing: 8px; }}
QCheckBox::indicator {{
    width: 16px; height: 16px; border: 1px solid {BORDER2};
    border-radius: 3px; background: {BG_INPUT};
}}
QCheckBox::indicator:checked {{ background: {C_GREEN}; border-color: {C_GREEN}; }}
QCheckBox::indicator:hover {{ border-color: {C_AMBER}; }}

/* ─── QComboBox ─── */
QComboBox {{
    background: {BG_INPUT}; color: {C_TEXT};
    border: 1px solid {BORDER2}; border-radius: 6px; padding: 4px 8px;
}}
QComboBox:hover {{ border-color: {C_AMBER}; }}
QComboBox::drop-down {{ border: none; width: 20px; }}
QComboBox QAbstractItemView {{
    background: {BG_PANEL}; color: {C_TEXT};
    selection-background-color: {BG_TAB_ON}; border: 1px solid {BORDER2};
}}

/* ─── ToolTip ─── */
QToolTip {{
    background: {BG_PANEL}; color: {C_TEXT};
    border: 1px solid {BORDER2}; padding: 4px 8px; font-size: 11px;
}}

/* ─── QListWidget ─── */
QListWidget {{
    background: {BG_INPUT}; color: {C_TEXT};
    border: 1px solid {BORDER2}; border-radius: 6px;
}}
QListWidget::item:hover {{ background: {BG_TAB_ON}; }}
QListWidget::item:selected {{ background: {BG_TAB_ON}; color: {C_AMBER}; }}
"""

# ══════════════════════════════════════════════════════════════════════
#  MINECRAFT COMMAND TREE
# ══════════════════════════════════════════════════════════════════════
MC_COMMANDS = [
    "advancement", "attribute", "ban", "ban-ip", "banlist", "bossbar",
    "clear", "clone", "damage", "data", "datapack", "debug",
    "defaultgamemode", "deop", "difficulty", "effect", "enchant",
    "execute", "experience", "fill", "fillbiome", "forceload", "function",
    "gamemode", "gamerule", "give", "help", "item", "jfr", "kick", "kill",
    "list", "locate", "loot", "me", "msg", "op", "pardon", "pardon-ip",
    "particle", "perf", "place", "playsound", "publish", "random",
    "recipe", "reload", "return", "ride", "rotate", "save-all",
    "save-off", "save-on", "say", "schedule", "scoreboard", "seed",
    "setblock", "setidletimeout", "setworldspawn", "spawnpoint",
    "spectate", "spreadplayers", "stop", "stopsound", "summon", "tag",
    "team", "teammsg", "teleport", "tell", "tellraw", "tick", "time",
    "title", "tm", "tp", "transfer", "trigger", "w", "weather",
    "whitelist", "worldborder", "xp",
]

SUBCOMMANDS = {
    "gamerule": [
        "announceAdvancements", "commandBlockOutput", "disableElytraMovementCheck",
        "doDaylightCycle", "doEntityDrops", "doFireTick", "doImmediateRespawn",
        "doMobLoot", "doMobSpawning", "doTileDrops", "doWeatherCycle",
        "drowningDamage", "fallDamage", "fireDamage", "keepInventory",
        "mobGriefing", "naturalRegeneration", "pvp", "randomTickSpeed",
        "sendCommandFeedback", "showDeathMessages", "spawnRadius",
    ],
    "difficulty": ["peaceful", "easy", "normal", "hard"],
    "gamemode": ["survival", "creative", "adventure", "spectator"],
    "defaultgamemode": ["survival", "creative", "adventure", "spectator"],
    "weather": ["clear", "rain", "thunder"],
    "time": ["set", "add", "query", "day", "night", "noon", "midnight"],
    "whitelist": ["on", "off", "list", "add", "remove", "reload"],
    "save-all": ["flush"],
    "datapack": ["enable", "disable", "list"],
    "scoreboard": ["objectives", "players"],
    "bossbar": ["add", "get", "list", "remove", "set"],
    "team": ["add", "empty", "join", "leave", "list", "modify", "remove"],
    "worldborder": ["add", "center", "damage", "get", "set", "warning"],
    "execute": ["align", "anchored", "as", "at", "facing", "if", "in", "on",
                "positioned", "rotated", "run", "store", "summon", "unless"],
    "advancement": ["grant", "revoke"],
    "effect": ["clear", "give"],
    "locate": ["biome", "poi", "structure"],
    "recipe": ["give", "take"],
    "title": ["actionbar", "clear", "fadein", "fadeout", "reset", "subtitle", "times", "title"],
    "tag": ["add", "list", "remove"],
}

NUMERIC_GAMERULES = {
    "maxcommandchainlength", "maxentitycramming", "playerssleepingpercentage",
    "randomtickspeed", "spawnradius", "snowaccumulationheight",
}

# ══════════════════════════════════════════════════════════════════════
#  GLASSMORPHIC CARD (из demo)
# ══════════════════════════════════════════════════════════════════════
class GlassCard(QFrame):
    """Стеклянная карточка с неоновым свечением."""
    def __init__(self, glow_color: str = None, radius: int = 14, parent=None):
        super().__init__(parent)
        self.setObjectName("glassCard")
        self._radius = radius
        self.setStyleSheet(f"""
            QFrame#glassCard {{
                background: {rgba(BG_GLASS, 218)};
                border: 1px solid {BORDER2};
                border-radius: {radius}px;
            }}
        """)
        if glow_color:
            add_glow(self, glow_color, blur=18, alpha=60, y_offset=2)


# ══════════════════════════════════════════════════════════════════════
#  CIRCULAR PROGRESS (из demo)
# ══════════════════════════════════════════════════════════════════════
class CircularProgress(QWidget):
    """Анимированное кольцо прогресса с цифрой в центре."""
    def __init__(self, color: str, suffix: str = "%", max_value: float = 100.0, parent=None):
        super().__init__(parent)
        self._color = color
        self._suffix = suffix
        self._max = max_value
        self._value = 0.0
        self._anim_value = 0.0
        self.setMinimumSize(96, 96)

        self._anim = QPropertyAnimation(self, b"animValue", self)
        self._anim.setDuration(400)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)

    def getAnimValue(self):
        return self._anim_value

    def setAnimValue(self, v):
        self._anim_value = v
        self.update()

    animValue = pyqtProperty(float, fget=getAnimValue, fset=setAnimValue)

    def set_value(self, value: float):
        self._value = max(0.0, min(value, self._max))
        self._anim.stop()
        self._anim.setStartValue(self._anim_value)
        self._anim.setEndValue(self._value)
        self._anim.start()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)

        side = min(self.width(), self.height()) - 12
        rect = QRectF((self.width() - side) / 2, (self.height() - side) / 2, side, side)

        # Фоновое кольцо
        pen_bg = QPen(QColor(BORDER2))
        pen_bg.setWidth(8)
        pen_bg.setCapStyle(Qt.PenCapStyle.RoundCap)
        p.setPen(pen_bg)
        p.drawArc(rect, 0, 360 * 16)

        # Кольцо значения
        ratio = self._anim_value / self._max if self._max else 0
        pen = QPen(QColor(self._color))
        pen.setWidth(8)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        p.setPen(pen)
        p.drawArc(rect, 90 * 16, int(-360 * ratio * 16))

        # Цифра в центре
        p.setPen(QColor(C_WHITE))
        p.setFont(QFont("Cascadia Code", 15, QFont.Weight.Bold))
        p.drawText(rect, Qt.AlignmentFlag.AlignCenter,
                   f"{int(round(self._anim_value))}{self._suffix}")
        p.end()


# ══════════════════════════════════════════════════════════════════════
#  SPARKLINE WIDGET (улучшенный, из обоих проектов)
# ══════════════════════════════════════════════════════════════════════
class SparklineWidget(QWidget):
    """Мини-график с градиентной заливкой и точкой последнего значения."""
    def __init__(self, parent=None, color=C_AMBER, maxval=100.0, maxlen=60):
        super().__init__(parent)
        self._color = QColor(color)
        self._maxval = maxval
        self._data = deque([0.0] * maxlen, maxlen=maxlen)
        self.setMinimumHeight(32)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

    def push(self, value):
        self._data.append(value)
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        data = list(self._data)
        n = len(data)
        if n < 2:
            return
        mx = max(self._maxval, max(data) or 1)
        step = w / (n - 1)

        def pt(i, v):
            return QPoint(int(i * step), int(h - 2 - (v / mx) * (h - 6)))

        # Заливка
        fill_c = QColor(self._color)
        fill_c.setAlpha(45)
        path = QPainterPath()
        path.moveTo(0, h)
        for i, v in enumerate(data):
            pp = pt(i, v)
            path.lineTo(pp.x(), pp.y())
        path.lineTo(w, h)
        path.closeSubpath()

        grad = QLinearGradient(0, 0, 0, h)
        grad.setColorAt(0.0, QColor(self._color.red(), self._color.green(), self._color.blue(), 90))
        grad.setColorAt(1.0, QColor(self._color.red(), self._color.green(), self._color.blue(), 0))
        p.fillPath(path, grad)

        # Линия
        line_path = QPainterPath()
        line_path.moveTo(pt(0, data[0]).x(), pt(0, data[0]).y())
        for i, v in enumerate(data[1:], 1):
            pp = pt(i, v)
            line_path.lineTo(pp.x(), pp.y())
        p.setPen(QPen(self._color, 1.5))
        p.drawPath(line_path)

        # Точка последнего значения
        last = pt(n - 1, data[-1])
        p.setBrush(QBrush(self._color))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(last, 3, 3)
        p.end()


# ══════════════════════════════════════════════════════════════════════
#  GLASS RESOURCE CARD (кольцо + спарклайн + заголовок)
# ══════════════════════════════════════════════════════════════════════
class ResourceCard(GlassCard):
    """Карточка CPU/RAM: кольцо прогресса + спарклайн."""
    def __init__(self, title: str, color: str, suffix: str = "%", parent=None):
        super().__init__(parent=parent)
        self._color = color
        lay = QHBoxLayout(self)
        lay.setContentsMargins(16, 14, 16, 14)
        lay.setSpacing(14)

        self.ring = CircularProgress(color, suffix=suffix)
        lay.addWidget(self.ring)

        right = QVBoxLayout()
        right.setSpacing(6)
        cap = QLabel(title)
        cap.setStyleSheet(f"color: {C_MID}; font-size: 10px; font-weight: 700; letter-spacing: 1.5px;")
        right.addWidget(cap)

        self.spark = SparklineWidget(color=color)
        right.addWidget(self.spark, 1)
        lay.addLayout(right, 1)

    def update_value(self, value: float):
        self.ring.set_value(value)
        self.spark.push(value)


# ══════════════════════════════════════════════════════════════════════
#  STAT CARD с flash-анимацией и progress-баром (из v4.0)
# ══════════════════════════════════════════════════════════════════════
class StatCard(GlassCard):
    """Маленькая карточка статистики: значение + прогресс-бар + flash при обновлении."""
    clicked = pyqtSignal()

    def __init__(self, title, value, color, parent=None, sparkline=False):
        super().__init__(parent=parent)
        self._color = color
        self._pct = 0.0
        self._anim_pct = 0.0
        self._target_pct = 0.0
        self._anim_timer = QTimer(self)
        self._anim_timer.timeout.connect(self._tick_anim)
        self._flash_amt = 0.0
        self._flash_timer = QTimer(self)
        self._flash_timer.timeout.connect(self._tick_flash)
        self._last_value = value
        self._flash_enabled = True
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 10)
        layout.setSpacing(3)

        top = QHBoxLayout()
        top.setSpacing(6)
        self._dot_lbl = QLabel("●")
        self._dot_lbl.setStyleSheet(f"color: {color}; font-size: 9px;")
        top.addWidget(self._dot_lbl)
        # Пульсирующая анимация точки
        self._dot_fx = QGraphicsOpacityEffect(self._dot_lbl)
        self._dot_lbl.setGraphicsEffect(self._dot_fx)
        self._dot_pulse = QPropertyAnimation(self._dot_fx, b"opacity", self)
        self._dot_pulse.setDuration(1200)
        self._dot_pulse.setStartValue(1.0)
        self._dot_pulse.setKeyValueAt(0.5, 0.15)
        self._dot_pulse.setEndValue(1.0)
        self._dot_pulse.setEasingCurve(QEasingCurve.Type.InOutSine)
        self._dot_pulse.setLoopCount(-1)
        self._dot_pulse.start()
        self._title_lbl = QLabel(title)
        self._title_lbl.setStyleSheet(f"color: {C_MID}; font-size: 10px; font-weight: 700; letter-spacing: 1px;")
        top.addWidget(self._title_lbl)
        top.addStretch()
        layout.addLayout(top)

        self._value_lbl = QLabel(value)
        self._value_lbl.setStyleSheet(f"color: {C_WHITE}; font-size: 17px; font-weight: bold;")
        layout.addWidget(self._value_lbl)

        if sparkline:
            self.spark = SparklineWidget(color=color)
            layout.addWidget(self.spark)
        else:
            self.spark = None

        self._bar = QProgressBar()
        self._bar.setMaximum(1000)
        self._bar.setValue(0)
        self._bar.setTextVisible(False)
        self._bar.setFixedHeight(3)
        self._bar.setStyleSheet(f"""
            QProgressBar {{ background: {BG_INPUT}; border-radius: 1px; border: none; }}
            QProgressBar::chunk {{ background: {color}; border-radius: 1px; }}
        """)
        layout.addWidget(self._bar)

    def set_flash_enabled(self, enabled):
        self._flash_enabled = enabled

    def set_value(self, text):
        if self._flash_enabled and text != self._last_value:
            self._last_value = text
            self._flash_amt = 1.0
            if not self._flash_timer.isActive():
                self._flash_timer.start(16)
        else:
            self._last_value = text
        self._value_lbl.setText(text)

    def _tick_flash(self):
        self._flash_amt *= 0.88
        if self._flash_amt < 0.01:
            self._flash_amt = 0.0
            self._flash_timer.stop()

    def set_color(self, color):
        self._color = color
        self._bar.setStyleSheet(f"""
            QProgressBar {{ background: {BG_INPUT}; border-radius: 1px; border: none; }}
            QProgressBar::chunk {{ background: {color}; border-radius: 1px; }}
        """)

    def set_pct(self, pct):
        self._target_pct = max(0.0, min(1.0, pct))
        if not self._anim_timer.isActive():
            self._anim_timer.start(16)

    def _tick_anim(self):
        self._anim_pct += (self._target_pct - self._anim_pct) * 0.35
        self._bar.setValue(int(self._anim_pct * 1000))
        if abs(self._anim_pct - self._target_pct) < 0.001:
            self._anim_timer.stop()

    def mousePressEvent(self, event):
        self.clicked.emit()
        super().mousePressEvent(event)


# ══════════════════════════════════════════════════════════════════════
#  STATUS BADGE с пульсирующей точкой (из demo)
# ══════════════════════════════════════════════════════════════════════
class StatusBadge(GlassCard):
    def __init__(self, parent=None):
        super().__init__(glow_color=C_RED, parent=parent)
        self._online = False
        self._build()

    def _build(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 16, 20, 16)
        lay.setSpacing(5)

        cap = QLabel("СТАТУС СЕРВЕРА")
        cap.setStyleSheet(f"color: {C_MID}; font-size: 10px; font-weight: 700; letter-spacing: 1.5px;")
        lay.addWidget(cap)

        row = QHBoxLayout()
        row.setSpacing(10)
        self._dot = QLabel("●")
        self._dot.setStyleSheet(f"color: {C_RED}; font-size: 14px;")
        row.addWidget(self._dot)

        self._text = QLabel("OFFLINE")
        self._text.setStyleSheet(f"color: {C_WHITE}; font-size: 24px; font-weight: 800; letter-spacing: 1px;")
        row.addWidget(self._text)
        row.addStretch()
        lay.addLayout(row)

        self._dot_fx = QGraphicsOpacityEffect(self._dot)
        self._dot.setGraphicsEffect(self._dot_fx)
        self._pulse = QPropertyAnimation(self._dot_fx, b"opacity", self)
        self._pulse.setDuration(1000)
        self._pulse.setStartValue(1.0)
        self._pulse.setKeyValueAt(0.5, 0.25)
        self._pulse.setEndValue(1.0)
        self._pulse.setEasingCurve(QEasingCurve.Type.InOutSine)
        self._pulse.setLoopCount(-1)
        self._pulse.start()  # всегда пульсирует

    def set_online(self, online: bool, booting: bool = False):
        self._online = online
        if booting:
            color = C_YELLOW
            label = "ЗАПУСК..."
        elif online:
            color = C_TEAL
            label = "ONLINE"
        else:
            color = C_RED
            label = "OFFLINE"
        self._dot.setStyleSheet(f"color: {color}; font-size: 14px;")
        self._text.setText(label)
        self.setGraphicsEffect(None)
        add_glow(self, color, blur=22, alpha=80, y_offset=2)
        if online or True:
            self._pulse.start()
        # цвет точки меняется, анимация не останавливается


# ══════════════════════════════════════════════════════════════════════
#  PLAYER ROW с hover-анимацией кнопок (из demo, расширен из v4.0)
# ══════════════════════════════════════════════════════════════════════
class PlayerRow(GlassCard):
    kick_requested = pyqtSignal(str)
    ban_requested  = pyqtSignal(str)
    tp_requested   = pyqtSignal(str)
    op_requested   = pyqtSignal(str)
    msg_requested  = pyqtSignal(str)

    def __init__(self, name: str, playtime: str, parent=None):
        super().__init__(parent=parent)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.setSpacing(12)

        # Аватар — буква имени в кружке
        avatar = QLabel(name[:2].upper())
        avatar.setFixedSize(36, 36)
        avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        avatar.setStyleSheet(f"""
            background: {rgba(C_AMBER, 35)};
            color: {C_AMBER};
            border: 1px solid {rgba(C_AMBER, 80)};
            border-radius: 8px;
            font-weight: 700; font-size: 12px;
        """)
        lay.addWidget(avatar)

        info = QVBoxLayout()
        info.setSpacing(2)
        name_lbl = QLabel(name)
        name_lbl.setStyleSheet(f"color: {C_WHITE}; font-size: 13px; font-weight: 600;")
        info.addWidget(name_lbl)
        time_lbl = QLabel(playtime)
        time_lbl.setStyleSheet(f"color: {C_MID}; font-size: 10px;")
        info.addWidget(time_lbl)
        lay.addLayout(info, 1)

        # Кнопки действий
        self._actions = QWidget()
        act_lay = QHBoxLayout(self._actions)
        act_lay.setContentsMargins(0, 0, 0, 0)
        act_lay.setSpacing(5)

        btns = [
            ("TP",   C_AMBER,  self.tp_requested),
            ("OP",   C_YELLOW, self.op_requested),
            ("MSG",  C_PURPLE, self.msg_requested),
            ("BAN",  C_ORANGE, self.ban_requested),
            ("KICK", C_RED,    self.kick_requested),
        ]
        for label, color, sig in btns:
            b = QPushButton(label)
            b.setFixedSize(48, 26)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setStyleSheet(f"""
                QPushButton {{
                    background: transparent; color: {color};
                    border: 1px solid {rgba(color, 100)};
                    border-radius: 5px; font-size: 10px; font-weight: 700;
                }}
                QPushButton:hover {{ background: {rgba(color, 30)}; border-color: {color}; }}
            """)
            b.clicked.connect(lambda _checked=False, s=sig, n=name: s.emit(n))
            act_lay.addWidget(b)
        lay.addWidget(self._actions)

        self._fx = QGraphicsOpacityEffect(self._actions)
        self._actions.setGraphicsEffect(self._fx)
        self._fx.setOpacity(0.0)

        # Анимация появления кнопок
        self._show_anim = QPropertyAnimation(self._fx, b"opacity", self)
        self._show_anim.setDuration(150)
        self._show_anim.setEasingCurve(QEasingCurve.Type.OutCubic)

    def enterEvent(self, event):
        self._show_anim.setStartValue(self._fx.opacity())
        self._show_anim.setEndValue(1.0)
        self._show_anim.start()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._show_anim.setStartValue(self._fx.opacity())
        self._show_anim.setEndValue(0.0)
        self._show_anim.start()
        super().leaveEvent(event)


# ══════════════════════════════════════════════════════════════════════
#  ANIMATED TOGGLE (из v4.0)
# ══════════════════════════════════════════════════════════════════════
class AnimToggle(QWidget):
    toggled = pyqtSignal(bool)

    def __init__(self, parent=None, checked=False):
        super().__init__(parent)
        self._checked = checked
        self._anim_val = 1.0 if checked else 0.0
        self.setFixedSize(48, 26)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        self._anim = QVariantAnimation(self)
        self._anim.setDuration(180)
        self._anim.setEasingCurve(QEasingCurve.Type.InOutCubic)
        self._anim.valueChanged.connect(self._on_anim)

    def _on_anim(self, val):
        self._anim_val = val
        self.update()

    def isChecked(self):
        return self._checked

    def setChecked(self, val):
        if val == self._checked:
            return
        self._checked = val
        self._anim.setStartValue(self._anim_val)
        self._anim.setEndValue(1.0 if val else 0.0)
        self._anim.start()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.setChecked(not self._checked)
            self.toggled.emit(self._checked)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        t = self._anim_val
        w, h = self.width(), self.height()
        r = h / 2

        if t < 0.5:
            track_c = QColor("#1c1c1c")
            border_c = QColor("#3a3a3a")
        else:
            green = QColor(C_GREEN)
            dark  = QColor("#1c1c1c")
            tr = int(dark.red()   + (green.red()   - dark.red())   * (t - 0.5) * 2)
            tg = int(dark.green() + (green.green() - dark.green()) * (t - 0.5) * 2)
            tb = int(dark.blue()  + (green.blue()  - dark.blue())  * (t - 0.5) * 2)
            track_c  = QColor(tr, tg, tb)
            border_c = green

        path = QPainterPath()
        path.addRoundedRect(1, 1, w - 2, h - 2, r - 1, r - 1)
        p.fillPath(path, QBrush(track_c))
        p.setPen(QPen(border_c, 1))
        p.drawPath(path)

        kr = r - 3
        kx = 4 + kr + t * (w - 8 - kr * 2)
        ky = h / 2
        knob_c = QColor(C_WHITE) if t >= 0.5 else QColor("#6a6a6a")
        p.setPen(QPen(knob_c, 1))
        p.setBrush(QBrush(knob_c))
        p.drawEllipse(QPoint(int(kx), int(ky)), int(kr), int(kr))
        p.end()


# ══════════════════════════════════════════════════════════════════════
#  GLOW BUTTON с тенью и squish (из v4.0)
# ══════════════════════════════════════════════════════════════════════
class GlowButton(QPushButton):
    def __init__(self, text, color, bg_color, parent=None):
        super().__init__(text, parent)
        self._color = color
        self._bg = bg_color
        self._glow = 0.0
        self._glow_target = 0.0
        self._glow_timer = QTimer(self)
        self._glow_timer.timeout.connect(self._tick_glow)
        self.setMinimumHeight(50)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        self._shadow = QGraphicsDropShadowEffect(self)
        self._shadow.setColor(QColor(self._color))
        self._shadow.setOffset(0, 0)
        self._shadow.setBlurRadius(0)
        self.setGraphicsEffect(self._shadow)
        self._apply_style()

    def _apply_style(self, pressed=False):
        bg = self._bg if not pressed else self._blend(self._bg, "#000000", 0.3)
        self.setStyleSheet(f"""
            QPushButton {{
                background: {bg};
                color: {self._color};
                border: 1px solid {self._blend(self._color, "#000000", 0.3)};
                border-radius: 8px;
                font-size: 14px; font-weight: bold; letter-spacing: 1px;
            }}
            QPushButton:hover {{
                background: {self._blend(bg, self._color, 0.08)};
                border-color: {self._color};
            }}
            QPushButton:pressed {{ background: {self._blend(bg, "#000000", 0.3)}; }}
            QPushButton:disabled {{ color: {C_DIM}; border-color: {BORDER}; }}
        """)
        self._shadow.setBlurRadius(6 + self._glow * 28)
        sc = QColor(self._color)
        sc.setAlpha(int(40 + self._glow * 160))
        self._shadow.setColor(sc)

    @staticmethod
    def _blend(c1, c2, t):
        c1 = c1.lstrip("#"); c2 = c2.lstrip("#")
        r = int(int(c1[0:2],16)*(1-t)+int(c2[0:2],16)*t)
        g = int(int(c1[2:4],16)*(1-t)+int(c2[2:4],16)*t)
        b = int(int(c1[4:6],16)*(1-t)+int(c2[4:6],16)*t)
        return f"#{max(0,min(255,r)):02x}{max(0,min(255,g)):02x}{max(0,min(255,b)):02x}"

    def enterEvent(self, event):
        self._glow_target = 1.0
        if not self._glow_timer.isActive():
            self._glow_timer.start(16)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._glow_target = 0.0
        if not self._glow_timer.isActive():
            self._glow_timer.start(16)
        super().leaveEvent(event)

    def _tick_glow(self):
        self._glow += (self._glow_target - self._glow) * 0.25
        self._apply_style()
        if abs(self._glow - self._glow_target) < 0.01:
            self._glow = self._glow_target
            self._glow_timer.stop()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._play_squish()
        super().mousePressEvent(event)

    def _play_squish(self):
        geo = self.geometry()
        shrunk = QRect(geo.x() + 2, geo.y() + 2, geo.width() - 4, geo.height() - 4)
        anim = QPropertyAnimation(self, b"geometry", self)
        anim.setDuration(110)
        anim.setStartValue(shrunk)
        anim.setEndValue(geo)
        anim.setEasingCurve(QEasingCurve.Type.OutBack)
        anim.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)
        self._squish_anim = anim


# ══════════════════════════════════════════════════════════════════════
#  TOAST NOTIFICATION (из v4.0)
# ══════════════════════════════════════════════════════════════════════
class ToastNotification(QLabel):
    def __init__(self, parent, message, color, duration=2000):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QLabel {{
                background: {rgba(BG_GLASS, 240)};
                color: {color};
                border: 1px solid {rgba(color, 180)};
                border-left: 3px solid {color};
                border-radius: 8px;
                padding: 6px 16px;
                font-size: 12px;
            }}
        """)
        self.setText(f"  {message}")
        self.adjustSize()
        self.setFixedHeight(36)

        pw = parent.width()
        ph = parent.height()
        w = max(200, self.width() + 32)
        self.setFixedWidth(w)
        self.move(pw + 10, ph - 54)
        self.show()
        self.raise_()

        add_glow(self, color, blur=14, alpha=80)

        self._anim = QPropertyAnimation(self, b"pos")
        self._anim.setDuration(260)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.setStartValue(QPoint(pw + 10, ph - 54))
        self._anim.setEndValue(QPoint(pw - w - 12, ph - 54))
        self._anim.start()

        QTimer.singleShot(duration, self._fade_out)

    def _fade_out(self):
        try:
            pw = self.parent().width()
            anim = QPropertyAnimation(self, b"pos")
            anim.setDuration(200)
            anim.setEasingCurve(QEasingCurve.Type.InCubic)
            anim.setStartValue(self.pos())
            anim.setEndValue(QPoint(pw + 10, self.pos().y()))
            anim.finished.connect(self.deleteLater)
            anim.start()
            self._fade_anim = anim
        except Exception:
            self.deleteLater()


# ══════════════════════════════════════════════════════════════════════
#  ВСПОМОГАТЕЛЬНЫЕ UI-КОМПОНЕНТЫ
# ══════════════════════════════════════════════════════════════════════
class SectionHeader(QLabel):
    def __init__(self, text, parent=None):
        super().__init__(text.upper(), parent)
        self.setStyleSheet(f"""
            color: {C_AMBER2};
            font-size: 9px; font-weight: bold; letter-spacing: 2px;
            padding: 6px 8px 2px 8px;
        """)


class Divider(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.Shape.HLine)
        self.setFixedHeight(1)
        self.setStyleSheet(f"background: {BORDER2}; border: none;")


class CardFrame(QFrame):
    """Карточка-контейнер с заголовком."""
    def __init__(self, title="", title_color=None, parent=None):
        super().__init__(parent)
        if title_color is None:
            title_color = C_AMBER
        self.setObjectName("card")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        if title:
            header = QWidget()
            header.setStyleSheet(f"background: {BG_PANEL}; border-radius: 7px 7px 0 0;")
            hl = QHBoxLayout(header)
            hl.setContentsMargins(14, 7, 14, 7)
            accent = QFrame()
            accent.setFixedWidth(3)
            accent.setStyleSheet(f"background: {title_color}; border-radius: 1px;")
            hl.addWidget(accent)
            lbl = QLabel(title)
            lbl.setStyleSheet(f"color: {title_color}; font-size: 10px; font-weight: bold; letter-spacing: 1.5px; margin-left: 7px;")
            hl.addWidget(lbl)
            hl.addStretch()
            layout.addWidget(header)
            layout.addWidget(Divider())

        self.body = QWidget()
        self.body.setStyleSheet("background: transparent;")
        self._body_layout = QVBoxLayout(self.body)
        self._body_layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.body)
        self.setStyleSheet(f"""
            QFrame#card {{
                background: {BG_CARD};
                border: 1px solid {BORDER2};
                border-radius: 8px;
            }}
        """)

    def inner(self):
        return self._body_layout


class TabButton(QPushButton):
    def __init__(self, icon, text, index, parent=None):
        super().__init__(f"{icon}  {text}", parent)
        self._index = index
        self._active = False
        self.setFixedHeight(42)
        self.setCheckable(False)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._apply_style()

    def set_active(self, active):
        self._active = active
        self._apply_style()
        if active and self.isVisible():
            self._play_slide()

    def _play_slide(self):
        anim = QPropertyAnimation(self, b"geometry", self)
        geo = self.geometry()
        start = QRect(geo.x() - 5, geo.y(), geo.width(), geo.height())
        anim.setDuration(150)
        anim.setStartValue(start)
        anim.setEndValue(geo)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)
        self._slide_anim = anim

    def _apply_style(self):
        if self._active:
            self.setStyleSheet(f"""
                QPushButton {{
                    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                        stop:0 {BG_TAB_ON}, stop:1 {BG_PANEL});
                    color: {C_AMBER};
                    border: none; border-left: 3px solid {C_AMBER}; border-radius: 0;
                    text-align: left; padding-left: 14px;
                    font-size: 13px; font-weight: bold;
                }}
            """)
        else:
            self.setStyleSheet(f"""
                QPushButton {{
                    background: transparent; color: {C_MID};
                    border: none; border-left: 3px solid transparent; border-radius: 0;
                    text-align: left; padding-left: 14px; font-size: 13px;
                }}
                QPushButton:hover {{
                    background: {BG_PANEL}; color: {C_TEXT};
                    border-left-color: {C_AMBER2};
                }}
            """)


# ══════════════════════════════════════════════════════════════════════
#  ГЛАВНОЕ ОКНО ПРИЛОЖЕНИЯ
# ══════════════════════════════════════════════════════════════════════
class EmberForgeApp(QMainWindow):
    log_signal       = pyqtSignal(str, str)
    status_signal    = pyqtSignal(str)
    players_signal   = pyqtSignal(list)
    resources_signal = pyqtSignal(float, float, float, float, float, float)

    def __init__(self):
        super().__init__()

        # ── Конфиг по умолчанию ──────────────────────────────────
        self._server_dir  = r"C:\Server"
        self._server_bat  = r"C:\Server\run.bat"
        self._log_file    = r"C:\Server\logs\latest.log"
        self._server_port = "25565"
        self._server_ip   = "127.0.0.1"
        self._java_args   = "-Xmx4G -Xms1G"
        self._auto_restart = True
        self._auto_save    = True

        # ── Состояние ────────────────────────────────────────────
        self.server_running = False
        self.is_booting     = False
        self.cmd_process    = None
        self.java_pid       = None
        self.uptime_seconds = 0
        self.crash_count    = 0
        self.last_log_size  = 0
        self.online_players = []
        self.crash_log      = []
        self.tps_current    = 20.0
        self._log_line_count = 0
        self._last_log_line  = ""

        # ── История команд ───────────────────────────────────────
        self.cmd_history     = []
        self.cmd_history_idx = -1
        self._history_draft  = ""

        # ── Tab-complete ──────────────────────────────────────────
        self._tab_active   = False
        self._tab_matches  = []
        self._tab_idx      = -1
        self._tab_had_slash = False
        self._tab_tokens   = []
        self._tab_word_idx = 0

        # ── Планировщик ──────────────────────────────────────────
        self.scheduled_tasks = []
        self._sched_next_id  = 1

        # ── Игроки ───────────────────────────────────────────────
        self.player_join_times = {}
        self.banned_players    = []
        self.ban_info          = {}
        self._stdin_lock = threading.Lock()

        # ── Данные для карточек ───────────────────────────────────
        self._props_path   = ""
        self._props_parsed = []
        self._config_path = os.path.join(os.path.expanduser("~"), ".ember_forge_v50.json")
        self._log_queue  = queue.Queue()
        self._stop_event = threading.Event()
        self._log_filter = "all"
        self._log_autoscroll = True
        self._backup_sort = "date"
        self._player_sort_key = "online"

        self._load_config()

        try:
            if os.path.isfile(self._log_file):
                self.last_log_size = os.path.getsize(self._log_file)
        except Exception:
            pass

        self._build_window()
        self._connect_signals()
        self._start_timers()

        # Fade-in при запуске
        self.setWindowOpacity(0.0)
        self._fadein_step = 0
        self._fadein_timer = QTimer(self)
        self._fadein_timer.timeout.connect(self._fade_in_step)
        self._fadein_timer.start(14)

    def _fade_in_step(self):
        self._fadein_step += 1
        t = self._fadein_step / 22
        alpha = 1.0 - (1.0 - t) ** 3
        self.setWindowOpacity(min(1.0, alpha))
        if self._fadein_step >= 22:
            self._fadein_timer.stop()

    # ──────────────────────────────────────────────────────────────────
    #  ПОСТРОЕНИЕ ОКНА
    # ──────────────────────────────────────────────────────────────────
    def _build_window(self):
        self.setWindowTitle(f"{APP_NAME} — Minecraft Server Manager  v{APP_VERSION}")
        self.resize(1340, 860)
        self.setMinimumSize(1020, 700)
        self.setStyleSheet(MAIN_QSS)

        central = QWidget()
        self.setCentralWidget(central)
        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        root_layout.addWidget(self._build_header())
        root_layout.addWidget(Divider())

        main = QSplitter(Qt.Orientation.Horizontal)
        main.setHandleWidth(1)
        main.addWidget(self._build_nav())
        self._content_stack = QStackedWidget()
        main.addWidget(self._content_stack)
        main.setSizes([192, 1148])
        main.setStretchFactor(1, 1)
        root_layout.addWidget(main, 1)

        root_layout.addWidget(Divider())
        root_layout.addWidget(self._build_statusbar())

        self._build_tab_console()
        self._build_tab_players()
        self._build_tab_backups()
        self._build_tab_config()

        self._switch_tab(0)

    # ──────────────────────────────────────────────────────────────────
    #  HEADER
    # ──────────────────────────────────────────────────────────────────
    def _build_header(self):
        header = QWidget()
        header.setFixedHeight(54)
        header.setStyleSheet(f"""
            background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                stop:0 {BG_HEADER}, stop:0.4 #180f0c, stop:1 {BG_HEADER});
        """)
        lay = QHBoxLayout(header)
        lay.setContentsMargins(18, 0, 18, 0)
        lay.setSpacing(12)

        accent = QFrame()
        accent.setFixedWidth(4)
        accent.setFixedHeight(28)
        accent.setStyleSheet(
            f"background: qlineargradient(x1:0,y1:0,x2:0,y2:1,"
            f" stop:0 {C_ORANGE}, stop:1 {C_AMBER2}); border-radius: 2px;"
        )
        lay.addWidget(accent)

        title = QLabel(f"🔥  {APP_NAME}")
        title.setStyleSheet(f"color: {C_AMBER}; font-size: 19px; font-weight: bold; letter-spacing: 3px;")
        lay.addWidget(title)

        ver = QLabel(f"v{APP_VERSION}")
        ver.setStyleSheet(f"color: {C_MID}; font-size: 10px; padding-top: 5px;")
        lay.addWidget(ver)

        lay.addStretch()

        # Обёртка нужна, чтобы свечение (add_glow) и пульсация прозрачности
        # не делили один и тот же QGraphicsEffect виджета (Qt разрешает
        # только один эффект на виджет — второй setGraphicsEffect() удаляет
        # первый, отсюда и "wrapped C/C++ object ... has been deleted").
        self._badge_container = QWidget()
        badge_lay = QHBoxLayout(self._badge_container)
        badge_lay.setContentsMargins(0, 0, 0, 0)

        # Контейнер-пилюля для бейджа
        badge_pill = QWidget()
        badge_pill.setStyleSheet(f"""
            background: #2a0a0a;
            border: 1px solid {rgba(C_RED, 120)};
            border-radius: 6px;
        """)
        pill_lay = QHBoxLayout(badge_pill)
        pill_lay.setContentsMargins(10, 4, 14, 4)
        pill_lay.setSpacing(7)

        self._badge_dot = QLabel("●")
        self._badge_dot.setStyleSheet(f"color: {C_RED}; font-size: 10px; background: transparent; border: none;")
        pill_lay.addWidget(self._badge_dot)

        self._header_badge = QLabel("OFFLINE")
        self._header_badge.setStyleSheet(f"""
            color: {C_RED}; font-size: 11px; font-weight: bold;
            letter-spacing: 1px; background: transparent; border: none;
        """)
        pill_lay.addWidget(self._header_badge)

        badge_lay.addWidget(badge_pill)
        lay.addWidget(self._badge_container)

        # Пульсация только для точки
        self._badge_dot_fx = QGraphicsOpacityEffect(self._badge_dot)
        self._badge_dot.setGraphicsEffect(self._badge_dot_fx)
        self._badge_effect = QGraphicsOpacityEffect(self._badge_dot)  # compat ref
        self._badge_pulse = QPropertyAnimation(self._badge_dot_fx, b"opacity", self)
        self._badge_pulse.setDuration(1100)
        self._badge_pulse.setStartValue(1.0)
        self._badge_pulse.setKeyValueAt(0.5, 0.1)
        self._badge_pulse.setEndValue(1.0)
        self._badge_pulse.setEasingCurve(QEasingCurve.Type.InOutSine)
        self._badge_pulse.setLoopCount(-1)
        self._badge_pulse.start()  # всегда пульсирует

        return header

    # ──────────────────────────────────────────────────────────────────
    #  LEFT NAV
    # ──────────────────────────────────────────────────────────────────
    def _build_nav(self):
        nav = QWidget()
        nav.setFixedWidth(190)
        nav.setStyleSheet(f"background: {BG_PANEL};")
        layout = QVBoxLayout(nav)
        layout.setContentsMargins(0, 10, 0, 10)
        layout.setSpacing(0)

        brand = QLabel(f"  🔥  EMBER FORGE")
        brand.setStyleSheet(f"color: {C_AMBER2}; font-size: 9px; font-weight: bold; letter-spacing: 1.5px; padding: 4px 0 12px 14px;")
        layout.addWidget(brand)
        layout.addWidget(Divider())
        layout.addSpacing(6)

        self._tab_btns = []
        for i, (icon, name) in enumerate(TAB_LABELS):
            btn = TabButton(icon, name, i)
            btn.clicked.connect(lambda _, idx=i: self._switch_tab(idx))
            layout.addWidget(btn)
            self._tab_btns.append(btn)

        layout.addStretch()
        layout.addWidget(Divider())
        layout.addSpacing(6)
        return nav

    # ──────────────────────────────────────────────────────────────────
    #  STATUS BAR
    # ──────────────────────────────────────────────────────────────────
    def _build_statusbar(self):
        bar = QWidget()
        bar.setFixedHeight(26)
        bar.setStyleSheet(f"background: {BG_HEADER};")
        lay = QHBoxLayout(bar)
        lay.setContentsMargins(12, 0, 12, 0)
        lay.setSpacing(12)

        self._status_label = QLabel("")
        self._status_label.setStyleSheet(f"color: {C_MID}; font-size: 11px;")
        lay.addStretch()

        self._clock_label = QLabel("00:00:00")
        self._clock_label.setStyleSheet(f"color: {C_DIM}; font-size: 11px;")
        lay.addWidget(self._clock_label)
        return bar

    # ──────────────────────────────────────────────────────────────────
    #  TAB SWITCHER
    # ──────────────────────────────────────────────────────────────────
    def _switch_tab(self, index):
        self._active_tab = index
        for i, btn in enumerate(self._tab_btns):
            btn.set_active(i == index)
        self._content_stack.setCurrentIndex(index)

        page = self._content_stack.currentWidget()
        effect = QGraphicsOpacityEffect(page)
        page.setGraphicsEffect(effect)
        anim = QPropertyAnimation(effect, b"opacity", page)
        anim.setDuration(200)
        anim.setStartValue(0.0)
        anim.setEndValue(1.0)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim.finished.connect(lambda: page.setGraphicsEffect(None))
        anim.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)
        self._tab_fade_anim = anim

    # ──────────────────────────────────────────────────────────────────
    #  TAB 0: CONSOLE
    # ──────────────────────────────────────────────────────────────────
    def _build_tab_console(self):
        page = QWidget()
        outer = QVBoxLayout(page)
        outer.setContentsMargins(14, 14, 14, 0)
        outer.setSpacing(10)

        # ── Верхняя строка: StatusBadge + ResourceCard CPU + ResourceCard RAM ──
        top_row = QHBoxLayout()
        top_row.setSpacing(12)

        self.status_badge = StatusBadge()
        top_row.addWidget(self.status_badge, 1)

        self.cpu_card = ResourceCard("ЗАГРУЗКА CPU", C_AMBER)
        top_row.addWidget(self.cpu_card, 1)

        self.ram_card = ResourceCard("ИСПОЛЬЗОВАНИЕ RAM", C_TEAL)
        top_row.addWidget(self.ram_card, 1)

        outer.addLayout(top_row)

        # ── Строка мини-статкарточек ──────────────────────────────
        row2 = QHBoxLayout()
        row2.setSpacing(8)
        self._card_status  = StatCard("STATE",    "OFFLINE",   C_RED)
        self._card_uptime  = StatCard("UPTIME",   "00:00:00",  C_WHITE)
        self._card_crashes = StatCard("CRASHES",  "0",         C_YELLOW)
        self._card_players = StatCard("PLAYERS",  "0",         C_GREEN)
        self._card_tps     = StatCard("TPS",      "--",        C_GREEN, sparkline=True)
        self._card_net     = StatCard("PORT",     "25565",     C_PURPLE)
        self._card_crashes.clicked.connect(self._show_crash_log)
        for c in [self._card_uptime, self._card_tps]:
            c.set_flash_enabled(False)
        for c in [self._card_status, self._card_uptime, self._card_crashes,
                  self._card_players, self._card_tps, self._card_net]:
            row2.addWidget(c, 1)
        outer.addLayout(row2)

        # ── START / STOP / KILL ───────────────────────────────────
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)
        self.btn_start = GlowButton("▶  START SERVER", C_GREEN, "#1a2200")
        self.btn_start.setObjectName("start_btn")
        self.btn_start.clicked.connect(self._on_start)
        self.btn_stop = GlowButton("■  STOP SERVER", C_RED, "#1a0606")
        self.btn_stop.setObjectName("stop_btn")
        self.btn_stop.clicked.connect(self._on_stop)

        kill_btn = GlowButton("⛔  KILL", C_RED, "#1a0606")
        kill_btn.setObjectName("kill_btn")
        kill_btn.setFixedWidth(130)
        kill_btn.setMinimumHeight(50)
        kill_btn.setToolTip("Принудительно завершить процесс сервера")
        kill_btn.clicked.connect(self._emergency_kill)

        btn_row.addWidget(self.btn_start, 1)
        btn_row.addWidget(self.btn_stop, 1)
        btn_row.addSpacing(6)
        btn_row.addWidget(kill_btn)
        outer.addLayout(btn_row)

        # ── Нижняя часть: консоль + сайдбар ─────────────────────
        body = QWidget()
        lay = QHBoxLayout(body)
        lay.setContentsMargins(0, 8, 0, 0)
        lay.setSpacing(0)
        outer.addWidget(body, 1)

        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(0)

        # Toolbar с фильтрами
        toolbar = QWidget()
        toolbar.setFixedHeight(42)
        toolbar.setStyleSheet(f"background: {BG_HEADER};")
        tb_lay = QHBoxLayout(toolbar)
        tb_lay.setContentsMargins(10, 0, 10, 0)
        tb_lay.setSpacing(4)

        filter_group = QWidget()
        filter_group.setObjectName("filterGroup")
        filter_group.setStyleSheet(f"""
            QWidget#filterGroup {{
                background: {BG_PANEL};
                border: 1px solid {BORDER};
                border-radius: 8px;
            }}
        """)
        fg_lay = QHBoxLayout(filter_group)
        fg_lay.setContentsMargins(3, 3, 3, 3)
        fg_lay.setSpacing(2)

        self._filter_btns = {}
        for label, key in [("ALL","all"),("SYS","sys"),("CMD","cmd"),("ERR","err"),("WRN","wrn")]:
            btn = QPushButton(label)
            btn.setFixedSize(48, 26)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setCheckable(True)
            btn.setChecked(key == "all")
            is_active = key == "all"
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: {BG_TAB_ON if is_active else 'transparent'};
                    color: {C_AMBER if is_active else C_MID};
                    border: none; border-radius: 5px;
                    font-size: 10px; font-weight: bold;
                }}
                QPushButton:hover {{ background: {BG_TAB_ON}; color: {C_AMBER}; }}
                QPushButton:checked {{ background: {BG_TAB_ON}; color: {C_AMBER}; }}
            """)
            btn.clicked.connect(lambda _, k=key: self._set_log_filter(k))
            fg_lay.addWidget(btn)
            self._filter_btns[key] = btn

        tb_lay.addWidget(filter_group)
        tb_lay.addStretch()

        self._log_count_lbl = QLabel("0 lines")
        self._log_count_lbl.setStyleSheet(f"color: {C_MID}; font-size: 10px; padding: 0 10px;")
        tb_lay.addWidget(self._log_count_lbl)

        clear_btn = QPushButton("  🗑  CLEAR")
        clear_btn.setFixedHeight(28)
        clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        clear_btn.setToolTip("Очистить консоль")
        clear_btn.setStyleSheet(f"""
            QPushButton {{
                background: #2a0808;
                color: {C_RED};
                border: 1.5px solid {C_RED};
                border-radius: 8px;
                font-size: 11px;
                font-weight: bold;
                letter-spacing: 1px;
                padding: 0 12px;
            }}
            QPushButton:hover {{
                background: {C_RED};
                color: #111;
                border-color: {C_RED};
            }}
            QPushButton:pressed {{
                background: #7a0000;
                color: #fff;
            }}
        """)
        clear_btn.clicked.connect(self._clear_log)
        tb_lay.addWidget(clear_btn)

        left_layout.addWidget(toolbar)
        left_layout.addWidget(Divider())

        self._console = QTextEdit()
        self._console.setReadOnly(True)
        self._console.setLineWrapMode(QTextEdit.LineWrapMode.NoWrap)
        self._console.setFont(QFont("Cascadia Code", 12))
        left_layout.addWidget(self._console, 1)

        # Пустой стейт поверх консоли
        self._console_empty = QLabel("🔥  Сервер выключен\nЛоги появятся после запуска")
        self._console_empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._console_empty.setStyleSheet(f"color: {C_MID}; font-size: 13px;")
        self._console_empty.setParent(self._console)
        self._console_empty.resize(320, 60)
        self._console_empty.show()

        # Input bar с pill-стилем
        input_bar = QWidget()
        input_bar.setFixedHeight(50)
        input_bar.setStyleSheet(f"background: {BG_HEADER}; border-top: 1px solid {BORDER2};")
        ib_outer = QHBoxLayout(input_bar)
        ib_outer.setContentsMargins(10, 7, 10, 7)
        ib_outer.setSpacing(8)

        input_pill = QWidget()
        input_pill.setStyleSheet(f"""
            background: {BG_INPUT};
            border: none;
            border-radius: 18px;
        """)
        ib_lay = QHBoxLayout(input_pill)
        ib_lay.setContentsMargins(14, 0, 6, 0)
        ib_lay.setSpacing(6)

        prompt = QLabel(">")
        prompt.setStyleSheet(f"color: {C_AMBER}; font-size: 15px; font-weight: bold;")
        ib_lay.addWidget(prompt)

        self.cmd_entry = QLineEdit()
        self.cmd_entry.setPlaceholderText("Введите команду... (Tab=автодополнение, ↑↓=история)")
        self.cmd_entry.setFrame(False)
        self.cmd_entry.setStyleSheet(f"""
            QLineEdit {{
                background: transparent; color: {C_TEXT}; border: none;
                font-size: 13px; padding: 8px 0;
            }}
        """)
        self.cmd_entry.returnPressed.connect(self._on_cmd_enter)
        self.cmd_entry.installEventFilter(self)
        ib_lay.addWidget(self.cmd_entry, 1)

        ib_outer.addWidget(input_pill, 1)

        send_btn = QPushButton("IGNITE  🔥")
        send_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        send_btn.setFixedWidth(100)
        send_btn.setFixedHeight(34)
        send_btn.setStyleSheet(f"""
            QPushButton {{
                background: {BG_TAB_ON}; color: {C_AMBER};
                border: 1px solid {BORDER_ACT}; border-radius: 8px;
                font-size: 11px; font-weight: bold;
            }}
            QPushButton:hover {{
                background: {C_AMBER}; color: {BG_ROOT}; border-color: {C_AMBER};
            }}
        """)
        send_btn.clicked.connect(self._on_cmd_enter)
        ib_outer.addWidget(send_btn)
        left_layout.addWidget(input_bar)

        lay.addWidget(left, 1)
        lay.addWidget(self._build_console_sidebar())

        self._content_stack.addWidget(page)

    def _position_console_empty(self):
        if hasattr(self, "_console_empty") and self._console.isVisible():
            cw = self._console.width()
            ch = self._console.height()
            lw = self._console_empty.width()
            lh = self._console_empty.height()
            self._console_empty.move((cw - lw) // 2, (ch - lh) // 2)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._position_console_empty()

    def _build_console_sidebar(self):
        side = QWidget()
        side.setFixedWidth(216)
        side.setStyleSheet(f"background: {BG_HEADER};")
        lay = QVBoxLayout(side)
        lay.setContentsMargins(10, 10, 10, 10)
        lay.setSpacing(4)

        lay.addWidget(SectionHeader("РЕСУРСЫ"))

        for lbl_text, attr_val, attr_bar, color in [
            ("CPU", "_sb_cpu", "_sb_cpu_bar", C_AMBER),
            ("RAM", "_sb_ram", "_sb_ram_bar", C_TEAL),
        ]:
            row = QHBoxLayout()
            row.addWidget(QLabel(lbl_text))
            val_lbl = QLabel("--%")
            val_lbl.setStyleSheet(f"color: {color};")
            row.addStretch()
            row.addWidget(val_lbl)
            lay.addLayout(row)
            setattr(self, attr_val, val_lbl)

            bar = QProgressBar()
            bar.setMaximum(100)
            bar.setTextVisible(False)
            bar.setFixedHeight(3)
            bar.setVisible(False)
            bar.setStyleSheet(f"""
                QProgressBar {{ background: {BG_INPUT}; border: none; border-radius: 1px; }}
                QProgressBar::chunk {{ background: {color}; }}
            """)
            setattr(self, attr_bar, bar)

        lay.addWidget(Divider())
        lay.addWidget(SectionHeader("БЫСТРЫЕ КОМАНДЫ"))

        macros = [
            ("save-all",     "💾 Save All",      C_AMBER),
            ("list",         "👥 List Players",  C_GREEN),
            ("time set day", "🌅 Set Day",       C_YELLOW),
            ("weather clear","☀ Clear Weather", C_TEAL),
        ]
        self.macro_buttons = []
        for cmd_str, label, col in macros:
            btn = QPushButton(label)
            btn.setFixedHeight(28)
            btn.setEnabled(False)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: {BG_PANEL}; color: {col};
                    border: 1px solid {BORDER2}; border-radius: 5px;
                    font-size: 11px; text-align: left; padding-left: 8px;
                }}
                QPushButton:hover {{ background: {BG_TAB_ON}; border-color: {col}; }}
                QPushButton:disabled {{ color: {C_DIM}; border-color: {BORDER}; }}
            """)
            btn.clicked.connect(lambda _, c=cmd_str: self._quick_cmd(c))
            lay.addWidget(btn)
            self.macro_buttons.append(btn)

        lay.addStretch()

        return side

    # ──────────────────────────────────────────────────────────────────
    #  TAB 1: PLAYERS
    # ──────────────────────────────────────────────────────────────────
    def _build_tab_players(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        header = QHBoxLayout()
        header.addWidget(QLabel("👥  ONLINE PLAYERS"))
        header.addStretch()
        for lbl, key in [("По имени", "name"), ("По времени", "online")]:
            btn = QPushButton(lbl)
            btn.setObjectName("amber_btn")
            btn.setFixedHeight(28)
            btn.clicked.connect(lambda _, k=key: self._set_player_sort(k))
            header.addWidget(btn)
        layout.addLayout(header)
        layout.addWidget(Divider())

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        self._players_container = QWidget()
        self._players_container.setStyleSheet(f"background: {BG_ROOT};")
        self._players_layout = QVBoxLayout(self._players_container)
        self._players_layout.setContentsMargins(0, 0, 0, 0)
        self._players_layout.setSpacing(8)
        self._players_layout.addStretch()
        scroll.setWidget(self._players_container)
        layout.addWidget(scroll, 1)

        bc_card = CardFrame("BROADCAST  /  WHITELIST", C_AMBER)
        bc_inner = QHBoxLayout()
        bc_inner.setContentsMargins(12, 8, 12, 8)
        self.bc_entry = QLineEdit()
        self.bc_entry.setPlaceholderText("Сообщение для всех игроков...")
        bc_inner.addWidget(self.bc_entry, 1)
        say_btn = QPushButton("SAY")
        say_btn.setObjectName("amber_btn")
        say_btn.setFixedWidth(60)
        say_btn.clicked.connect(lambda: self._quick_cmd(f"say {self.bc_entry.text()}") or self.bc_entry.clear())
        bc_inner.addWidget(say_btn)
        bc_card.inner().addLayout(bc_inner)
        layout.addWidget(bc_card)

        self._content_stack.addWidget(page)

    def _update_players_ui(self):
        while self._players_layout.count() > 1:
            item = self._players_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        n = len(self.online_players)
        badge = f" [{n}]" if n > 0 else ""
        try:
            icon, name = TAB_LABELS[1]
            self._tab_btns[1].setText(f"{icon}  {name}{badge}")
        except Exception:
            pass

        if not self.online_players:
            empty = QLabel("👥  Нет подключённых игроков\nЗапустите сервер для отображения")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty.setStyleSheet(f"color: {C_MID}; font-size: 13px; padding: 30px;")
            self._players_layout.insertWidget(0, empty)
            return

        players_sorted = list(self.online_players)
        if self._player_sort_key == "name":
            players_sorted.sort()

        for player in players_sorted:
            jt = self.player_join_times.get(player)
            if jt:
                secs = int(time.time() - jt)
                ts = f"online {secs//3600:02d}:{(secs%3600)//60:02d}:{secs%60:02d}"
            else:
                ts = "online --:--:--"

            row = PlayerRow(player, ts)
            row.kick_requested.connect(self._kick_player)
            row.ban_requested.connect(self._ban_player)
            row.tp_requested.connect(self._tp_player)
            row.op_requested.connect(self._op_player)
            row.msg_requested.connect(self._msg_player)
            self._players_layout.insertWidget(self._players_layout.count() - 1, row)

    def _set_player_sort(self, key):
        self._player_sort_key = key
        self._update_players_ui()

    def _tp_player(self, player):
        text, ok = QInputDialog.getText(self, "TP", f"Телепортировать {player} в координаты (x y z):", text="~ ~ ~")
        if ok and text.strip():
            self._quick_cmd(f"tp {player} {text.strip()}")
            self._toast(f"{player} → {text.strip()}", C_AMBER)

    def _op_player(self, player):
        r = QMessageBox.question(self, "OP", f"Выдать оператора игроку {player}?")
        if r == QMessageBox.StandardButton.Yes:
            self._quick_cmd(f"op {player}")
            self._toast(f"{player} назначен оператором", C_YELLOW)

    def _kick_player(self, player):
        reason, ok = QInputDialog.getText(self, "KICK", f"Причина кика для {player}:", text="Kicked by operator")
        if not ok:
            return
        self._quick_cmd(f"kick {player} {reason.strip() or 'Kicked by operator'}")

    def _ban_player(self, player):
        dlg = QDialog(self)
        dlg.setWindowTitle("BAN")
        dlg.setMinimumWidth(380)
        dlg.setStyleSheet(MAIN_QSS)
        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(10)

        hdr = QLabel(f"⛔  БАН ИГРОКА: {player}")
        hdr.setStyleSheet(f"color: {C_ORANGE}; font-size: 14px; font-weight: bold;")
        lay.addWidget(hdr)
        lay.addWidget(Divider())

        for lbl_text, placeholder, default in [
            ("ПРИЧИНА БАНА", "Читы, оскорбления...", "Banned by operator"),
        ]:
            lbl = QLabel(lbl_text)
            lbl.setStyleSheet(f"color: {C_MID}; font-size: 10px; font-weight: bold;")
            lay.addWidget(lbl)
            reason_entry = QLineEdit()
            reason_entry.setPlaceholderText(placeholder)
            reason_entry.setText(default)
            lay.addWidget(reason_entry)

        dur_lbl = QLabel("СРОК БАНА")
        dur_lbl.setStyleSheet(f"color: {C_MID}; font-size: 10px; font-weight: bold;")
        lay.addWidget(dur_lbl)

        dur_row = QHBoxLayout()
        dur_combo = QComboBox()
        dur_combo.addItems(["Навсегда","10 минут","30 минут","1 час","6 часов","12 часов","1 день","3 дня","7 дней","30 дней"])
        dur_row.addWidget(dur_combo, 1)
        lay.addLayout(dur_row)
        lay.addWidget(Divider())

        btn_row = QHBoxLayout()
        cancel_btn = QPushButton("ОТМЕНА")
        cancel_btn.clicked.connect(dlg.reject)
        confirm_btn = QPushButton("⛔  ЗАБАНИТЬ")
        confirm_btn.setObjectName("red_btn")
        confirm_btn.clicked.connect(dlg.accept)
        btn_row.addWidget(cancel_btn)
        btn_row.addWidget(confirm_btn)
        lay.addLayout(btn_row)

        if dlg.exec() != QDialog.DialogCode.Accepted:
            return

        reason = reason_entry.text().strip() or "Banned by operator"
        duration_map = {"10 минут": 10/60,"30 минут": 30/60,"1 час": 1,
                        "6 часов": 6,"12 часов": 12,"1 день": 24,"3 дня": 72,"7 дней": 168,"30 дней": 720}
        choice = dur_combo.currentText()
        hours = duration_map.get(choice, None)

        self._quick_cmd(f"ban {player} {reason}")
        if player not in self.banned_players:
            self.banned_players.append(player)

        old = self.ban_info.get(player)
        if old and old.get("timer"):
            try:
                old["timer"].stop()
            except Exception:
                pass

        if hours:
            until_ts = time.time() + hours * 3600
            timer = QTimer(self)
            timer.setSingleShot(True)
            timer.timeout.connect(lambda p=player: self._auto_unban(p))
            timer.start(int(hours * 3600 * 1000))
            self.ban_info[player] = {"reason": reason, "until": until_ts, "timer": timer}
            until_str = datetime.fromtimestamp(until_ts).strftime("%d.%m.%Y %H:%M")
            self._toast(f"{player} забанен до {until_str}", C_ORANGE)
        else:
            self.ban_info[player] = {"reason": reason, "until": None, "timer": None}
            self._toast(f"{player} забанен навсегда", C_ORANGE)

    def _auto_unban(self, player):
        self._quick_cmd(f"pardon {player}")
        if player in self.banned_players:
            self.banned_players.remove(player)
        self.ban_info.pop(player, None)
        self._toast(f"{player} разбанен (срок истёк)", C_GREEN)

    def _msg_player(self, player):
        msg, ok = QInputDialog.getText(self, "MSG", f"Сообщение для {player}:")
        if ok and msg:
            self._quick_cmd(f"msg {player} {msg}")
            self._toast(f"Сообщение отправлено {player}", C_PURPLE)

    # ──────────────────────────────────────────────────────────────────
    #  TAB 2: BACKUPS
    # ──────────────────────────────────────────────────────────────────
    def _build_tab_backups(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(8)

        hdr = QHBoxLayout()
        hdr.addWidget(QLabel("🗄  BACKUPS"))
        hdr.addStretch()
        self._backup_size_lbl = QLabel("")
        self._backup_size_lbl.setStyleSheet(f"color: {C_MID}; font-size: 11px;")
        hdr.addWidget(self._backup_size_lbl)

        for lbl, key in [("Дата","date"),("Размер","size"),("Имя","name")]:
            btn = QPushButton(lbl)
            btn.setObjectName("amber_btn")
            btn.setFixedHeight(28)
            btn.clicked.connect(lambda _, k=key: self._set_backup_sort(k))
            hdr.addWidget(btn)

        zip_btn = QPushButton("+ NEW ZIP BACKUP")
        zip_btn.setObjectName("green_btn")
        zip_btn.setFixedHeight(32)
        zip_btn.clicked.connect(self._create_zip_backup)
        hdr.addWidget(zip_btn)
        layout.addLayout(hdr)
        layout.addWidget(Divider())

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        self._backup_container = QWidget()
        self._backup_container.setStyleSheet(f"background: {BG_ROOT};")
        self._backups_layout = QVBoxLayout(self._backup_container)
        self._backups_layout.setContentsMargins(0, 0, 0, 0)
        self._backups_layout.setSpacing(8)
        self._backups_layout.addStretch()
        scroll.setWidget(self._backup_container)
        layout.addWidget(scroll, 1)

        self._content_stack.addWidget(page)
        QTimer.singleShot(100, self._refresh_backups)

    def _set_backup_sort(self, key):
        self._backup_sort = key
        self._refresh_backups()

    def _refresh_backups(self):
        while self._backups_layout.count() > 1:
            item = self._backups_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        backup_dir = os.path.join(self._server_dir, "backups")
        if not os.path.isdir(backup_dir):
            empty = QLabel(f"🗄  Папка бэкапов не найдена\n{backup_dir}\n\nСоздайте первый бэкап")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty.setStyleSheet(f"color: {C_MID}; font-size: 13px; padding: 30px;")
            self._backups_layout.insertWidget(0, empty)
            return

        entries = []
        total_size = 0
        for name in os.listdir(backup_dir):
            full = os.path.join(backup_dir, name)
            try:
                size = os.path.getsize(full) if os.path.isfile(full) else self._dir_size(full)
                total_size += size
                entries.append((name, full, size, os.path.getmtime(full), os.path.isfile(full)))
            except Exception:
                pass

        if self._backup_sort == "date":
            entries.sort(key=lambda e: e[3], reverse=True)
        elif self._backup_sort == "size":
            entries.sort(key=lambda e: e[2], reverse=True)
        elif self._backup_sort == "name":
            entries.sort(key=lambda e: e[0])

        total_mb = total_size / 1024 / 1024
        size_str = f"{total_mb:.1f} MB" if total_mb < 1024 else f"{total_mb/1024:.2f} GB"
        self._backup_size_lbl.setText(f"[{len(entries)} backups  {size_str} total]")

        if not entries:
            empty = QLabel("🗄  Бэкапов пока нет\nНажмите «+ NEW ZIP BACKUP»")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty.setStyleSheet(f"color: {C_MID}; font-size: 13px; padding: 30px;")
            self._backups_layout.insertWidget(0, empty)
            return

        for name, full, size, mtime, is_file in entries:
            card = GlassCard()
            card.setFixedHeight(66)
            row = QHBoxLayout(card)
            row.setContentsMargins(14, 0, 10, 0)
            row.setSpacing(10)

            icon_lbl = QLabel("Z" if is_file else "D")
            icon_lbl.setStyleSheet(f"color: {C_YELLOW if is_file else C_AMBER}; font-size: 18px; font-weight: bold;")
            row.addWidget(icon_lbl)

            info = QVBoxLayout()
            info.setSpacing(2)
            name_lbl = QLabel(name)
            name_lbl.setStyleSheet(f"color: {C_WHITE}; font-size: 13px; font-weight: bold;")
            info.addWidget(name_lbl)
            ts_str = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M")
            size_mb = size / 1024 / 1024
            size_display = f"{size_mb:.1f} MB" if size_mb >= 1 else f"{size/1024:.0f} KB"
            meta_lbl = QLabel(f"{size_display}   {ts_str}")
            meta_lbl.setStyleSheet(f"color: {C_MID}; font-size: 10px;")
            info.addWidget(meta_lbl)
            row.addLayout(info, 1)

            restore_btn = QPushButton("RESTORE")
            restore_btn.setObjectName("yellow_btn")
            restore_btn.setFixedSize(80, 28)
            restore_btn.clicked.connect(lambda _, p=full, f=is_file: self._restore_backup(p, f))
            row.addWidget(restore_btn)

            del_btn = QPushButton("DELETE")
            del_btn.setObjectName("red_btn")
            del_btn.setFixedSize(70, 28)
            del_btn.clicked.connect(lambda _, p=full, n=name: self._delete_backup(p, n))
            row.addWidget(del_btn)

            self._backups_layout.insertWidget(self._backups_layout.count() - 1, card)

    def _create_zip_backup(self):
        if self.server_running or self.is_booting:
            self._toast("Сначала остановите сервер!", C_RED)
            return
        sdir = self._server_dir
        if not os.path.isdir(sdir):
            self._toast("Папка сервера не найдена!", C_RED)
            return
        world = self._get_world_name()
        world_path = os.path.join(sdir, world)
        backup_dir = os.path.join(sdir, "backups")
        os.makedirs(backup_dir, exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        zip_path = os.path.join(backup_dir, f"backup_{world}_{ts}.zip")

        def do_backup():
            try:
                with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
                    for root, _, files in os.walk(world_path):
                        for fn in files:
                            fp = os.path.join(root, fn)
                            zf.write(fp, os.path.relpath(fp, sdir))
                self.log_signal.emit(f"[ SYS ] Backup created: {zip_path}", "sys")
                QTimer.singleShot(0, lambda: self._toast("Бэкап создан!", C_GREEN))
                QTimer.singleShot(0, self._refresh_backups)
            except Exception as e:
                self.log_signal.emit(f"[ ERR ] Backup failed: {e}", "err")
                QTimer.singleShot(0, lambda: self._toast("Ошибка бэкапа!", C_RED))

        threading.Thread(target=do_backup, daemon=True).start()
        self._toast("Создание бэкапа...", C_YELLOW, 2000)

    def _delete_backup(self, path, name):
        r = QMessageBox.question(self, "DELETE BACKUP", f"Удалить безвозвратно?\n{name}")
        if r != QMessageBox.StandardButton.Yes:
            return
        try:
            if os.path.isfile(path):
                os.remove(path)
            else:
                shutil.rmtree(path)
            self._toast(f"Удалён: {name}", C_YELLOW)
        except Exception as e:
            self._toast(f"Ошибка: {e}", C_RED)
        self._refresh_backups()

    def _restore_backup(self, path, is_file):
        if self.server_running or self.is_booting:
            self._toast("Сначала остановите сервер!", C_RED)
            return
        r = QMessageBox.question(self, "RESTORE", "Текущий мир будет ПЕРЕЗАПИСАН. Продолжить?")
        if r != QMessageBox.StandardButton.Yes:
            return
        sdir = self._server_dir
        world_path = os.path.join(sdir, self._get_world_name())

        def do_restore():
            try:
                if os.path.isdir(world_path):
                    shutil.rmtree(world_path)
                if is_file:
                    with zipfile.ZipFile(path, "r") as zf:
                        zf.extractall(sdir)
                else:
                    shutil.copytree(path, world_path)
                self.log_signal.emit("[ SYS ] World restored!", "sys")
                QTimer.singleShot(0, lambda: self._toast("Мир восстановлен!", C_GREEN, 3000))
            except Exception as e:
                self.log_signal.emit(f"[ ERR ] Restore failed: {e}", "err")
                QTimer.singleShot(0, lambda: self._toast("Ошибка!", C_RED))

        threading.Thread(target=do_restore, daemon=True).start()
        self._toast("Восстановление...", C_YELLOW, 2000)

    # ──────────────────────────────────────────────────────────────────
    #  TAB 3: CONFIG
    # ──────────────────────────────────────────────────────────────────
    def _build_tab_config(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        inner = QWidget()
        inner.setStyleSheet(f"background: {BG_ROOT};")
        inner_lay = QVBoxLayout(inner)
        inner_lay.setContentsMargins(0, 0, 0, 0)
        inner_lay.setSpacing(12)
        scroll.setWidget(inner)
        layout.addWidget(scroll)

        # Launch config
        launch_card = CardFrame("FORGE CONFIGURATION MATRIX", C_AMBER)
        fl = QVBoxLayout()
        fl.setContentsMargins(14, 10, 14, 14)
        fl.setSpacing(8)

        fields = [
            ("SERVER ROOT DIRECTORY", "_server_dir", "dir"),
            ("LAUNCH SCRIPT (.BAT)",  "_server_bat", "file"),
            ("LOG FILE PATH (.LOG)",  "_log_file",   "file"),
            ("SERVER PORT",           "_server_port", None),
            ("SERVER IP",             "_server_ip",   None),
        ]
        self._config_entries = {}
        for label, attr, browse_type in fields:
            lbl = QLabel(label)
            lbl.setStyleSheet(f"color: {C_MID}; font-size: 10px; font-weight: bold; letter-spacing: 1px;")
            fl.addWidget(lbl)
            row = QHBoxLayout()
            entry = QLineEdit(getattr(self, attr))
            entry.textChanged.connect(lambda v, a=attr: setattr(self, a, v))
            self._config_entries[attr] = entry
            row.addWidget(entry, 1)
            if browse_type:
                browse = QPushButton("...")
                browse.setObjectName("amber_btn")
                browse.setFixedWidth(40)
                browse.clicked.connect(lambda _, v=entry, t=browse_type: self._browse(v, t))
                row.addWidget(browse)
            fl.addLayout(row)

        lbl = QLabel("JAVA JVM ARGUMENTS")
        lbl.setStyleSheet(f"color: {C_MID}; font-size: 10px; font-weight: bold; letter-spacing: 1px;")
        fl.addWidget(lbl)
        self._java_entry = QLineEdit(self._java_args)
        self._java_entry.setStyleSheet(f"color: {C_ORANGE};")
        self._java_entry.textChanged.connect(lambda v: setattr(self, "_java_args", v))
        fl.addWidget(self._java_entry)

        opts = QHBoxLayout()
        opts.setSpacing(14)
        for attr, lbl_text in [("_auto_restart", "Auto Restart on Crash"), ("_auto_save", "Auto Save on Stop")]:
            row = QHBoxLayout()
            row.setSpacing(8)
            tog = AnimToggle(checked=getattr(self, attr))
            tog.toggled.connect(lambda v, a=attr: setattr(self, a, v))
            row.addWidget(tog)
            row.addWidget(QLabel(lbl_text))
            opts.addLayout(row)
            setattr(self, f"{attr}_chk", tog)
        opts.addStretch()
        fl.addLayout(opts)

        save_btn = QPushButton("💾  SAVE CONFIG")
        save_btn.setObjectName("green_btn")
        save_btn.setFixedHeight(36)
        save_btn.clicked.connect(self._save_config)
        fl.addWidget(save_btn)

        launch_card.inner().addLayout(fl)
        inner_lay.addWidget(launch_card)

        # server.properties editor
        props_card = CardFrame("SERVER.PROPERTIES EDITOR", C_AMBER)
        props_lay = QVBoxLayout()
        props_lay.setContentsMargins(12, 8, 12, 12)
        props_lay.setSpacing(6)

        ph_row = QHBoxLayout()
        self.props_info_label = QLabel("[ не загружен ]")
        self.props_info_label.setStyleSheet(f"color: {C_MID}; font-size: 11px;")
        ph_row.addWidget(self.props_info_label)
        ph_row.addStretch()
        self._props_filter = QLineEdit()
        self._props_filter.setPlaceholderText("Поиск свойства...")
        self._props_filter.setFixedWidth(180)
        self._props_filter.textChanged.connect(self._filter_properties)
        ph_row.addWidget(self._props_filter)
        load_btn = QPushButton("LOAD")
        load_btn.setObjectName("amber_btn")
        load_btn.clicked.connect(self._load_properties)
        ph_row.addWidget(load_btn)
        save_btn2 = QPushButton("SAVE")
        save_btn2.setObjectName("green_btn")
        save_btn2.clicked.connect(self._save_properties)
        ph_row.addWidget(save_btn2)
        props_lay.addLayout(ph_row)

        props_scroll = QScrollArea()
        props_scroll.setWidgetResizable(True)
        props_scroll.setFixedHeight(320)
        props_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self._props_container = QWidget()
        self._props_container.setStyleSheet(f"background: {BG_INPUT};")
        self._props_layout = QVBoxLayout(self._props_container)
        self._props_layout.setContentsMargins(0, 0, 0, 0)
        self._props_layout.setSpacing(2)
        placeholder = QLabel("[ НАЖМИТЕ 'LOAD' ДЛЯ ЗАГРУЗКИ server.properties ]")
        placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        placeholder.setStyleSheet(f"color: {C_MID}; padding: 20px;")
        self._props_layout.addWidget(placeholder)
        self._props_layout.addStretch()
        props_scroll.setWidget(self._props_container)
        props_lay.addWidget(props_scroll)
        props_card.inner().addLayout(props_lay)
        inner_lay.addWidget(props_card)

        # Scheduled tasks
        sched_card = CardFrame("SCHEDULED TASKS  [ автоматические команды ]", C_AMBER2)
        sched_lay = QVBoxLayout()
        sched_lay.setContentsMargins(12, 8, 12, 12)
        sched_lay.setSpacing(6)
        add_row = QHBoxLayout()
        self._sched_cmd_entry = QLineEdit()
        self._sched_cmd_entry.setPlaceholderText("Команда (напр. save-all)...")
        add_row.addWidget(self._sched_cmd_entry, 2)
        self._sched_interval = QLineEdit("300")
        self._sched_interval.setFixedWidth(70)
        self._sched_interval.setPlaceholderText("сек")
        add_row.addWidget(self._sched_interval)
        add_task_btn = QPushButton("+ ADD")
        add_task_btn.setObjectName("green_btn")
        add_task_btn.clicked.connect(self._add_scheduled_task)
        add_row.addWidget(add_task_btn)
        sched_lay.addLayout(add_row)
        self._sched_list = QListWidget()
        self._sched_list.setFixedHeight(120)
        sched_lay.addWidget(self._sched_list)
        del_task_btn = QPushButton("DELETE SELECTED")
        del_task_btn.setObjectName("red_btn")
        del_task_btn.clicked.connect(self._del_scheduled_task)
        sched_lay.addWidget(del_task_btn)
        sched_card.inner().addLayout(sched_lay)
        inner_lay.addWidget(sched_card)

        inner_lay.addStretch()
        self._content_stack.addWidget(page)

    def _browse(self, entry, browse_type):
        if browse_type == "dir":
            path = QFileDialog.getExistingDirectory(self, "Выберите папку")
        else:
            path, _ = QFileDialog.getOpenFileName(self, "Выберите файл")
        if path:
            entry.setText(path)

    def _load_properties(self, path=None):
        if not path:
            path = os.path.join(self._server_dir, "server.properties")
            if not os.path.isfile(path):
                path, _ = QFileDialog.getOpenFileName(self, "Выберите server.properties",
                                                       filter="Properties (*.properties);;All (*.*)")
                if not path:
                    return
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                lines = f.readlines()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))
            return

        self._props_path = path
        self._props_data = {}
        self._props_parsed = []

        for line in lines:
            line_s = line.rstrip()
            if not line_s:
                self._props_parsed.append(("blank", "", None))
            elif line_s.startswith("#"):
                self._props_parsed.append(("comment", line_s, None))
            elif "=" in line_s:
                key, _, val = line_s.partition("=")
                self._props_parsed.append(("prop", key.strip(), val.strip()))
                self._props_data[key.strip()] = val.strip()
            else:
                self._props_parsed.append(("other", line_s, None))

        count = sum(1 for k, _, v in self._props_parsed if k == "prop")
        self.props_info_label.setText(f"{os.path.basename(path)}  [{count} props]")
        self._filter_properties()
        self._toast(f"Загружено {count} свойств", C_AMBER)

    def _filter_properties(self):
        flt = self._props_filter.text().strip().lower() if hasattr(self, "_props_filter") else ""
        self._prop_entries = {}

        while self._props_layout.count():
            item = self._props_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not getattr(self, "_props_parsed", []):
            ph = QLabel("[ НАЖМИТЕ 'LOAD' ДЛЯ ЗАГРУЗКИ server.properties ]")
            ph.setAlignment(Qt.AlignmentFlag.AlignCenter)
            ph.setStyleSheet(f"color: {C_MID}; padding: 20px;")
            self._props_layout.addWidget(ph)
            self._props_layout.addStretch()
            return

        for kind, key_or_text, val in self._props_parsed:
            if kind == "prop" and val is not None:
                if flt and flt not in key_or_text.lower():
                    continue
                row_w = GlassCard()
                row_lay = QHBoxLayout(row_w)
                row_lay.setContentsMargins(12, 4, 12, 4)
                row_lay.setSpacing(8)

                key_col = C_YELLOW if flt and flt in key_or_text.lower() else C_AMBER2
                key_lbl = QLabel(key_or_text)
                key_lbl.setFixedWidth(240)
                key_lbl.setStyleSheet(f"color: {key_col}; font-size: 11px;")
                row_lay.addWidget(key_lbl)

                current_val = self._props_data.get(key_or_text, val)
                if current_val.lower() in ("true", "false"):
                    tog = AnimToggle(checked=(current_val.lower() == "true"))
                    def _make_toggle(k, t):
                        t.toggled.connect(lambda v, _k=k: self._props_data.update({_k: str(v).lower()}))
                    _make_toggle(key_or_text, tog)
                    row_lay.addStretch()
                    row_lay.addWidget(tog)
                else:
                    ent = QLineEdit(current_val)
                    ent.textChanged.connect(lambda v, k=key_or_text: self._props_data.update({k: v}))
                    self._prop_entries[key_or_text] = ent
                    row_lay.addWidget(ent, 1)

                self._props_layout.addWidget(row_w)

        self._props_layout.addStretch()

    def _save_properties(self):
        if not self._props_path:
            QMessageBox.warning(self, "Нет файла", "Сначала загрузите server.properties.")
            return
        try:
            with open(self._props_path, "r", encoding="utf-8", errors="replace") as f:
                orig = f.readlines()
            output = []
            for line in orig:
                stripped = line.rstrip()
                if stripped and not stripped.startswith("#") and "=" in stripped:
                    key = stripped.split("=")[0].strip()
                    if key in self._props_data:
                        output.append(f"{key}={self._props_data[key]}\n")
                        continue
                output.append(line)
            with open(self._props_path, "w", encoding="utf-8") as f:
                f.writelines(output)
            self._toast("server.properties сохранён!", C_GREEN)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))

    def _add_scheduled_task(self):
        cmd_str = self._sched_cmd_entry.text().strip()
        if not cmd_str:
            return
        try:
            interval_s = int(self._sched_interval.text().strip())
        except Exception:
            interval_s = 300
        task = {"id": self._sched_next_id, "cmd": cmd_str,
                "interval": interval_s, "last": time.time(), "run_count": 0}
        self._sched_next_id += 1
        self.scheduled_tasks.append(task)
        self._sched_list.addItem(f"[{interval_s}s] {cmd_str}")
        self._sched_cmd_entry.clear()

    def _del_scheduled_task(self):
        row = self._sched_list.currentRow()
        if row >= 0:
            self.scheduled_tasks.pop(row)
            self._sched_list.takeItem(row)

    # ──────────────────────────────────────────────────────────────────
    #  SIGNALS
    # ──────────────────────────────────────────────────────────────────
    def _connect_signals(self):
        self.log_signal.connect(self._append_log)
        self.status_signal.connect(self._set_status)
        self.players_signal.connect(self._on_players_update)
        self.resources_signal.connect(self._on_resources_update)

    # ──────────────────────────────────────────────────────────────────
    #  TIMERS
    # ──────────────────────────────────────────────────────────────────
    def _start_timers(self):
        self._log_consumer = QTimer(self)
        self._log_consumer.timeout.connect(self._flush_log_queue)
        self._log_consumer.start(50)

        self._res_timer = QTimer(self)
        self._res_timer.timeout.connect(self._poll_resources)
        self._res_timer.start(2000)

        self._logfile_timer = QTimer(self)
        self._logfile_timer.timeout.connect(self._watch_log_file)
        self._logfile_timer.start(500)

        self._uptime_timer = QTimer(self)
        self._uptime_timer.timeout.connect(self._tick_uptime)
        self._uptime_timer.start(1000)

        self._clock_timer = QTimer(self)
        self._clock_timer.timeout.connect(self._tick_clock)
        self._clock_timer.start(1000)

        self._sched_timer = QTimer(self)
        self._sched_timer.timeout.connect(self._run_scheduled_tasks)
        self._sched_timer.start(10000)

    def _flush_log_queue(self):
        try:
            count = 0
            while not self._log_queue.empty() and count < 50:
                msg, tag = self._log_queue.get_nowait()
                self._append_log(msg, tag)
                count += 1
        except Exception:
            pass

    def _tick_uptime(self):
        if self.server_running:
            self.uptime_seconds += 1
            h = self.uptime_seconds // 3600
            m = (self.uptime_seconds % 3600) // 60
            s = self.uptime_seconds % 60
            self._card_uptime.set_value(f"{h:02d}:{m:02d}:{s:02d}")

    def _tick_clock(self):
        self._clock_label.setText(datetime.now().strftime("%H:%M:%S"))

    def _poll_resources(self):
        def worker():
            try:
                cpu = psutil.cpu_percent(interval=0.5)
                mem = psutil.virtual_memory()
                ram_used = mem.used / 1024 / 1024
                ram_total = mem.total / 1024 / 1024
                ram_pct = mem.percent / 100.0
                net = psutil.net_io_counters()
                self.resources_signal.emit(cpu, ram_used, ram_total, ram_pct,
                                           net.bytes_sent / 1024, net.bytes_recv / 1024)
            except Exception:
                pass
        threading.Thread(target=worker, daemon=True).start()

    def _on_resources_update(self, cpu, ram_used, ram_total, ram_pct, net_up, net_dn):
        self._sb_cpu.setText(f"{cpu:.0f}%")
        self._sb_cpu_bar.setValue(int(cpu))
        ram_mb = int(ram_used)
        self._sb_ram.setText(f"{ram_mb} MB")
        self._sb_ram_bar.setValue(int(ram_pct * 100))


        # Обновляем кольца ResourceCard
        self.cpu_card.update_value(cpu)
        self.ram_card.update_value(ram_pct * 100)

    def _run_scheduled_tasks(self):
        if not self.server_running:
            return
        now = time.time()
        for task in self.scheduled_tasks:
            if now - task["last"] >= task["interval"]:
                task["last"] = now
                task["run_count"] = task.get("run_count", 0) + 1
                self._quick_cmd(task["cmd"])

    # ──────────────────────────────────────────────────────────────────
    #  LOG SYSTEM
    # ──────────────────────────────────────────────────────────────────
    LOG_COLORS = {
        "sys":  "#40a0ff",
        "cmd":  C_AMBER,
        "err":  C_RED,
        "wrn":  C_YELLOW,
        "srv":  C_GREEN,
        "text": C_TEXT,
    }

    def _enqueue_log(self, msg, tag="text"):
        self._log_queue.put((msg, tag))

    def _append_log(self, msg, tag="text"):
        if self._log_filter != "all" and tag != self._log_filter:
            return

        color = self.LOG_COLORS.get(tag, C_TEXT)
        cursor = self._console.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)

        if not re.match(r"^\[\d{1,2}:\d{2}:\d{2}\]", msg):
            ts = datetime.now().strftime("%H:%M:%S")
            fmt_ts = QTextCharFormat()
            fmt_ts.setForeground(QColor(C_DIM))
            cursor.setCharFormat(fmt_ts)
            cursor.insertText(f"[{ts}]  ")

        fmt_msg = QTextCharFormat()
        fmt_msg.setForeground(QColor(color))
        cursor.setCharFormat(fmt_msg)
        cursor.insertText(msg + "\n")

        self._log_line_count += 1
        self._log_count_lbl.setText(f"{self._log_line_count} lines")

        if self._log_line_count == 1:
            try:
                self._console_empty.hide()
            except Exception:
                pass

        if self._log_autoscroll:
            self._console.setTextCursor(cursor)
            self._console.ensureCursorVisible()

    def _set_log_filter(self, key):
        self._log_filter = key
        for k, btn in self._filter_btns.items():
            btn.setChecked(k == key)
            is_active = k == key
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: {BG_TAB_ON if is_active else BG_PANEL};
                    color: {C_AMBER if is_active else C_MID};
                    border: 1px solid {C_AMBER if is_active else BORDER};
                    border-radius: 5px; font-size: 10px; font-weight: bold;
                }}
                QPushButton:hover {{ background: {BG_TAB_ON}; color: {C_AMBER}; }}
            """)

    def _clear_log(self):
        self._console.clear()
        self._log_line_count = 0
        self._log_count_lbl.setText("0 lines")
        try:
            self._console_empty.show()
            self._position_console_empty()
        except Exception:
            pass

    # ──────────────────────────────────────────────────────────────────
    #  TOAST
    # ──────────────────────────────────────────────────────────────────
    def _toast(self, msg, color=C_GREEN, duration=2000):
        try:
            ToastNotification(self, msg, color, duration)
        except Exception:
            pass

    # ──────────────────────────────────────────────────────────────────
    #  COMMAND INPUT
    # ──────────────────────────────────────────────────────────────────
    def _on_cmd_enter(self):
        text = self.cmd_entry.text().strip()
        if not text:
            return
        self._tab_active = False
        self.cmd_history.append(text)
        self.cmd_history_idx = len(self.cmd_history)
        self._quick_cmd(text.lstrip("/"))
        self.cmd_entry.clear()

    def _quick_cmd(self, cmd):
        self._enqueue_log(f"[ CMD ] > {cmd}", "cmd")
        if self.cmd_process and self.server_running:
            try:
                with self._stdin_lock:
                    self.cmd_process.stdin.write((cmd + "\n").encode("utf-8"))
                    self.cmd_process.stdin.flush()
            except Exception as e:
                self._enqueue_log(f"[ ERR ] Stdin: {e}", "err")
        else:
            self._enqueue_log("[ ERR ] Сервер не запущен!", "err")

    def eventFilter(self, obj, event):
        if obj is self.cmd_entry and event.type() == QEvent.Type.KeyPress:
            key = event.key()
            if key == Qt.Key.Key_Tab:
                self._on_tab(shift=False)
                return True
            elif key == Qt.Key.Key_Backtab:
                self._on_tab(shift=True)
                return True
            elif key == Qt.Key.Key_Up:
                self._tab_active = False
                self._history_up()
                return True
            elif key == Qt.Key.Key_Down:
                self._tab_active = False
                self._history_down()
                return True
            elif key not in (Qt.Key.Key_Return, Qt.Key.Key_Enter, Qt.Key.Key_Shift):
                self._tab_active = False
        return super().eventFilter(obj, event)

    def _on_tab(self, shift):
        if not self._tab_active:
            text = self.cmd_entry.text()
            if not text:
                return
            had_slash = text.startswith("/")
            body = text[1:] if had_slash else text
            tokens = body.split(" ")
            if not tokens:
                return
            word_idx = len(tokens) - 1
            current_word = tokens[word_idx].lower()

            if word_idx == 0:
                pool = MC_COMMANDS
            elif word_idx == 1:
                pool = SUBCOMMANDS.get(tokens[0].lower(), [])
            elif word_idx == 2 and tokens[0].lower() == "gamerule":
                rule = tokens[1].lower()
                pool = [] if rule in NUMERIC_GAMERULES else ["true", "false"]
            else:
                pool = []

            matches = sorted(c for c in pool if c.lower().startswith(current_word))
            if not matches:
                return
            self._tab_tokens  = tokens
            self._tab_word_idx = word_idx
            self._tab_matches  = matches
            self._tab_idx      = 0
            self._tab_had_slash = had_slash
        else:
            if shift:
                self._tab_idx = (self._tab_idx - 1) % len(self._tab_matches)
            else:
                self._tab_idx = (self._tab_idx + 1) % len(self._tab_matches)

        completion = self._tab_matches[self._tab_idx]
        tokens = list(self._tab_tokens)
        tokens[self._tab_word_idx] = completion
        new_text = ("/" if self._tab_had_slash else "") + " ".join(tokens)
        self.cmd_entry.setText(new_text)
        self.cmd_entry.end(False)
        self._tab_active = True

    def _history_up(self):
        if not self.cmd_history:
            return
        if self.cmd_history_idx == len(self.cmd_history):
            self._history_draft = self.cmd_entry.text()
        self.cmd_history_idx = max(0, self.cmd_history_idx - 1)
        self.cmd_entry.setText(self.cmd_history[self.cmd_history_idx])

    def _history_down(self):
        if not self.cmd_history:
            return
        self.cmd_history_idx = min(len(self.cmd_history), self.cmd_history_idx + 1)
        if self.cmd_history_idx == len(self.cmd_history):
            self.cmd_entry.setText(self._history_draft)
        else:
            self.cmd_entry.setText(self.cmd_history[self.cmd_history_idx])

    # ──────────────────────────────────────────────────────────────────
    #  SERVER START / STOP / KILL
    # ──────────────────────────────────────────────────────────────────
    def _on_start(self):
        if self.server_running or self.is_booting:
            return
        bat = self._server_bat
        if not os.path.isfile(bat):
            QMessageBox.critical(self, "Ошибка", f"Файл запуска не найден:\n{bat}")
            return
        self._enqueue_log(f"[ CMD ] Запуск: {bat}", "cmd")
        log = self._log_file
        self.last_log_size = os.path.getsize(log) if os.path.isfile(log) else 0
        self.is_booting = True
        self.server_running = False
        self.status_signal.emit("booting")

        def run():
            try:
                flags = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
                self.cmd_process = subprocess.Popen(
                    [bat], cwd=self._server_dir,
                    stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT, creationflags=flags,
                )
                threading.Thread(target=self._stdout_reader,
                                 args=(self.cmd_process,), daemon=True).start()
            except Exception as e:
                self.log_signal.emit(f"[ ERR ] Failed to start: {e}", "err")
                self.is_booting = False

        threading.Thread(target=run, daemon=True).start()

    def _on_stop(self):
        if not self.server_running and not self.is_booting:
            return
        r = QMessageBox.question(self, "STOP SERVER", "Остановить сервер?")
        if r != QMessageBox.StandardButton.Yes:
            return
        if self._auto_save:
            self._quick_cmd("save-all")
        self._quick_cmd("stop")
        self.btn_stop.setEnabled(False)

    def _emergency_kill(self):
        r = QMessageBox.question(self, "KILL", "Принудительно завершить процесс?")
        if r != QMessageBox.StandardButton.Yes:
            return
        if self.cmd_process:
            try:
                self.cmd_process.kill()
            except Exception:
                pass
        self.cmd_process = None
        self.server_running = False
        self.is_booting = False
        self.status_signal.emit("offline")
        self._enqueue_log("[ SYS ] Process killed.", "err")

    def _stdout_reader(self, proc):
        try:
            for raw in iter(proc.stdout.readline, b""):
                if self._stop_event.is_set():
                    break
                try:
                    line = raw.decode("utf-8", errors="replace").rstrip()
                except Exception:
                    line = repr(raw)
                display, tag = self._parse_mc_log_line(line)
                self._enqueue_log(display, tag)
                low = line.lower()

                if not self.server_running and (
                    "done" in low and "!" in line or "for help, type" in low
                ):
                    self.server_running = True
                    self.is_booting = False
                    self.status_signal.emit("online")
                    self.log_signal.emit("[ SYS ] Server is ONLINE!", "sys")

                mj = re.search(r"\]:\s*([a-zA-Z0-9_]+)\[.*logged in", line, re.I)
                if mj:
                    pname = mj.group(1)
                    if pname not in self.online_players:
                        self.online_players.append(pname)
                        self.player_join_times[pname] = time.time()
                        self.log_signal.emit(f"[ NET ] Connected: {pname}", "sys")
                        self.players_signal.emit(list(self.online_players))

                ml = re.search(
                    r"\]:\s*([a-zA-Z0-9_]+)\s*(?:left the game|lost connection.*|was kicked from the game)",
                    line, re.I)
                if ml:
                    pname = ml.group(1)
                    if pname in self.online_players:
                        self.online_players.remove(pname)
                        self.player_join_times.pop(pname, None)
                        is_kick = "kick" in low
                        self.log_signal.emit(f"[ NET ] Disconnected: {pname}", "sys")
                        if is_kick:
                            QTimer.singleShot(0, lambda n=pname: self._toast(f"{n} выгнан с сервера", C_RED))
                        self.players_signal.emit(list(self.online_players))

                if "cannot kick yourself" in low:
                    self.log_signal.emit("[ WARN ] Нельзя кикнуть самого себя!", "wrn")
                    QTimer.singleShot(0, lambda: self._toast("Нельзя кикнуть самого себя!", C_YELLOW))

            self.server_running = False
            self.is_booting = False
            self.online_players.clear()
            self.player_join_times.clear()
            self.players_signal.emit([])
            self.status_signal.emit("offline")
        except Exception as e:
            self.log_signal.emit(f"[ ERR ] Reader: {e}", "err")

    def _parse_mc_log_line(self, line):
        line = line.strip()
        low = line.lower()
        if any(x in low for x in ["error", "exception", "caused by"]):
            return line, "err"
        if any(x in low for x in ["warn", "warning"]):
            return line, "wrn"
        if "[server thread/info]" in low or "]: " in low:
            return line, "srv"
        return line, "text"

    # ──────────────────────────────────────────────────────────────────
    #  STATUS UPDATE
    # ──────────────────────────────────────────────────────────────────
    def _set_status(self, state):
        if state == "online":
            self._badge_dot.setStyleSheet(f"color: {C_GREEN}; font-size: 10px; background: transparent; border: none;")
            self._header_badge.setText("ONLINE")
            self._header_badge.setStyleSheet(f"color: {C_GREEN}; font-size: 11px; font-weight: bold; letter-spacing: 1px; background: transparent; border: none;")
            self._badge_dot.parent().setStyleSheet(f"background: #0a1a00; border: 1px solid {rgba(C_GREEN, 140)}; border-radius: 6px;")
            add_glow(self._badge_container, C_GREEN, blur=14, alpha=80)
            self._status_label.setText(f"  [ {APP_NAME} v{APP_VERSION} ]  ●  SERVER ONLINE  //  Сервер запущен")
            self._status_label.setStyleSheet(f"color: {C_GREEN}; font-size: 11px;")
            self.btn_start.setEnabled(False)
            self.btn_stop.setEnabled(True)
            for btn in self.macro_buttons:
                btn.setEnabled(True)
            self.cmd_entry.setEnabled(True)
            self.status_badge.set_online(True)
            self._card_status.set_value("ONLINE")
            self._card_status.set_color(C_GREEN)
            self._card_net.set_value(f":{self._server_port}")
            if self._badge_pulse.state() != QPropertyAnimation.State.Running:
                self._badge_pulse.start()

        elif state == "booting":
            self._badge_dot.setStyleSheet(f"color: {C_YELLOW}; font-size: 10px; background: transparent; border: none;")
            self._header_badge.setText("STARTING...")
            self._header_badge.setStyleSheet(f"color: {C_YELLOW}; font-size: 11px; font-weight: bold; letter-spacing: 1px; background: transparent; border: none;")
            self._badge_dot.parent().setStyleSheet(f"background: #1a1200; border: 1px solid {rgba(C_YELLOW, 120)}; border-radius: 6px;")
            self._status_label.setText(f"  [ {APP_NAME} v{APP_VERSION} ]  ◌  STARTING  //  Запуск сервера...")
            self._status_label.setStyleSheet(f"color: {C_YELLOW}; font-size: 11px;")
            self.status_badge.set_online(False, booting=True)
            if self._badge_pulse.state() != QPropertyAnimation.State.Running:
                self._badge_pulse.start()

        else:  # offline
            self._badge_dot.setStyleSheet(f"color: {C_RED}; font-size: 10px; background: transparent; border: none;")
            self._header_badge.setText("OFFLINE")
            self._header_badge.setStyleSheet(f"color: {C_RED}; font-size: 11px; font-weight: bold; letter-spacing: 1px; background: transparent; border: none;")
            self._badge_dot.parent().setStyleSheet(f"background: #2a0a0a; border: 1px solid {rgba(C_RED, 120)}; border-radius: 6px;")
            self._badge_container.setGraphicsEffect(None)
            self._status_label.setText(f"  [ {APP_NAME} v{APP_VERSION} ]  ○  ENGINE IDLE  //  Сервер не запущен")
            self._status_label.setStyleSheet(f"color: {C_MID}; font-size: 11px;")
            self.uptime_seconds = 0
            self._card_uptime.set_value("00:00:00")
            self.btn_start.setEnabled(True)
            self.btn_stop.setEnabled(False)
            for btn in self.macro_buttons:
                btn.setEnabled(False)
            self._card_status.set_value("OFFLINE")
            self._card_status.set_color(C_RED)
            self.status_badge.set_online(False)
            if self._badge_pulse.state() != QPropertyAnimation.State.Running:
                self._badge_pulse.start()
            if self._log_line_count == 0:
                try:
                    self._console_empty.show()
                    self._position_console_empty()
                except Exception:
                    pass

    def _on_players_update(self, players):
        self.online_players = players
        self._card_players.set_value(str(len(players)))
        self._update_players_ui()

    # ──────────────────────────────────────────────────────────────────
    #  LOG FILE WATCHER
    # ──────────────────────────────────────────────────────────────────
    def _watch_log_file(self):
        log = self._log_file
        if not os.path.isfile(log):
            return
        size = os.path.getsize(log)
        if size <= self.last_log_size:
            self.last_log_size = size
            return
        try:
            with open(log, "r", encoding="utf-8", errors="replace") as f:
                f.seek(self.last_log_size)
                data = f.read()
            self.last_log_size = size

            if self.server_running and self.cmd_process:
                for line in data.splitlines():
                    tps_m = re.search(r"TPS from last 1m[^:]*:\s*([\d.]+)", line, re.I)
                    if tps_m:
                        try:
                            tps = min(20.0, float(tps_m.group(1)))
                            self.tps_current = tps
                            col = C_RED if tps < 10 else (C_YELLOW if tps < 18 else C_GREEN)
                            self._card_tps.set_value(f"{tps:.1f}")
                            self._card_tps.set_color(col)
                            pass  # TPS removed
                        except Exception:
                            pass
                return

            updated = False
            for line in data.splitlines():
                low = line.lower()
                m = re.search(r"\]:\s*([a-zA-Z0-9_]+)\[.*logged in", line, re.I)
                if m and m.group(1) not in self.online_players:
                    pname = m.group(1)
                    self.online_players.append(pname)
                    self.player_join_times[pname] = time.time()
                    self._enqueue_log(f"[ NET ] Connected: {pname}", "sys")
                    updated = True

                m2 = re.search(
                    r"\]:\s*([a-zA-Z0-9_]+)\s*(?:left the game|lost connection.*|was kicked from the game)",
                    line, re.I)
                if m2 and m2.group(1) in self.online_players:
                    pname = m2.group(1)
                    self.online_players.remove(pname)
                    self.player_join_times.pop(pname, None)
                    self._enqueue_log(f"[ NET ] Disconnected: {pname}", "sys")
                    updated = True

                tps_m = re.search(r"TPS from last 1m[^:]*:\s*([\d.]+)", line, re.I)
                if tps_m:
                    try:
                        tps = min(20.0, float(tps_m.group(1)))
                        self.tps_current = tps
                        col = C_RED if tps < 10 else (C_YELLOW if tps < 18 else C_GREEN)
                        self._card_tps.set_value(f"{tps:.1f}")
                        self._card_tps.set_color(col)
                        pass  # TPS removed
                    except Exception:
                        pass

                self._enqueue_log(*self._parse_mc_log_line(line))

            if updated:
                self.players_signal.emit(list(self.online_players))
        except Exception:
            pass

    # ──────────────────────────────────────────────────────────────────
    #  CRASH LOG DIALOG
    # ──────────────────────────────────────────────────────────────────
    def _show_crash_log(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("CRASH LOG")
        dlg.setMinimumSize(520, 380)
        dlg.setStyleSheet(MAIN_QSS)
        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(8)

        hdr = QLabel("⚠  CRASH LOG  //  HISTORY")
        hdr.setStyleSheet(f"color: {C_RED}; font-size: 14px; font-weight: bold;")
        lay.addWidget(hdr)
        lay.addWidget(Divider())

        if not self.crash_log:
            empty = QLabel("[ NO CRASH EVENTS RECORDED ]")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty.setStyleSheet(f"color: {C_MID}; padding: 30px;")
            lay.addWidget(empty)
        else:
            for i, entry in enumerate(self.crash_log, 1):
                row = GlassCard()
                r_lay = QHBoxLayout(row)
                num = QLabel(f"#{i:02d}")
                num.setStyleSheet(f"color: {C_RED}; font-weight: bold; font-size: 15px;")
                num.setFixedWidth(36)
                r_lay.addWidget(num)
                reason = QLabel(entry.get("reason", "Unknown"))
                reason.setStyleSheet(f"color: {C_TEXT};")
                r_lay.addWidget(reason, 1)
                ts_lbl = QLabel(entry.get("ts", ""))
                ts_lbl.setStyleSheet(f"color: {C_MID}; font-size: 10px;")
                r_lay.addWidget(ts_lbl)
                lay.addWidget(row)

        close_btn = QPushButton("[ CLOSE ]")
        close_btn.setObjectName("amber_btn")
        close_btn.clicked.connect(dlg.accept)
        lay.addWidget(close_btn)
        dlg.exec()

    # ──────────────────────────────────────────────────────────────────
    #  HELPERS
    # ──────────────────────────────────────────────────────────────────
    def _get_world_name(self):
        props = os.path.join(self._server_dir, "server.properties")
        if os.path.isfile(props):
            try:
                with open(props, "r", encoding="utf-8") as f:
                    for line in f:
                        if line.strip().startswith("level-name="):
                            return line.split("=", 1)[1].strip()
            except Exception:
                pass
        return "world"

    @staticmethod
    def _dir_size(path):
        total = 0
        for root, _, files in os.walk(path):
            for fn in files:
                try:
                    total += os.path.getsize(os.path.join(root, fn))
                except Exception:
                    pass
        return total

    # ──────────────────────────────────────────────────────────────────
    #  PERSISTENCE
    # ──────────────────────────────────────────────────────────────────
    def _save_config(self):
        try:
            data = {
                "server_dir":    self._server_dir,
                "server_bat":    self._server_bat,
                "log_file":      self._log_file,
                "server_port":   self._server_port,
                "server_ip":     self._server_ip,
                "java_args":     self._java_args,
                "auto_restart":  self._auto_restart,
                "auto_save":     self._auto_save,
                "cmd_history":   self.cmd_history[-100:],
                "scheduled_tasks": [{k: v for k, v in t.items() if k != "last"}
                                    for t in self.scheduled_tasks],
                "ban_info": {
                    p: {"reason": info.get("reason", ""), "until": info.get("until")}
                    for p, info in self.ban_info.items()},
            }
            with open(self._config_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            self._toast("Конфиг сохранён!", C_GREEN)
        except Exception as e:
            self._toast(f"Ошибка сохранения: {e}", C_RED)

    def _load_config(self):
        if not os.path.isfile(self._config_path):
            return
        try:
            with open(self._config_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            self._server_dir   = data.get("server_dir",   self._server_dir)
            self._server_bat   = data.get("server_bat",   self._server_bat)
            self._log_file     = data.get("log_file",     self._log_file)
            self._server_port  = data.get("server_port",  self._server_port)
            self._server_ip    = data.get("server_ip",    self._server_ip)
            self._java_args    = data.get("java_args",    self._java_args)
            self._auto_restart = data.get("auto_restart", True)
            self._auto_save    = data.get("auto_save",    True)
            self.cmd_history   = list(data.get("cmd_history", []))
            for t in data.get("scheduled_tasks", []):
                t["last"] = time.time()
                t.setdefault("id", self._sched_next_id)
                t.setdefault("run_count", 0)
                self._sched_next_id = max(self._sched_next_id, t["id"] + 1)
                self.scheduled_tasks.append(t)
            now = time.time()
            for player, info in data.get("ban_info", {}).items():
                until = info.get("until")
                reason = info.get("reason", "Banned by operator")
                if until is None:
                    self.ban_info[player] = {"reason": reason, "until": None, "timer": None}
                    if player not in self.banned_players:
                        self.banned_players.append(player)
                elif until > now:
                    remaining_ms = int((until - now) * 1000)
                    timer = QTimer(self)
                    timer.setSingleShot(True)
                    timer.timeout.connect(lambda p=player: self._auto_unban(p))
                    timer.start(remaining_ms)
                    self.ban_info[player] = {"reason": reason, "until": until, "timer": timer}
                    if player not in self.banned_players:
                        self.banned_players.append(player)
        except Exception:
            pass

    # ──────────────────────────────────────────────────────────────────
    #  CLOSE
    # ──────────────────────────────────────────────────────────────────
    def closeEvent(self, event):
        if self.server_running or self.is_booting:
            r = QMessageBox.question(
                self, "Выход", "Сервер запущен!\nОстановить перед выходом?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No | QMessageBox.StandardButton.Cancel
            )
            if r == QMessageBox.StandardButton.Cancel:
                event.ignore()
                return
            if r == QMessageBox.StandardButton.Yes:
                self._quick_cmd("stop")
                time.sleep(1.5)
        try:
            self._save_config()
        except Exception:
            pass
        self._stop_event.set()
        event.accept()


# ══════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    try:
        QApplication.setHighDpiScaleFactorRoundingPolicy(
            Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    except Exception:
        pass

    app = QApplication(sys.argv)
    app.setApplicationName("Ember Forge")
    app.setApplicationVersion(APP_VERSION)

    window = EmberForgeApp()
    window.show()
    sys.exit(app.exec())
