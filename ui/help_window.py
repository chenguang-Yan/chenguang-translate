# -*- coding: utf-8 -*-
"""应用内帮助窗口：基于现有功能的使用说明（纯文本 HTML，可滚动、可复制）"""
from ui.credential_help import GUIDES
from ui.dialog_shell import ShellDialog


# 帮助正文（HTML）。内容完全基于软件现有功能，便于用户对照操作。
_HELP_HTML_BASE = """
<style>
  body { font-family: "Microsoft YaHei UI", "Microsoft YaHei", sans-serif;
         color: #23303d; font-size: 13px; line-height: 1.75; margin: 0; }
  h1 { font-size: 20px; color: #1f3a56; margin: 2px 0 6px; }
  h2 { font-size: 15px; color: #2f6fae; margin: 22px 0 8px;
       border-left: 4px solid #4a90d9; padding-left: 10px; }
  h3 { font-size: 13px; color: #33506b; margin: 14px 0 5px; }
  p  { margin: 6px 0; }
  ul, ol { margin: 6px 0; padding-left: 24px; }
  li { margin: 4px 0; }
  a { color: #2f6fae; text-decoration: none; }
  a:hover { text-decoration: underline; }
  code { background: #eaf0f7; color: #1f3a56; padding: 1px 5px;
         border-radius: 4px; font-family: Consolas, "Courier New", monospace;
         font-size: 12px; }
  .tip { background: #fff6e6; border: 1px solid #ffe0a3; border-radius: 8px;
         padding: 9px 13px; margin: 10px 0; color: #7a5a16; }
  .key { display: inline-block; background: #eef4fb; border: 1px solid #c9d4e0;
         border-radius: 4px; padding: 0 6px; margin: 0 1px;
         font-family: Consolas, monospace; font-size: 12px; color: #2f6fae; }
  .divider { height: 1px; background: #e3eaf2; margin: 18px 0; }
  .foot { color: #9aa7b4; font-size: 11px; margin-top: 18px; }
  .guide { background: #f6faff; border: 1px solid #dbe7f4; border-radius: 8px;
           padding: 4px 14px 8px 14px; margin: 10px 0; }
  .guide h2 { font-size: 14px; margin: 8px 0 4px; border-left: none; padding-left: 0; }
  .guide ol { margin: 4px 0; padding-left: 22px; }
</style>

<h1>辰光 · 划词翻译 — 使用帮助</h1>
<p>一款 Windows 桌面划词翻译工具：在任意软件中选中文本，即可自动弹出翻译浮窗。</p>

<h2>一、快速上手</h2>
<ul>
  <li><b>划词翻译</b>：在任意 Windows 程序中选中文本，<b>双击单词</b> 或 <b>拖选短句</b> 后，
      翻译浮窗会自动弹出（默认<b>仅翻译英文</b>，可在设置中调整「翻译范围」）。</li>
  <li><b>快捷键取词</b>：默认按 <span class="key">F4</span> 取词（可在设置中改为 F9 / Ctrl / Alt / Ctrl+Shift+T）。</li>
  <li><b>手动查询</b>：打开主设置界面，在顶部输入框输入单词或短句，回车或点「查询」。</li>
</ul>
<div class="tip">提示：程序启动后会自动打开设置界面，关闭后仍驻留系统托盘后台运行，单击（左键点击）托盘图标即可再次打开。</div>

<h2>二、翻译浮窗说明</h2>
<h3>单词视图</h3>
<ul>
  <li><b>音标</b>：分别显示英式 [音标] 与美式 [音标]。</li>
  <li><b>发音</b>：音标右侧的喇叭图标，点击即播放对应口音发音。</li>
  <li><b>基本翻译</b>：单词释义；若该译文为英文，其右侧也提供英/美朗读图标。</li>
  <li><b>网络释义</b>：来自词典的网络用例释义。</li>
</ul>
<h3>短句视图</h3>
<ul>
  <li>显示<b>基本翻译</b>；若原文含英文，顶部提供 <b>英 🔊 / 美 🔊</b> 整句朗读。</li>
  <li>若译文为英文（例如中文译成英文），「基本翻译」行右侧同样提供英/美朗读。</li>
</ul>
<h3>链接 / 超长内容</h3>
<ul>
  <li>选中网址或超长内容时<b>不翻译</b>，浮窗只显示原文，并提供：</li>
  <li>· 标题右侧的<b>复制</b>图标；</li>
  <li>· 若是链接，额外给出「<b>在浏览器中打开</b>」按钮。</li>
</ul>
<h3>翻译范围之外的内容</h3>
<ul>
  <li>可在设置中把「翻译范围」设为 <b>仅翻译英文</b>（默认）/ <b>仅翻译中文</b> /
      <b>中英文均翻译</b>；只有命中范围的内容才会送去翻译。</li>
  <li>落在范围外的内容（例如默认设置下划到中文）<b>不翻译</b>，但<b>仍会弹窗</b>：
      只显示原文并给出复制按钮，方便直接复制原文。</li>
  <li>中英文混排的内容：选「仅翻译英文」时不翻译；选「仅翻译中文」或
      「中英文均翻译」时会翻译（含中文者译为英文）。</li>
  <li>纯数字、纯符号，以及不含英文字母的其它语言，三种设置下都只显示原文。</li>
</ul>

<h2>三、复制与右键菜单</h2>
<ul>
  <li>浮窗<b>标题右侧</b>有一个复制图标，点击即可复制划译内容。</li>
  <li>在浮窗任意文字上<b>右键</b>可打开菜单：<b>复制</b>（<span class="key">Ctrl</span>+<span class="key">C</span>）、<b>全选</b>（<span class="key">Ctrl</span>+<span class="key">A</span>）。</li>
  <li>也可直接在浮窗里用鼠标选中文字后复制。</li>
</ul>

<h2>四、朗读功能</h2>
<ul>
  <li>单词与短句均提供 <b>英式（英）</b> 与 <b>美式（美）</b> 两种发音，点击对应喇叭图标即可。</li>
  <li><b>自动朗读</b>：在设置中开启后，划词完成会自动朗读；可指定默认口音（美 / 英）。</li>
  <li><b>在线合成兜底</b>：有道在线发音只对已收录的短语有录音，短句无录音时会自动用微软神经语音合成朗读，口音按所点按钮区分（英 / 美）。</li>
</ul>

<h2>五、主设置界面</h2>
<h3>查询与历史</h3>
<ul>
  <li><b>查询框</b>：手动输入单词/短句查询，回车或点「查询」。</li>
  <li><b>查询历史</b>：展示最近查询记录，点击可重新查询；可「清空」。</li>
  <li>「查询历史显示条数」可设置为 <b>不显示</b>（0）、5 / 10 / 15 / 30 条。</li>
</ul>
<h3>窗口操作</h3>
<ul>
  <li><b>置顶</b>：右上角「图钉」按钮可把主界面钉在桌面最上层，置顶后按钮变为斜杠图钉，状态会被记住。</li>
  <li><b>更多设置</b>：查询历史下方的箭头可一起收起 / 展开「选项设置、系统、翻译源」，状态会被记住。</li>
</ul>
<h3>选项设置</h3>
<ul>
  <li><b>划词翻译（选中后自动弹出）</b>：总开关，关闭后不再自动取词。</li>
  <li><b>快捷键取词</b>：开启并可选择热键（F4 / F9 / Ctrl / Alt / Ctrl+Shift+T）。</li>
  <li><b>自动朗读</b> + 口音（美 / 英）：划词后自动朗读。</li>
  <li><b>翻译范围</b>：仅翻译英文（默认）/ 仅翻译中文 / 中英文均翻译。
      不在范围内的内容不翻译，但仍会弹窗显示原文并带复制按钮。</li>
  <li><b>查询历史显示条数</b>：第一项为「不显示」，其余为显示条数。</li>
  <li><b>划词灵敏度</b>：拖动触发所需的鼠标位移阈值——
        <ul>
          <li>极宽松 / 宽松：几乎不动或轻微拖动即触发；</li>
          <li>标准（默认）/ 严格：明显拖动才触发。</li>
        </ul>
        若出现「位移不足，未触发取词」，请调低灵敏度；若单击空白处也弹窗，请调高。</li>
</ul>
<h3>系统</h3>
<ul>
  <li><b>弹窗自动关闭时间</b>：在下拉框中选择秒数（0 / 1 / 2 / 3 / 5 / 10 / 20 / 30 / 60 / 120 / 180 / 300），0 = 不自动关闭。</li>
  <li><b>短句朗读在线合成兜底</b>：短句无原生录音时自动合成朗读。</li>
  <li><b>开机自动启动</b>：开机登录后自动运行（写入注册表）。</li>
  <li><b>点击弹窗外部区域时关闭弹窗</b>：取消后点击外部不再关闭。</li>
  <li><b>查看运行日志</b>：划词没反应时，点此打开 debug.log 排查（见下方常见问题）。</li>
</ul>
<h3>翻译源</h3>
<ul>
  <li>默认 <b>有道翻译</b>，需自行填写 <b>appKey / appSecret</b> 后方可使用。</li>
  <li>填写位置：设置界面「翻译源」面板，或直接编辑程序目录下的
      <b>config.json</b>（<code>youdao_app_key</code> / <code>youdao_app_secret</code>）。</li>
  <li>也可切换 <b>百度 / 谷歌</b>，需自行申请并填写对应的 API 凭据，
      所有凭据都保存在同一个 <b>config.json</b> 中。</li>
  <li>改动翻译源或凭据后，设置界面会自动重测连通性；失败时在「翻译源」区域底部显示红色提示，可点「重试」。</li>
  <li>账号 / 密钥输入框默认密文；框内右侧眼睛图标仅对当前查看有效，
      切换翻译引擎或重新打开主界面后都会恢复密文。</li>
  <li>不知道凭据从哪里获取？点击「翻译引擎」下拉框右侧的 <b>获取配置教程</b> 文字，
      会弹出当前所选引擎的凭据获取教程，详见下一节。</li>
</ul>

<!--GUIDES-->

<h2>七、系统托盘</h2>
<ul>
  <li>程序后台常驻，关闭设置窗口不会退出。</li>
  <li><b>单击（左键点击）</b>托盘图标 → 打开设置界面（也可双击）。</li>
  <li><b>右键</b>托盘图标 → 「打开设置」/「使用帮助」/「退出」。</li>
</ul>

<h2>八、关闭浮窗的几种方式</h2>
<ul>
  <li>点击浮窗<b>外部</b>任意区域（若已开启该选项）；</li>
  <li>按 <span class="key">Esc</span> 键；</li>
  <li>点击浮窗右上角的 <b>✕</b>；</li>
  <li>设置了自动关闭秒数后，到时自动关闭。</li>
</ul>

<h2>九、常见问题（FAQ）</h2>
<h3>1. 划词没反应？</h3>
<ul>
  <li>确认主界面「划词翻译（选中后自动弹出）」已勾选。</li>
  <li>若日志出现「位移不足，未触发取词」，说明灵敏度过高，请改为「极宽松」或「宽松」。</li>
  <li>个别程序（部分 PDF 阅读器、浏览器特殊区域）取不到文本，请改用<b>快捷键取词</b>。</li>
  <li>点主界面「查看运行日志」，根据日志定位原因。</li>
</ul>
<h3>2. 提示「接口连接失败」或翻译失败？</h3>
<ul>
  <li>检查网络是否通畅；点设置界面「重试」重新检测。</li>
  <li>若使用非有道翻译源，请确认 API 凭据填写正确。</li>
</ul>
<h3>3. 英音和美音听上去一样？</h3>
<ul>
  <li>短句原生发音缺失时会走在线合成兜底，口音按所点按钮区分——点「英」即英音、点「美」即美音，二者不会混淆。</li>
</ul>
<h3>4. 为什么有些内容不翻译（只显示原文）？</h3>
<ul>
  <li>说明它不在你设置的「翻译范围」内（默认是<b>仅翻译英文</b>），此时浮窗只显示原文供复制。</li>
  <li>需要翻译中文：在设置中把「翻译范围」改成 <b>仅翻译中文</b> 或 <b>中英文均翻译</b>
      （中文将译为英文）。</li>
  <li>网址与超长内容同样不翻译，仅提供复制 / 打开。</li>
</ul>
<h3>5. 弹窗关不掉 / 一碰就关？</h3>
<ul>
  <li>可关闭方式见第八节；若误触关闭，调整「划词灵敏度」或「点击弹窗外部区域时关闭弹窗」选项。</li>
</ul>

<div class="divider"></div>
<p class="foot">辰光科技 · 划词翻译　|　划词即译，所见即所得</p>
"""

# 把三个翻译引擎的凭据获取教程同步进帮助文档（与主界面 ? 弹窗同源）
_GUIDE_SECTION = (
    '<h2>六、翻译引擎凭据获取</h2>\n'
    '<p>在设置界面「翻译源」区域，点击「翻译引擎」下拉框右侧的 <b>获取配置教程</b> 文字，'
    '即可弹出当前所选引擎的凭据获取教程；切换引擎后教程会同步切换。以下步骤整理自各平台官方文档。</p>\n'
    + "\n".join(f'<div class="guide">{html}</div>' for html in GUIDES.values())
)
HELP_HTML = _HELP_HTML_BASE.replace("<!--GUIDES-->", _GUIDE_SECTION)


class HelpWindow(ShellDialog):
    """帮助窗口：共用统一弹窗外壳，正文为可滚动 HTML。"""

    def __init__(self, parent=None):
        super().__init__("使用帮助", width=700, close_tip="关闭帮助", parent=parent)
        self.set_html(HELP_HTML)

    def show_help(self):
        """显示并置顶（已显示则只是置前）"""
        self.show()
        self.raise_()
        self.activateWindow()
