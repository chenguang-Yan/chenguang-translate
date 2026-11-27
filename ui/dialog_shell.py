# -*- coding: utf-8 -*-
"""统一弹窗外壳：实线边框 + 圆角 + 白色标头 + 浅色正文 + 版权页脚 + 高度自适应。

使用帮助与「获取配置教程」弹窗共用本模块，避免两处样式各自演化。
"""
import os

from PyQt6.QtCore import QRectF, QSize, Qt, QTimer
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen, QPixmap
from PyQt6.QtWidgets import (
    QApplication, QDialog, QFrame, QHBoxLayout, QLabel, QPushButton,
    QTextBrowser, QVBoxLayout, QWidget,
)

import config
from ui.icons import mdl2_icon

RADIUS = 12
BODY_BG = "#f8fbff"
BORDER = "#cfdae6"
FOOTER_TEXT = "辰光科技 · 划词翻译　|　划词即译，所见即所得"

# 圆角半径与边框宽度：外壳背景由 paintEvent 自绘（抗锯齿），
# 不用 QDialog 样式表背景，也不用多边形遮罩，避免倒角出现锯齿。
BORDER_WIDTH = 1
INNER_RADIUS = RADIUS - 1

STYLE = """
QDialog {{
    background: transparent;
    border: none;
}}
#ShellHeader {{
    background: #ffffff;
    border-bottom: 1px solid #e8eef5;
    border-top-left-radius: {inner}px;
    border-top-right-radius: {inner}px;
}}
#ShellHeaderText {{
    font-size: 14px; font-weight: bold; color: #1f3a56;
}}
#ShellFooter {{
    background: {body}; color: #9aa7b4; font-size: 11px;
    border-bottom-left-radius: {inner}px;
    border-bottom-right-radius: {inner}px;
}}
QTextBrowser {{
    background: {body}; border: 1px solid #e1eaf3;
    border-radius: 8px;
}}
QTextBrowser {{
    selection-background-color: #2F7BF6; selection-color: #ffffff;
}}
QScrollBar:vertical {{ width: 8px; background: transparent; margin: 2px; }}
QScrollBar::handle:vertical {{
    background: #c2d4e6; border-radius: 4px; min-height: 24px;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: transparent; }}
""".format(body=BODY_BG, border=BORDER, inner=INNER_RADIUS)


