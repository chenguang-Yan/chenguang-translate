# -*- coding: utf-8 -*-
"""主设置界面：参考有道词典设置面板（查询框 + 历史 + 勾选式选项）"""
import os

from PyQt6.QtCore import (
    Qt, QCoreApplication, QEvent, QRect, QRectF, QSize, QTimer,
)
from PyQt6.QtGui import (
    QColor, QCursor, QIcon, QPainter, QPen, QPainterPath, QPixmap,
)
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QCheckBox, QComboBox, QListWidget, QListWidgetItem,
    QFrame, QGridLayout, QMessageBox, QFormLayout,
)

import config
from core import autostart, detector, translator
from ui.icons import mdl2_icon
from ui.tray import make_icon
from ui.help_window import HelpWindow
from ui.credential_help import CredentialGuideDialog

# 圆角外壳：与弹窗一致，用透明窗口 + paintEvent 自绘抗锯齿圆角和实线描边，
# 避免多边形遮罩在倒角处产生锯齿。配色沿用主界面原有的浅灰蓝。
WINDOW_BG = "#f4f7fb"
WINDOW_BORDER = "#d3dde8"
WINDOW_RADIUS = 12
WINDOW_BORDER_WIDTH = 1
INNER_RADIUS = WINDOW_RADIUS - 1

STYLE = """
QMainWindow { background: transparent; border: none; }
#TitleBar {
    background: #ffffff; border-bottom: 1px solid #e3eaf2;
    border-top-left-radius: 11px; border-top-right-radius: 11px;
}
#TitleText { font-size: 13px; font-weight: bold; color: #23303d; }
#Brand { font-size: 20px; font-weight: bold; color: #e0343c; }
#BrandSub { font-size: 20px; font-weight: bold; color: #333; }
#Copyright { font-size: 11px; color: #9aa7b4; }
#ConnWarn { color: #e0343c; font-size: 12px; }
#Hint { font-size: 11px; color: #8a97a5; }
QPushButton#WinBtn, QPushButton#HelpBtn, QPushButton#MinBtn, QPushButton#WinClose {
    background: transparent; border: none; color: #6b7c8d;
    font-size: 14px; padding: 0; border-radius: 4px;
}
QPushButton#WinBtn:hover, QPushButton#HelpBtn:hover,
QPushButton#MinBtn:hover, QPushButton#WinClose:hover {
    background: #eaf0f7; color: #23303d;
}
QPushButton#WinBtn:checked { background: #e3f0ff; color: #2f6fae; }
#SectionTitle { color: #4a90d9; font-weight: bold; font-size: 13px; padding-left: 10px; }
#SectionBody { background: #fff; border: 1px solid #dde5ee; border-radius: 8px; }
QLineEdit {
    background: #fff; border: 1px solid #c9d4e0; border-radius: 6px; padding: 4px 8px;
}
QLineEdit:focus { border-color: #4a90d9; }
/* 下拉框：高度贴近字体行高，右侧留出自绘箭头空间 */
QComboBox {
    background: #fff; border: 1px solid #c9d4e0; border-radius: 6px;
    padding: 1px 20px 1px 8px; min-height: 20px; max-height: 20px;
}
QComboBox:hover { border-color: #8fb8e0; }
QComboBox:focus { border-color: #4a90d9; }
QComboBox::drop-down { border: none; width: 18px; }
QComboBox::down-arrow { image: none; width: 0; height: 0; }
QComboBox QAbstractItemView {
    background: #fff; border: 1px solid #c9d4e0; border-radius: 6px;
    selection-background-color: #e3f0ff; selection-color: #1f3a56;
    outline: none; padding: 2px;
}
QComboBox QAbstractItemView::item { min-height: 20px; padding: 2px 6px; }
QCheckBox { spacing: 6px; }
QPushButton { background: #4a90d9; color: #fff; border: none; border-radius: 6px; padding: 5px 14px; }
QPushButton:hover { background: #3d7fc4; }
QPushButton#QueryBtn { font-size: 14px; padding: 5px 20px; }
QPushButton#Retry {
    background: transparent; border: none; color: #4a90d9;
    font-size: 12px; padding: 0 2px; text-decoration: underline;
}
QPushButton#Retry:hover { color: #2f6fae; }
QPushButton#Ghost {
    background: #fff; color: #3f5a75; border: 1px solid #c9d4e0;
    padding: 4px 12px; font-size: 12px;
}
QPushButton#Ghost:hover { background: #eef4fb; border-color: #8fb8e0; }
QPushButton#GuideHelp {
    background: transparent; color: #4a90d9; border: none;
    font-size: 12px; padding: 0 2px; text-decoration: underline;
}
QPushButton#GuideHelp:hover { color: #2f6fae; }
QPushButton#MoreSettings {
    background: transparent; color: #4a90d9; border: none;
    font-size: 12px; padding: 0 2px;
}
QPushButton#MoreSettings:hover { color: #2f6fae; }
QListWidget { background: #fff; border: 1px solid #dde5ee; border-radius: 6px; }
"""

HOTKEY_LABELS = {"f4": "F4", "f9": "F9", "ctrl": "Ctrl", "alt": "Alt", "ctrl+shift+t": "Ctrl+Shift+T"}
# 查询历史显示条数可选项；0 = 不显示（不保存）查询历史
HISTORY_LIMITS = (0, 5, 10, 15, 30)
# 弹窗自动关闭秒数可选项；0 = 不自动关闭
AUTO_CLOSE_OPTIONS = (0, 1, 2, 3, 5, 10, 20, 30, 60, 120, 180, 300)
# 划词灵敏度：鼠标松开与按下之间的位移阈值（像素）。越小越容易触发
SENSITIVITY = (
    (1, "极宽松（几乎不动也触发）"),
    (2, "宽松（轻微拖动即触发）"),
    (4, "标准"),
    (10, "严格（明显拖动才触发）"),
)


