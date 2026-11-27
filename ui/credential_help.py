# -*- coding: utf-8 -*-
"""翻译引擎凭据获取教程：「获取配置教程」文字入口弹窗 + 供帮助文档复用的 HTML 片段。

内容依据各翻译平台官方文档整理（有道智云 / 百度翻译开放平台 / Google Cloud），
覆盖从注册到拿到 appKey / APPID / API Key 的完整路径。
"""
from ui.dialog_shell import ShellDialog

STYLE = """
<style>
  body { font-family: "Microsoft YaHei UI", "Microsoft YaHei", sans-serif;
         color: #23303d; font-size: 13px; line-height: 1.7; margin: 0; }
  h2 { font-size: 16px; color: #1f3a56; margin: 0 0 8px; }
  .lead { color: #5c6f82; margin: 0 0 10px; }
  ol { margin: 6px 0 10px 0; padding-left: 24px; }
  li { margin: 5px 0; }
  a { color: #2f6fae; text-decoration: none; }
  a:hover { text-decoration: underline; }
  code { background: #eaf0f7; color: #1f3a56; padding: 1px 5px;
         border-radius: 4px; font-family: Consolas, monospace; font-size: 12px; }
  .card { background: #f2f7fd; border: 1px solid #d9e5f2; border-radius: 8px;
          padding: 10px 14px; margin: 10px 0; }
  .warn { background: #fff6e6; border: 1px solid #ffe0a3; border-radius: 8px;
          padding: 8px 12px; margin: 10px 0; color: #7a5a16; }
</style>
"""

# 各引擎的凭据获取步骤（HTML 片段）。key 与 translator.SOURCES 对应。
GUIDES = {
    "youdao": """
<h2>有道翻译 · 凭据获取方法</h2>
<p class="lead">需要两个值：<code>appKey</code>（应用 ID）与 <code>appSecret</code>（应用密钥）。</p>
<ol>
  <li>打开 <a href="https://ai.youdao.com/">有道智云 AI 开放平台</a>，点击右上角「注册 / 登录」。
      支持网易通行证以及微信 / 微博 / QQ 登录；首次使用需完善姓名、电话等信息。</li>
  <li>登录后自动进入<b>控制台</b>。新账户可获得 <b>50 元体验金</b>，可用于免费测试。</li>
  <li>在「业务总览」或「应用总览」页点击 <b>创建应用</b>，填写应用名称，
      服务选择 <b>自然语言翻译 / 文本翻译</b>，接入方式选 <b>API</b>，提交完成创建。</li>
  <li>回到「应用总览」，即可看到该应用的 <b>应用 ID（即 appKey）</b> 与
      <b>应用密钥（即 appSecret）</b>。</li>
  <li>把这两个值填入本程序「翻译源 → 有道翻译」的两个输入框，
      或直接写进程序目录下的 <code>config.json</code> 的
      <code>youdao_app_key</code> / <code>youdao_app_secret</code> 字段。</li>
</ol>
<div class="card">官方文档：<a href="https://ai.youdao.com/new/doc.s">有道智云帮助与文档</a><br>
更多接入细节可参考 CSDN 搜索「有道智云 文本翻译 appKey 获取」。</div>
<div class="warn">⚠ 密钥仅在创建应用时完整显示，请妥善保管；若怀疑泄露，到控制台重置应用密钥。</div>
""",
    "baidu": """
<h2>百度翻译 · 凭据获取方法</h2>
<p class="lead">需要两个值：<code>APP ID</code> 与 <code>密钥</code>。</p>
<ol>
  <li>打开 <a href="https://fanyi-api.baidu.com/">百度翻译开放平台</a>，用百度账号登录并完成注册。</li>
  <li>进入 <b>管理控制台 → 开发者信息</b>，页面上有平台分配的 <b>APPID</b> 和 <b>密钥</b>。</li>
  <li>在控制台<b>开通「通用翻译 API」服务</b>；标准版有免费调用额度，仅需标准版可跳过开发者认证。</li>
  <li>把 APPID 与密钥填入本程序「翻译源 → 百度翻译」对应输入框，
      或写进 <code>config.json</code> 的 <code>baidu_appid</code> / <code>baidu_secret</code> 字段。</li>
  <li>填好后设置界面会自动重测连通性；若失败可点「重试」。</li>
</ol>
<div class="card">官方文档：<a href="https://fanyi-api.baidu.com/doc/23">通用文本翻译 API 接入文档</a><br>
更多接入细节可参考 CSDN 搜索「百度翻译开放平台 APPID 密钥 申请」。</div>
<div class="warn">⚠ 标准版有 QPS / 字符数限制；密钥泄露可在管理控制台自助重置。</div>
""",
    "google": """
<h2>谷歌翻译 · 凭据获取方法</h2>
<p class="lead">需要一个值：<code>API 密钥</code>（Google Cloud API Key）。</p>
<ol>
  <li>打开 <a href="https://console.cloud.google.com/">Google Cloud 控制台</a>，登录 Google 账号并创建一个项目
      （或选用已有项目）。</li>
  <li>为项目<b>启用结算</b>（新客户通常有赠金；超出免费额度后按量计费）。</li>
  <li>在 <b>API 和服务 → 库</b> 中搜索 <b>Cloud Translation API</b> 并点击<b>启用</b>。</li>
  <li>进入 <b>API 和服务 → 凭据</b>，点击 <b>创建凭据 → API 密钥</b>，复制生成的密钥。</li>
  <li>建议点击「限制密钥」，在「API 限制」中只勾选 <b>Cloud Translation API</b>，提升安全性。</li>
  <li>把密钥填入本程序「翻译源 → 谷歌翻译」的输入框，
      或写进 <code>config.json</code> 的 <code>google_apikey</code> 字段。</li>
</ol>
<div class="card">官方文档：<a href="https://cloud.google.com/translate/docs/setup?hl=zh-cn">Cloud Translation 设置</a><br>
更多接入细节可参考 CSDN 搜索「Google Cloud Translation API 密钥 创建」。</div>
<div class="warn">⚠ 该接口需要能访问 Google 服务；国内网络环境可能无法稳定连通。</div>
""",
}


def guide_html(key: str) -> str:
    """取指定引擎的教程 HTML；未知引擎回落到有道（默认引擎）。"""
    body = GUIDES.get(key) or GUIDES["youdao"]
    return STYLE + body


class CredentialGuideDialog(ShellDialog):
    """「获取配置教程」弹窗：与帮助窗口共用外壳，链接可在浏览器打开。"""

    def __init__(self, parent=None):
        super().__init__("凭据获取方法", width=560, close_tip="关闭", parent=parent)

    def show_guide(self, key: str):
        """按引擎切换教程内容并显示置顶。"""
        from core import translator
        name = translator.SOURCES.get(key, translator.SOURCES["youdao"])
        self.set_title(f"凭据获取方法 — {name}")
        self.set_html(guide_html(key))
        self.show()
        self.raise_()
        self.activateWindow()