class ShellDialog(QDialog):
    """统一样式的无边框圆角弹窗；正文高度随 HTML 内容自适应。"""

    def __init__(self, title: str, width: int, close_tip: str = "关闭", parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint, True)
        # 透明窗口 + 自绘抗锯齿圆角：倒角圆滑，四边描边完整且明显
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setModal(False)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, False)
        self.setFixedWidth(width)
        self.setStyleSheet(STYLE)
        self._drag_pos = None
        self._fitted = False

        from ui.appicon import app_icon
        self.setWindowIcon(app_icon())

        outer = QVBoxLayout(self)
        # 留出边框宽度，让自绘的实线描边在四边与倒角处完整露出
        outer.setContentsMargins(BORDER_WIDTH, BORDER_WIDTH, BORDER_WIDTH, BORDER_WIDTH)
        outer.setSpacing(0)

        # 白色标头：辰光 logo + 标题 + 关闭按钮
        header = QWidget(self)
        header.setObjectName("ShellHeader")
        header.setFixedHeight(44)
        hl = QHBoxLayout(header)
        hl.setContentsMargins(14, 0, 8, 0)
        hl.setSpacing(8)

        logo = QLabel(header)
        pix = QPixmap(config.resource_path(os.path.join("assets", "logo_h.png")))
        if not pix.isNull():
            logo.setPixmap(pix.scaledToHeight(
                20, Qt.TransformationMode.SmoothTransformation))
        else:
            logo.setText("辰光")
            logo.setStyleSheet(
                "font-size:16px;font-weight:bold;color:#e0343c;")
        hl.addWidget(logo)

        self._title = QLabel(title, header)
        self._title.setObjectName("ShellHeaderText")
        hl.addWidget(self._title)
        hl.addStretch(1)

        close = QPushButton(header)
        close.setFixedSize(30, 30)
        close.setCursor(Qt.CursorShape.PointingHandCursor)
        close.setToolTip(close_tip)
        close.setIcon(mdl2_icon("E711"))
        close.setIconSize(QSize(16, 16))
        close.clicked.connect(self.hide)
        close.setStyleSheet(
            "QPushButton { background:transparent; border:none; border-radius:5px; }"
            "QPushButton:hover { background:#eaf0f7; }")
        hl.addWidget(close)
        outer.addWidget(header)
        self._header = header

        # 正文卡片
        body = QFrame(self)
        body.setObjectName("ShellBody")
        bl = QVBoxLayout(body)
        bl.setContentsMargins(14, 10, 14, 12)
        bl.setSpacing(0)
        self._browser = QTextBrowser(body)
        self._browser.setOpenExternalLinks(True)
        self._browser.setViewportMargins(8, 6, 8, 6)
        bl.addWidget(self._browser, 1)
        outer.addWidget(body, 1)
        self._body = body

        footer = QLabel(FOOTER_TEXT, self)
        footer.setObjectName("ShellFooter")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setFixedHeight(30)
        outer.addWidget(footer)
        self._footer = footer

    # ---------- 内容 ----------

    def set_title(self, title: str):
        self._title.setText(title)

    def set_html(self, html: str):
        self._browser.setHtml(html)
        self._fitted = False
        if self.isVisible():
            QTimer.singleShot(0, self.fit_to_content)

    def fit_to_content(self):
        """按正文所需高度调整窗口；最高 800px，超出部分用滚动条展示。"""
        if not self.isVisible():
            return
        doc = self._browser.document()
        doc.setTextWidth(max(240, self._browser.viewport().width() - 2))
        content_h = int(doc.size().height()) + 28
        screen = QApplication.primaryScreen().availableGeometry()
        max_h = max(360, min(800, screen.height() - 40))
        # 用当前窗口与浏览器的高度差推算固定开销（标头、页脚、内外边距），
        # 比写死数值更可靠；改变内容边距时也能自动适配。
        chrome = max(1, self.height() - self._browser.height())
        max_body = max(180, max_h - chrome)
        body_h = min(content_h, max_body)
        self._browser.setFixedHeight(body_h)
        self.setMinimumHeight(0)
        self.setMaximumHeight(max_h)
        self.setMinimumHeight(0)
        self.adjustSize()
        self.setMaximumHeight(max_h)
        self._fitted = True

    # ---------- 圆角与拖动 ----------

    def paintEvent(self, event):
        # 自绘外壳：抗锯齿圆角填充 + 实线描边。
        # 不调用 super().paintEvent()，避免样式表再画一层矩形背景盖住圆角；
        # 也不用 QRegion 多边形遮罩，彻底消除倒角处的像素锯齿。
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        half = BORDER_WIDTH / 2.0
        rect = QRectF(self.rect()).adjusted(half, half, -half, -half)
        path = QPainterPath()
        path.addRoundedRect(rect, RADIUS - half, RADIUS - half)
        painter.fillPath(path, QColor(BODY_BG))
        pen = QPen(QColor(BORDER))
        pen.setWidthF(BORDER_WIDTH)
        painter.setPen(pen)
        painter.drawPath(path)
        painter.end()

    def showEvent(self, event):
        super().showEvent(event)
        if not self._fitted:
            QTimer.singleShot(0, self.fit_to_content)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = (event.globalPosition().toPoint()
                              - self.frameGeometry().topLeft())
            event.accept()

    def mouseMoveEvent(self, event):
        if self._drag_pos is not None and event.buttons() & Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()

    def mouseReleaseEvent(self, event):
        self._drag_pos = None
        super().mouseReleaseEvent(event)
