import click

from boss_agent_cli.auth.manager import AuthManager
from boss_agent_cli.display import boss_command_for_ctx, login_action_for_ctx
from boss_agent_cli.output import emit_error, emit_success


@click.command("login")
@click.option("--timeout", default=120, help="扫码登录超时时间（秒）")
@click.option("--cookie-source", default=None, help="指定浏览器提取 Cookie（如 chrome/firefox/edge），不指定则自动检测")
@click.option("--cdp", is_flag=True, default=False, help="强制 CDP 模式（跳过 Cookie 提取，CDP 不可用直接报错）")
@click.option("--bridge", "use_bridge", is_flag=True, default=False, help="通过 Bridge（Chrome 扩展）提取 BOSS 直聘的登录态 Cookie")
@click.pass_context
def login_cmd(ctx: click.Context, timeout: int, cookie_source: str | None, cdp: bool, use_bridge: bool) -> None:
	"""登录当前招聘平台（按平台走对应的 Cookie / CDP / 浏览器降级链路）"""
	data_dir = ctx.obj["data_dir"]
	logger = ctx.obj["logger"]
	cdp_url = ctx.obj.get("cdp_url")
	platform_name = ctx.obj.get("platform") or "zhipin"

	auth = AuthManager(data_dir, logger=logger, platform=platform_name)

	# --bridge: 通过 Chrome 扩展提取登录态
	if use_bridge:
		try:
			token = _login_via_bridge(platform_name)
			auth._store.save(token)
			auth._token = token
			status_cmd = boss_command_for_ctx(ctx, "status")
			search_cmd = boss_command_for_ctx(ctx, "search <query>")
			emit_success("login", {"message": "通过 Bridge 从 Chrome 提取登录态成功"}, hints={
				"next_actions": [
					f"{status_cmd} — 验证登录态",
					f"{search_cmd} — 搜索职位",
				],
			})
			return
		except BridgeLoginError as e:
			emit_error(
				"login",
				code=e.code,
				message=str(e),
				recoverable=True,
				recovery_action="请确认 Bridge daemon 正在运行且 Chrome 扩展已连接，并在 Chrome 中登录 zhipin.com",
			)
			return

	# 正常登录流程
	try:
		token = auth.login(
			timeout=timeout,
			cookie_source=cookie_source,
			cdp_url=cdp_url,
			force_cdp=cdp,
		)
		method = token.pop("_method", "未知")
		status_cmd = boss_command_for_ctx(ctx, "status")
		search_cmd = boss_command_for_ctx(ctx, "search <query>")
		recommend_cmd = boss_command_for_ctx(ctx, "recommend")
		emit_success("login", {"message": f"登录成功（{method}）"}, hints={
			"next_actions": [
				f"{status_cmd} — 验证登录态",
				f"{search_cmd} — 搜索职位",
				f"{recommend_cmd} — 获取个性化推荐",
			],
		})
	except ConnectionError as e:
		emit_error(
			"login",
			code="NETWORK_ERROR",
			message=str(e),
			recoverable=True,
			recovery_action=login_action_for_ctx(ctx),
		)
	except TimeoutError as e:
		emit_error(
			"login",
			code="NETWORK_ERROR",
			message=str(e),
			recoverable=True,
			recovery_action=login_action_for_ctx(ctx),
		)
	except Exception as e:
		emit_error(
			"login",
			code="NETWORK_ERROR",
			message=f"登录失败: {e}",
			recoverable=True,
			recovery_action=login_action_for_ctx(ctx),
		)


class BridgeLoginError(Exception):
	def __init__(self, message: str, code: str = "BRIDGE_LOGIN_FAILED"):
		super().__init__(message)
		self.code = code


def _login_via_bridge(platform_name: str) -> dict:
	"""通过 Bridge 从 Chrome 提取 BOSS 直聘的 Cookie，构造登录 token。

	Returns token dict with format: {"cookies": {...}, "user_agent": "", "stoken": ""}
	Raises BridgeLoginError on failure.
	"""
	if platform_name != "zhipin":
		raise BridgeLoginError(f"Bridge 登录当前仅支持 BOSS 直聘，不支持 {platform_name}", code="NOT_SUPPORTED")

	from boss_agent_cli.bridge.client import BridgeClient

	bridge = BridgeClient()
	if not bridge.is_running():
		raise BridgeLoginError("Bridge daemon 未运行，请先启动 Bridge daemon", code="BRIDGE_NOT_RUNNING")

	if not bridge.is_extension_connected():
		raise BridgeLoginError("Chrome 扩展未连接，请确认扩展已安装并启用", code="BRIDGE_EXTENSION_DISCONNECTED")

	# 从 Chrome 提取 zhipin.com 的 Cookie
	try:
		cookies_list = bridge.get_cookies("zhipin.com")
	except Exception as e:
		raise BridgeLoginError(f"从 Chrome 提取 Cookie 失败: {e}") from e

	if not cookies_list:
		raise BridgeLoginError(
			"未在 Chrome 中找到 BOSS 直聘的 Cookie，请在 Chrome 中打开 zhipin.com 并登录",
			code="AUTH_REQUIRED",
		)

	cookies = {}
	for c in cookies_list:
		if isinstance(c, dict):
			name = c.get("name", "")
			value = c.get("value", "")
			if name:
				cookies[name] = value

	if "wt2" not in cookies:
		raise BridgeLoginError(
			"Chrome 中没有有效的 BOSS 直聘登录态（缺少 wt2 Cookie），请在 Chrome 中打开 zhipin.com 重新登录",
			code="AUTH_REQUIRED",
		)

	stoken = cookies.get("__zp_stoken__", "")

	return {
		"cookies": cookies,
		"user_agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36",
		"stoken": stoken,
	}