class StyledComboBox(QComboBox):
    """自绘下拉箭头的下拉框：全界面统一 24px 高、圆角风格"""

    def __init__(self, parent=None, width: int = 0):
        super().__init__(parent)
        self.setFixedHeight(24)
        if width:
            self.setFixedWidth(width)
        self.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)

    def paintEvent(self, event):
        super().paintEvent(event)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        pen = QPen(QColor("#5A6B7C"))
        pen.setWidthF(1.6)
        p.setPen(pen)
        x = self.width() - 11
        y = self.height() // 2 - 2
        p.drawLine(x - 4, y, x, y + 4)
        p.drawLine(x, y + 4, x + 4, y)
        p.end()


def fit_combo_width(combo: QComboBox, extra: int = 48) -> None:
    """按当前候选文字计算固定宽度，保持与选项设置下拉框同高同款。"""
    fm = combo.fontMetrics()
    text_w = max((fm.horizontalAdvance(combo.itemText(i))
                  for i in range(combo.count())), default=0)
    combo.setFixedWidth(text_w + extra)


class SectionBox(QWidget):
    """统一区域样式：蓝色标题 + 白色内容卡片，标题与卡片间距固定 2px。"""

    def __init__(self, title: str, parent=None):
        super().__init__(parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(2)

        self.title_label = QLabel(title)
        self.title_label.setObjectName("SectionTitle")
        lay.addWidget(self.title_label)

        self.body = QFrame()
        self.body.setObjectName("SectionBody")
        lay.addWidget(self.body, 1)

        self.body_layout = QVBoxLayout(self.body)
        self.body_layout.setContentsMargins(10, 10, 10, 10)
        self.body_layout.setSpacing(8)


def _eye_icon(visible: bool) -> QIcon:
    """眼睛图标：明文=睁眼；密文=带斜杠的眼睛，两种状态一眼可辨。"""
    size = 16
    pm = QPixmap(size, size)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    color = QColor("#5E86AA")
    pen = QPen(color)
    pen.setWidthF(1.2)
    p.setPen(pen)
    p.setBrush(Qt.BrushStyle.NoBrush)
    # 眼眶：两个二次贝塞尔拼成的 almond 形
    path = QPainterPath()
    path.moveTo(1.5, 8)
    path.quadTo(8, 1.6, 14.5, 8)
    path.quadTo(8, 14.4, 1.5, 8)
    p.drawPath(path)
    # 瞳孔
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(color)
    p.drawEllipse(QRectF(6.4, 5.6, 3.2, 3.2))
    if not visible:
        # 斜杠：表示当前隐藏
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(pen)
        p.drawLine(2, 14, 14, 2)
    p.end()
    return QIcon(pm)


class SecretLineEdit(QLineEdit):
    """密钥/账号输入框：默认以圆点显示，眼睛图标画在文本框内最右侧。

    直接继承 QLineEdit，保留原生 text()/setText()/textChanged()，
    加载、保存与签名逻辑无需改动；右侧预留文字边距，避免内容与图标重叠。
    """

    EYE_WIDTH = 30

    def __init__(self, placeholder: str = "", parent=None):
        super().__init__(parent)
        self.setEchoMode(QLineEdit.EchoMode.Password)
        self.setPlaceholderText(placeholder)
        self.setTextMargins(6, 0, self.EYE_WIDTH, 0)
        self._visible = False
        self._hover_eye = False
        self.setToolTip("点击右侧眼睛图标显示内容")

    def _eye_rect(self) -> QRect:
        return QRect(self.width() - self.EYE_WIDTH, 0, self.EYE_WIDTH, self.height())

    def paintEvent(self, event):
        super().paintEvent(event)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        if self._hover_eye:
            p.fillRect(self._eye_rect(), QColor("#eef4fb"))
        side = min(16, self.height() - 6)
        icon_rect = QRect(
            self.width() - side - 7, (self.height() - side) // 2, side, side)
        _eye_icon(self._visible).paint(p, icon_rect)
        p.end()

    def mousePressEvent(self, event):
        if self._eye_rect().contains(event.position().toPoint()):
            self.toggle_visible()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        inside = self._eye_rect().contains(event.position().toPoint())
        if inside != self._hover_eye:
            self._hover_eye = inside
            self.setCursor(Qt.CursorShape.PointingHandCursor
                           if inside else Qt.CursorShape.IBeamCursor)
            self.update()
        super().mouseMoveEvent(event)

    def leaveEvent(self, event):
        if self._hover_eye:
            self._hover_eye = False
            self.unsetCursor()
            self.update()
        super().leaveEvent(event)

    def toggle_visible(self):
        self._visible = not self._visible
        self.setEchoMode(
            QLineEdit.EchoMode.Normal if self._visible else QLineEdit.EchoMode.Password)
        self.setToolTip("点击右侧眼睛图标隐藏内容" if self._visible
                        else "点击右侧眼睛图标显示内容")
        self.update()

    def isVisiblePassword(self) -> bool:
        """测试辅助：当前是否明文显示。"""
        return self._visible


class TitleBar(QWidget):
    """自定义标头：辰光 logo + 「划词翻译」，可拖动窗口，右侧帮助 / 最小化 / 关闭"""

    def __init__(self, title: str, window: QWidget, help_callback=None,
                 pin_callback=None, pinned: bool = False):
        super().__init__(window)
        self.setObjectName("TitleBar")
        self.setFixedHeight(38)
        self._window = window
        self._drag_pos = None
        self._pin_callback = pin_callback

        lay = QHBoxLayout(self)
        lay.setContentsMargins(10, 0, 6, 0)
        lay.setSpacing(6)

        logo = QLabel()
        pix = QPixmap(config.resource_path(os.path.join("assets", "logo.png")))
        if not pix.isNull():
            # 高度 24px 等比缩放，透明底
            logo.setPixmap(pix.scaledToHeight(24, Qt.TransformationMode.SmoothTransformation))
        else:
            logo.setText("辰光")
            logo.setObjectName("Brand")
        lay.addWidget(logo)

        text = QLabel(title)
        text.setObjectName("TitleText")
        lay.addWidget(text)
        lay.addStretch(1)

        # 置顶入口（帮助左侧）：勾选状态由配置恢复；置顶时换成斜杠图钉
        self._pin_btn = QPushButton()
        self._pin_btn.setObjectName("WinBtn")
        self._pin_btn.setFixedSize(28, 28)
        self._pin_btn.setIconSize(QSize(16, 16))
        self._pin_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._pin_btn.setCheckable(True)
        self._pin_btn.setChecked(bool(pinned))
        self._pin_btn.toggled.connect(self._on_pin_toggled)
        self._sync_pin_appearance(bool(pinned))
        lay.addWidget(self._pin_btn)

        # 帮助入口（右上角）：点击打开使用帮助
        btn_help = QPushButton()
        btn_help.setObjectName("HelpBtn")
        btn_help.setFixedSize(28, 28)
        btn_help.setIcon(mdl2_icon("E897"))
        btn_help.setIconSize(QSize(16, 16))
        btn_help.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_help.setToolTip("使用帮助")
        if callable(help_callback):
            btn_help.clicked.connect(help_callback)
        else:
            btn_help.hide()
        lay.addWidget(btn_help)

        btn_min = QPushButton()
        btn_min.setObjectName("MinBtn")
        btn_min.setFixedSize(28, 28)
        btn_min.setIcon(mdl2_icon("E76F"))
        btn_min.setIconSize(QSize(16, 16))
        btn_min.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_min.setToolTip("最小化")
        btn_min.clicked.connect(self._window.showMinimized)
        lay.addWidget(btn_min)

        btn_close = QPushButton()
        btn_close.setObjectName("WinClose")
        btn_close.setFixedSize(28, 28)
        btn_close.setIcon(mdl2_icon("E711"))
        btn_close.setIconSize(QSize(16, 16))
        btn_close.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_close.setToolTip("关闭（程序继续在后台运行）")
        btn_close.clicked.connect(self._window.close)
        lay.addWidget(btn_close)

    def _sync_pin_appearance(self, pinned: bool):
        """未置顶=图钉 E8BE，已置顶=斜杠图钉 E77A（取消置顶）。"""
        self._pin_btn.setIcon(mdl2_icon("E77A" if pinned else "E8BE"))
        self._pin_btn.setToolTip("取消置顶" if pinned else "置顶窗口")

    def _on_pin_toggled(self, checked: bool):
        self._sync_pin_appearance(checked)
        if callable(self._pin_callback):
            self._pin_callback(checked)

    def set_pinned(self, pinned: bool):
        """同步置顶按钮外观（不触发回调）。"""
        self._pin_btn.blockSignals(True)
        self._pin_btn.setChecked(bool(pinned))
        self._pin_btn.blockSignals(False)
        self._sync_pin_appearance(bool(pinned))

    # 拖动窗口（无边框窗口需要自己实现）
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self._window.frameGeometry().topLeft()
            self.setCursor(QCursor(Qt.CursorShape.SizeAllCursor))
            event.accept()

    def mouseMoveEvent(self, event):
        if self._drag_pos is not None and event.buttons() & Qt.MouseButton.LeftButton:
            self._window.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()

    def mouseReleaseEvent(self, event):
        self._drag_pos = None
        self.unsetCursor()
        super().mouseReleaseEvent(event)


class SettingsWindow(QMainWindow):
    def __init__(self, query_callback=None):
        """
        query_callback: callable(text) — 主界面手动查词时回调（由 main 接管渲染弹窗）
        """
        super().__init__()
        self.query_callback = query_callback
        self._log_viewer = None
        self._help_window = None
        self._guide_dialog = None
        # 翻译源配置变动后延迟重测连通性（避免每敲一个字符就请求一次）
        self._recheck_timer = QTimer(self)
        self._recheck_timer.setSingleShot(True)
        self._recheck_timer.timeout.connect(self._on_recheck)
        # 无边框：标头由自定义 TitleBar 呈现（logo + 「划词翻译」）
        cfg = config.load()
        self._pinned = bool(cfg.get("window_pinned", False))
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint, True)
        # 透明窗口 + 自绘抗锯齿圆角：倒角圆滑，四边描边完整且明显
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        if self._pinned:
            self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True)
        self.setWindowTitle(config.APP_NAME)
        self.setMinimumWidth(460)
        self.setStyleSheet(STYLE)
        from ui.appicon import app_icon
        self.setWindowIcon(app_icon())
        self._build_ui()
        self._load_to_ui()
        self._apply_more_settings(
            bool(config.load().get("more_settings_expanded", True)))

    # ---------- UI 构建 ----------

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        outer = QVBoxLayout(central)
        # 留出边框宽度，让自绘的实线描边在四边与倒角处完整露出
        outer.setContentsMargins(
            WINDOW_BORDER_WIDTH, WINDOW_BORDER_WIDTH,
            WINDOW_BORDER_WIDTH, WINDOW_BORDER_WIDTH)
        outer.setSpacing(0)
        self._title_bar = TitleBar(
            config.APP_NAME, self, help_callback=self.open_help,
            pin_callback=self._on_pin_changed, pinned=self._pinned)
        outer.addWidget(self._title_bar)

        content = QWidget()
        outer.addWidget(content, 1)
        root = QVBoxLayout(content)
        root.setContentsMargins(18, 14, 18, 14)
        root.setSpacing(10)

        query_row = QHBoxLayout()
        self.query_edit = QLineEdit()
        self.query_edit.setPlaceholderText("输入单词或短句，回车或点查询")
        self.query_edit.returnPressed.connect(self._on_query)
        self.query_btn = QPushButton("查询")
        self.query_btn.setObjectName("QueryBtn")
        self.query_btn.clicked.connect(self._on_query)
        query_row.addWidget(self.query_edit, 1)
        query_row.addWidget(self.query_btn)
        root.addLayout(query_row)

        # 查询历史
        hist_box = SectionBox("查询历史")
        self.history_list = QListWidget()
        # 固定历史框高度：不随历史条数增减而伸缩，保持主界面布局稳定
        self.history_list.setFixedHeight(90)
        self.history_list.itemClicked.connect(self._on_history_click)
        hist_box.body_layout.addWidget(self.history_list)
        root.addWidget(hist_box)

        # 更多设置：统一折叠/展开下面三个设置区，箭头放查询历史下方靠右
        row = QHBoxLayout()
        row.setContentsMargins(0, 0, 0, 0)
        row.addStretch(1)
        self.btn_more_settings = QPushButton("更多设置")
        self.btn_more_settings.setObjectName("MoreSettings")
        # 图标放在文字右侧，沿用原来「更多设置  ▲」的视觉位置
        self.btn_more_settings.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.btn_more_settings.setIconSize(QSize(12, 12))
        self.btn_more_settings.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_more_settings.clicked.connect(self._toggle_more_settings)
        row.addWidget(self.btn_more_settings)
        root.addLayout(row)

        # 选项设置
        opt = SectionBox("选项设置")
        grid = QGridLayout()
        grid.setVerticalSpacing(8)
        r = 0

        self.chk_auto = QCheckBox("划词翻译（选中后自动弹出）")
        grid.addWidget(self.chk_auto, r, 0, 1, 2); r += 1

        row = QHBoxLayout()
        row.setSpacing(9)
        self.chk_hotkey = QCheckBox("快捷键取词（按下")
        row.addWidget(self.chk_hotkey)
        row.addSpacing(2)
        self.cmb_hotkey = StyledComboBox()
        for k, label in HOTKEY_LABELS.items():
            self.cmb_hotkey.addItem(label, k)
        fit_combo_width(self.cmb_hotkey)
        row.addWidget(self.cmb_hotkey)
        row.addSpacing(2)
        row.addWidget(QLabel("键取词）"))
        row.addStretch(1)
        grid.addLayout(row, r, 0, 1, 2); r += 1

        row = QHBoxLayout()
        row.setSpacing(9)
        self.chk_pron = QCheckBox("自动朗读")
        row.addWidget(self.chk_pron)
        row.addSpacing(2)
        self.cmb_accent = StyledComboBox()
        self.cmb_accent.addItem("美", "us")
        self.cmb_accent.addItem("英", "uk")
        fit_combo_width(self.cmb_accent)
        row.addWidget(self.cmb_accent)
        row.addStretch(1)
        grid.addLayout(row, r, 0, 1, 2); r += 1

        # 翻译范围（放在自动朗读下一行）
        row = QHBoxLayout()
        row.setSpacing(9)
        row.addWidget(QLabel("翻译范围："))
        self.cmb_scope = StyledComboBox()
        for k in (config.SCOPE_EN, config.SCOPE_ZH, config.SCOPE_BOTH):
            self.cmb_scope.addItem(config.TRANSLATE_SCOPES[k], k)
        fit_combo_width(self.cmb_scope)
        self.cmb_scope.setToolTip(
            "决定划选到的哪些内容会被翻译，未命中的内容仍然弹窗，只显示原文并带复制按钮：\n"
            "· 仅翻译英文：只翻译纯英文内容（含中文的一律不翻译）；\n"
            "· 仅翻译中文：只翻译含中文的内容，英文不翻译；\n"
            "· 中英文均翻译：含英文或中文都翻译（其它语言仍不翻译）。")
        row.addWidget(self.cmb_scope)
        row.addStretch(1)
        grid.addLayout(row, r, 0, 1, 2); r += 1

        row = QHBoxLayout()
        row.setSpacing(9)
        row.addWidget(QLabel("查询历史显示条数："))
        self.cmb_hist = StyledComboBox()
        for n in HISTORY_LIMITS:
            self.cmb_hist.addItem("不显示" if n == 0 else str(n), n)
        fit_combo_width(self.cmb_hist)
        self.cmb_hist.setToolTip("选择「不显示」后不再保存或展示查询历史")
        row.addWidget(self.cmb_hist)
        btn_clear = QPushButton("清空")
        btn_clear.clicked.connect(self._clear_history)
        row.addWidget(btn_clear)
        row.addStretch(1)
        grid.addLayout(row, r, 0, 1, 2); r += 1

        # 划词灵敏度（放在选项设置区域底部）
        row = QHBoxLayout()
        row.setSpacing(9)
        row.addWidget(QLabel("划词灵敏度："))
        self.cmb_sens = StyledComboBox()
        for value, label in SENSITIVITY:
            self.cmb_sens.addItem(label, value)
        fit_combo_width(self.cmb_sens)
        self.cmb_sens.setToolTip(
            "鼠标划选时，松开位置与按下位置之间的位移阈值。\n"
            "若日志里出现「位移不足，未触发取词」，请改为「极宽松」或「宽松」；\n"
            "若单击空白处也会弹窗，请改为「严格」。")
        row.addWidget(self.cmb_sens)
        row.addStretch(1)
        grid.addLayout(row, r, 0, 1, 2); r += 1
        opt.body_layout.addLayout(grid)
        root.addWidget(opt)

        # 系统
        sys_g = SectionBox("系统")
        sy = sys_g.body_layout

        row = QHBoxLayout()
        row.setSpacing(9)
        row.addWidget(QLabel("弹窗自动关闭时间："))
        self.cmb_auto_close = StyledComboBox()
        for n in AUTO_CLOSE_OPTIONS:
            self.cmb_auto_close.addItem(str(n), n)
        fit_combo_width(self.cmb_auto_close)
        self.cmb_auto_close.setToolTip("0 表示不自动关闭；其余为弹窗显示秒数")
        row.addWidget(self.cmb_auto_close)
        row.addWidget(QLabel("秒，默认 0（不自动关闭）"))
        row.addStretch(1)
        sy.addLayout(row)

        self.chk_tts_fallback = QCheckBox("短句朗读在线合成兜底（无音频时自动合成）")
        self.chk_tts_fallback.setToolTip(
            "有道在线发音只对已收录的短语有录音；开启后，短句无录音时改用微软神经语音合成朗读。")
        self.chk_tts_fallback.stateChanged.connect(lambda *_: self._save())
        sy.addWidget(self.chk_tts_fallback)
        self.chk_autostart = QCheckBox("开机自动启动")
        self.chk_autostart.stateChanged.connect(self._on_autostart)
        sy.addWidget(self.chk_autostart)
        self.chk_close_outside = QCheckBox("点击弹窗外部区域时关闭弹窗")
        self.chk_close_outside.stateChanged.connect(lambda *_: self._save())
        sy.addWidget(self.chk_close_outside)

        # 排查入口：内置日志窗口（避免用记事本打开 debug.log 时的重载干扰）
        row = QHBoxLayout()
        row.setSpacing(9)
        row.addWidget(QLabel("划词没反应时，可查看运行日志排查："))
        btn_log = QPushButton("查看运行日志")
        btn_log.setObjectName("Ghost")
        btn_log.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_log.clicked.connect(self.open_log)
        row.addWidget(btn_log)
        row.addStretch(1)
        sy.addLayout(row)
        root.addWidget(sys_g)

        # 翻译源（放在系统设置之后，最底部）
        self.source_box = self._build_source_group()
        root.addWidget(self.source_box)
        self._collapsible_widgets = [opt, sys_g, self.source_box]

        root.addStretch(1)

        # 底部版权标注
        copyright = QLabel("版权所有 © 辰光科技")
        copyright.setObjectName("Copyright")
        copyright.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(copyright)

    # ---------- 标题栏置顶 ----------

    def _set_native_topmost(self, pinned: bool) -> bool:
        """用 Win32 SetWindowPos 切换置顶，只改 Z 序，不动窗口样式。

        透明无边框窗口（WA_TranslucentBackground）用 QWindow.setFlag() 改置顶时，
        Windows 会重建 WS_EX_LAYERED 样式，窗口内容整块消失，要等下一次重绘
        （点屏幕其他地方）才显示。SetWindowPos 不重建样式，无闪烁也不消失。
        """
        try:
            import ctypes
            from ctypes import wintypes
            user32 = ctypes.windll.user32
            user32.SetWindowPos.argtypes = [
                wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int,
                ctypes.c_int, ctypes.c_int, wintypes.UINT,
            ]
            user32.SetWindowPos.restype = wintypes.BOOL
            flags = (0x0001  # SWP_NOSIZE
                     | 0x0002  # SWP_NOMOVE
                     | 0x0010  # SWP_NOACTIVATE
                     | 0x0040)  # SWP_SHOWWINDOW
            return bool(user32.SetWindowPos(
                wintypes.HWND(int(self.winId())),
                wintypes.HWND(-1 if pinned else -2),  # HWND_TOPMOST / NOTOPMOST
                0, 0, 0, 0, flags))
        except Exception:
            return False

    def _on_pin_changed(self, pinned: bool):
        """标题栏图钉：立即置顶/取消置顶，并写入配置供下次打开恢复。"""
        self._pinned = bool(pinned)
        if not self._set_native_topmost(self._pinned):
            # 非 Windows 或 API 不可用时的兜底；透明窗口仍用 setFlag 可能会
            # 整块消失，所以随后强制 show + raise 触发重绘。
            handle = self.windowHandle()
            if handle is not None:
                handle.setFlag(Qt.WindowType.WindowStaysOnTopHint, self._pinned)
                if self.isVisible():
                    handle.show()
                    self.raise_()
                    self.activateWindow()
            else:
                self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, self._pinned)
        config.update(window_pinned=self._pinned)

    # ---------- 更多设置折叠 ----------

    def _toggle_more_settings(self):
        expanded = not bool(config.load().get("more_settings_expanded", True))
        self._apply_more_settings(expanded)
        config.update(more_settings_expanded=expanded)

    def _apply_more_settings(self, expanded: bool):
        for widget in getattr(self, "_collapsible_widgets", []):
            widget.setVisible(bool(expanded))
        self.btn_more_settings.setText("更多设置")
        self.btn_more_settings.setIcon(
            mdl2_icon("E70E" if expanded else "E70D", 13))
        self.btn_more_settings.setToolTip("收起设置" if expanded else "展开设置")
        self._refit_height()

    def _refit_height(self):
        """折叠/展开后让窗口整体跟随内容收缩，不留空白。"""
        # Qt 会把首次 show() 时的 minimumSizeHint 固化成 minimumHeight，且
        # 子控件可见性变化后布局请求要排队处理；只靠 QTimer(0) 可能读到旧的
        # sizeHint，连续折叠时就会卡在展开态高度。这里先同步把排队的布局请求
        # 处理掉、失效并重算布局，再 adjustSize()；若尺寸仍不一致再延迟兜底。
        self._refit_gen = getattr(self, "_refit_gen", 0) + 1
        self._do_refit_height(self._refit_gen)
        # 有些可见性变化（如接口提示 hide()）产生的布局事件排在后面，
        # 本轮 adjustSize() 读到的仍是旧 sizeHint；无条件补一次延迟重试，
        # 由 _refit_gen 代次保证只有最新状态生效。
        QTimer.singleShot(
            0, lambda g=self._refit_gen: self._do_refit_height(g, 1))

    def _do_refit_height(self, gen: int, attempt: int = 0):
        # 连续快速点击时只让最后一次重算生效，避免旧状态把窗口尺寸改回去
        if gen != getattr(self, "_refit_gen", 0) or not self.isVisible():
            return
        self.setMinimumHeight(0)
        QCoreApplication.sendPostedEvents(None, QEvent.Type.LayoutRequest)
        central = self.centralWidget()
        if central is not None and central.layout() is not None:
            central.layout().invalidate()
            central.layout().activate()
        if self.layout() is not None:
            self.layout().invalidate()
            self.layout().activate()
        self.adjustSize()
        target = self.sizeHint().height()
        if abs(self.height() - target) > 2 and attempt < 4:
            QTimer.singleShot(
                0, lambda g=gen, n=attempt + 1: self._do_refit_height(g, n))

    # ---------- 凭据可见性：仅当前查看有效 ----------

    def _reset_secret_visibility(self):
        for edit in (self.ed_youdao_key, self.ed_youdao_secret,
                     self.ed_baidu_appid, self.ed_baidu_secret,
                     self.ed_google_key):
            if getattr(edit, "_visible", False):
                edit.toggle_visible()

    def paintEvent(self, event):
        # 自绘外壳：抗锯齿圆角填充 + 实线描边，与弹窗外壳同一套做法。
        # 不调用 super().paintEvent()，避免样式表再画一层矩形背景盖住圆角。
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        half = WINDOW_BORDER_WIDTH / 2.0
        rect = QRectF(self.rect()).adjusted(half, half, -half, -half)
        path = QPainterPath()
        path.addRoundedRect(rect, WINDOW_RADIUS - half, WINDOW_RADIUS - half)
        painter.fillPath(path, QColor(WINDOW_BG))
        pen = QPen(QColor(WINDOW_BORDER))
        pen.setWidthF(WINDOW_BORDER_WIDTH)
        painter.setPen(pen)
        painter.drawPath(path)
        painter.end()

    def showEvent(self, event):
        super().showEvent(event)
        # 每次打开主界面都恢复密文，不记住眼睛图标状态
        self._reset_secret_visibility()
        # 首次显示时按已保存的折叠状态确定窗口高度
        if not getattr(self, "_refit_shown", False):
            self._refit_shown = True
            self._refit_height()

    # ---------- 翻译源 ----------

    def _build_source_group(self) -> SectionBox:
        box = SectionBox("翻译源")
        lay = box.body_layout

        row = QHBoxLayout()
        row.setSpacing(9)
        row.addWidget(QLabel("翻译引擎："))
        # 自适应宽度，行高与内边距沿用选项设置中的 StyledComboBox
        self.cmb_source = StyledComboBox()
        for key, name in translator.SOURCES.items():
            self.cmb_source.addItem(name, key)
        fit_combo_width(self.cmb_source)
        self.cmb_source.setToolTip(
            "有道翻译为默认引擎，需自行填写 appKey / appSecret；\n"
            "其他引擎需自行申请并填写对应的 API 信息。\n"
            "所有凭据统一保存在程序目录下的 config.json。")
        row.addWidget(self.cmb_source)
        # 文字入口：点击弹出当前引擎的凭据获取教程
        btn_guide = QPushButton("获取配置教程")
        btn_guide.setObjectName("GuideHelp")
        btn_guide.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_guide.setToolTip("如何获取该翻译引擎的凭据？")
        btn_guide.clicked.connect(self._show_credential_guide)
        row.addWidget(btn_guide)
        row.addStretch(1)
        lay.addLayout(row)

        self.src_panels = {}

        # 有道翻译（凭据与其它引擎一样，统一存放在 config.json）
        p = QWidget()
        fl = QFormLayout(p)
        fl.setContentsMargins(0, 0, 0, 0)
        fl.setSpacing(6)
        self.ed_youdao_key = SecretLineEdit("appKey")
        self.ed_youdao_secret = SecretLineEdit("appSecret")
        fl.addRow("appKey：", self.ed_youdao_key)
        fl.addRow("secret：", self.ed_youdao_secret)
        self.src_panels["youdao"] = p
        lay.addWidget(p)

        # 百度翻译
        p = QWidget()
        fl = QFormLayout(p)
        fl.setContentsMargins(0, 0, 0, 0)
        fl.setSpacing(6)
        self.ed_baidu_appid = SecretLineEdit("APP ID")
        self.ed_baidu_secret = SecretLineEdit("密钥")
        fl.addRow("APP ID：", self.ed_baidu_appid)
        fl.addRow("密钥：", self.ed_baidu_secret)
        self.src_panels["baidu"] = p
        lay.addWidget(p)

        # 谷歌翻译
        p = QWidget()
        fl = QFormLayout(p)
        fl.setContentsMargins(0, 0, 0, 0)
        fl.setSpacing(6)
        self.ed_google_key = SecretLineEdit("API 密钥")
        fl.addRow("API 密钥：", self.ed_google_key)
        self.src_panels["google"] = p
        lay.addWidget(p)

        # 接口返回信息（连接状态 + 重试）：放在翻译源区域最下面
        row = QHBoxLayout()
        row.setSpacing(6)
        self.btn_retry = QPushButton("重试")
        self.btn_retry.setObjectName("Retry")
        self.btn_retry.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_retry.setToolTip("重新检测翻译接口")
        self.btn_retry.hide()
        self.btn_retry.clicked.connect(self._on_retry)
        row.addWidget(self.btn_retry)
        self.lbl_conn = QLabel("")
        self.lbl_conn.setObjectName("ConnWarn")
        self.lbl_conn.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.lbl_conn.setWordWrap(True)
        self.lbl_conn.hide()
        row.addWidget(self.lbl_conn, 1)
        lay.addLayout(row)

        return box

    @staticmethod
    def _wrap(layout) -> QWidget:
        w = QWidget()
        w.setLayout(layout)
        return w

    def _sync_source_panel(self, *_):
        """只显示当前所选翻译源的配置项，切换引擎时凭据一律恢复密文"""
        key = self.cmb_source.currentData()
        for k, panel in self.src_panels.items():
            panel.setVisible(k == key)
        self._reset_secret_visibility()
        # 教程窗口若开着，切换引擎时同步切换教程
        dlg = getattr(self, "_guide_dialog", None)
        if dlg is not None and dlg.isVisible():
            dlg.show_guide(key)

    def _show_credential_guide(self):
        """「获取配置教程」：弹出当前翻译引擎的凭据获取教程"""
        key = self.cmb_source.currentData() or "youdao"
        if self._guide_dialog is None:
            self._guide_dialog = CredentialGuideDialog(self)
        self._guide_dialog.show_guide(key)

    def _source_signature(self) -> tuple:
        return (
            self.cmb_source.currentData(),
            self.ed_youdao_key.text(),
            self.ed_youdao_secret.text(),
            self.ed_baidu_appid.text(),
            self.ed_baidu_secret.text(),
            self.ed_google_key.text(),
        )

    # ---------- 数据加载 / 保存（即时生效） ----------

    def _load_to_ui(self):
        cfg = config.load()
        self.chk_auto.setChecked(cfg["auto_translate"])
        self.chk_hotkey.setChecked(cfg["hotkey_enabled"])
        idx = self.cmb_hotkey.findData(cfg["hotkey"])
        self.cmb_hotkey.setCurrentIndex(idx if idx >= 0 else 0)
        # 翻译范围：配置值不在候选内时回落到「仅翻译英文」
        scidx = self.cmb_scope.findData(
            config.normalize_scope(cfg.get("translate_scope")))
        self.cmb_scope.setCurrentIndex(
            scidx if scidx >= 0 else self.cmb_scope.findData(config.SCOPE_EN))
        self.chk_pron.setChecked(cfg["auto_pronounce"])
        idx = self.cmb_accent.findData(cfg["pronounce_accent"])
        self.cmb_accent.setCurrentIndex(idx if idx >= 0 else 0)
        # 划词灵敏度：配置值不在候选内时回落到标准
        sidx = self.cmb_sens.findData(int(cfg.get("drag_threshold", 4) or 4))
        self.cmb_sens.setCurrentIndex(sidx if sidx >= 0 else self.cmb_sens.findData(4))
        # 历史条数：配置值不在候选内时回落到 5
        hidx = self.cmb_hist.findData(int(cfg.get("history_limit", 5)))
        self.cmb_hist.setCurrentIndex(hidx if hidx >= 0 else self.cmb_hist.findData(5))
        # 翻译源
        sidx = self.cmb_source.findData(cfg.get("translate_source", "youdao"))
        self.cmb_source.setCurrentIndex(sidx if sidx >= 0 else 0)
        self.ed_youdao_key.setText(cfg.get("youdao_app_key", "") or "")
        self.ed_youdao_secret.setText(cfg.get("youdao_app_secret", "") or "")
        self.ed_baidu_appid.setText(cfg.get("baidu_appid", "") or "")
        self.ed_baidu_secret.setText(cfg.get("baidu_secret", "") or "")
        self.ed_google_key.setText(cfg.get("google_apikey", "") or "")
        self._sync_source_panel()
        self._src_sig = self._source_signature()

        # 自动关闭秒数：配置值不在候选中时回落到 0（不自动关闭）
        cidx = self.cmb_auto_close.findData(int(cfg.get("auto_close_seconds", 0) or 0))
        self.cmb_auto_close.setCurrentIndex(cidx if cidx >= 0 else 0)
        self.chk_tts_fallback.setChecked(cfg.get("tts_fallback", True))
        self.chk_autostart.setChecked(autostart.is_enabled())
        self.chk_close_outside.setChecked(cfg["close_on_outside_click"])
        self._refresh_history()
        self._sync_history_enabled()

        # 信号接在加载之后，避免初始化触发保存
        self.chk_auto.stateChanged.connect(lambda *_: self._save())
        self.chk_hotkey.stateChanged.connect(lambda *_: self._save())
        self.cmb_hotkey.currentIndexChanged.connect(lambda *_: self._save())
        self.cmb_scope.currentIndexChanged.connect(lambda *_: self._save())
        self.chk_pron.stateChanged.connect(lambda *_: self._save())
        self.cmb_accent.currentIndexChanged.connect(lambda *_: self._save())
        self.cmb_sens.currentIndexChanged.connect(lambda *_: self._save())
        self.cmb_hist.currentIndexChanged.connect(self._on_hist_limit_changed)
        self.cmb_auto_close.currentIndexChanged.connect(lambda *_: self._save())
        # 翻译源
        self.cmb_source.currentIndexChanged.connect(
            lambda *_: (self._sync_source_panel(), self._save()))
        self.ed_youdao_key.textChanged.connect(lambda *_: self._save())
        self.ed_youdao_secret.textChanged.connect(lambda *_: self._save())
        self.ed_baidu_appid.textChanged.connect(lambda *_: self._save())
        self.ed_baidu_secret.textChanged.connect(lambda *_: self._save())
        self.ed_google_key.textChanged.connect(lambda *_: self._save())

    # ---------- 数值控件读取 ----------

    def _auto_close_value(self) -> int:
        """读取自动关闭秒数；不在候选中按 0（不自动关闭）处理"""
        v = self.cmb_auto_close.currentData()
        return int(v) if v is not None else 0

    def _scope_value(self) -> str:
        """读取翻译范围；下拉数据异常时回落到「仅翻译英文」"""
        return config.normalize_scope(self.cmb_scope.currentData())

    def _hist_limit_value(self) -> int:
        v = self.cmb_hist.currentData()
        return int(v) if v is not None else 5

    def _on_hist_limit_changed(self, *_):
        self._sync_history_enabled()
        self._save()
        self._refresh_history()

    def _sync_history_enabled(self):
        """0 = 不显示查询历史：历史列表与清空按钮置灰"""
        disabled = self._hist_limit_value() <= 0
        self.history_list.setEnabled(not disabled)
        self.history_list.setStyleSheet(
            "color:#9aa7b4;background:#f7f9fb;" if disabled else "")

    def _save(self):
        cfg = config.update(
            auto_translate=self.chk_auto.isChecked(),
            hotkey_enabled=self.chk_hotkey.isChecked(),
            hotkey=self.cmb_hotkey.currentData(),
            translate_scope=self._scope_value(),
            drag_threshold=self.cmb_sens.currentData() or 4,
            auto_pronounce=self.chk_pron.isChecked(),
            pronounce_accent=self.cmb_accent.currentData(),
            tts_fallback=self.chk_tts_fallback.isChecked(),
            history_limit=self._hist_limit_value(),
            auto_close_seconds=self._auto_close_value(),
            close_on_outside_click=self.chk_close_outside.isChecked(),
            autostart=self.chk_autostart.isChecked(),
            translate_source=self.cmb_source.currentData() or "youdao",
            youdao_app_key=self.ed_youdao_key.text(),
            youdao_app_secret=self.ed_youdao_secret.text(),
            baidu_appid=self.ed_baidu_appid.text(),
            baidu_secret=self.ed_baidu_secret.text(),
            google_apikey=self.ed_google_key.text(),
        )
        if hasattr(self, "on_config_changed") and callable(self.on_config_changed):
            self.on_config_changed(cfg)
        # 翻译源/凭据发生变化 → 延迟重新检测连通性
        sig = self._source_signature()
        if sig != getattr(self, "_src_sig", None):
            self._src_sig = sig
            self._recheck_timer.start(1200)

    def _on_autostart(self, *_):
        ok = autostart.set_enabled(self.chk_autostart.isChecked())
        if not ok:
            QMessageBox.warning(self, "提示", "开机自启动设置失败（注册表写入被拒绝）。")
        self._save()

    # ---------- 接口连通状态（翻译源区域底部） ----------

    def set_connection_status(self, ok, msg: str = ""):
        """ok=True 连通（隐藏提示）；False 失败（红色）；None 检测中（灰色）"""
        if ok is None:
            self.lbl_conn.setStyleSheet("color:#8a97a5;font-size:12px;")
            self.lbl_conn.setText(msg or "正在检测接口…")
            self.lbl_conn.setToolTip("")
            self.lbl_conn.show()
            self.btn_retry.hide()
        elif ok:
            self.lbl_conn.clear()
            self.lbl_conn.setStyleSheet("")
            self.lbl_conn.setToolTip("")
            self.lbl_conn.hide()
            self.btn_retry.hide()
        else:
            detail = msg or "接口连接失败"
            self.lbl_conn.setStyleSheet("")
            self.lbl_conn.setText("⚠ " + detail)  # 翻译源区域较宽且已启用换行，显示完整信息
            self.lbl_conn.setToolTip(detail)
            self.lbl_conn.show()
            self.btn_retry.show()
        # 提示显示/隐藏会改变翻译源卡片高度，必须同步重算窗口高度，
        # 否则提示隐藏后卡片收缩、窗口仍停在旧高度，底部会空出一块。
        # _refit_height 内部会补一次延迟重试，覆盖布局请求滞后处理的情况。
        self._refit_height()

    def _on_retry(self):
        cb = getattr(self, "on_retry", None)
        if callable(cb):
            cb()

    def _on_recheck(self):
        """翻译源配置变动后自动重测连通性"""
        cb = getattr(self, "on_retry", None)
        if callable(cb):
            cb()

    # ---------- 运行日志窗口 ----------

    def open_log(self):
        if self._log_viewer is None:
            from ui.log_viewer import LogViewer

            self._log_viewer = LogViewer(self)
        self._log_viewer.show()
        self._log_viewer.raise_()
        self._log_viewer.activateWindow()

    def open_help(self):
        """打开使用帮助窗口（复用同一个实例）"""
        if self._help_window is None:
            self._help_window = HelpWindow(self)
        self._help_window.show_help()

    # ---------- 查询与历史 ----------

    def _on_query(self):
        text = detector.normalize(self.query_edit.text())
        if text and self.query_callback:
            self.query_callback(text)

    def _on_history_click(self, item: QListWidgetItem):
        text = item.text()
        self.query_edit.setText(text)
        if self.query_callback:
            self.query_callback(text)

    def refresh_history(self):
        self._refresh_history()

    def _refresh_history(self):
        self.history_list.clear()
        if self._hist_limit_value() <= 0:
            hint = QListWidgetItem("（已关闭：不显示查询历史）")
            hint.setFlags(Qt.ItemFlag.NoItemFlags)
            self.history_list.addItem(hint)
            return
        for h in config.load_history():
            self.history_list.addItem(QListWidgetItem(h["text"]))

    def _clear_history(self):
        config.clear_history()
        self._refresh_history()

    # ---------- 关闭=隐藏，后台常驻 ----------

    def closeEvent(self, event):
        event.ignore()
        self.hide()
