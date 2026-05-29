import click

from boss_agent_cli.auth.manager import AuthManager
from boss_agent_cli.commands._platform import get_platform_instance
from boss_agent_cli.commands.contact_lookup import find_friend_by_security_id
from boss_agent_cli.compliance import require_compliance_allowed
from boss_agent_cli.display import handle_auth_errors, handle_error_output, handle_output, render_message_panel


@click.command("reply")
@click.argument("security_id")
@click.option("--message", required=True, help="消息正文")
@click.pass_context
@handle_auth_errors("reply")
def reply_cmd(ctx: click.Context, security_id: str, message: str) -> None:
	"""向已有会话的联系人发送消息（通过 Bridge 通道）。"""
	if not require_compliance_allowed(ctx, "reply"):
		return

	data_dir = ctx.obj["data_dir"]
	logger = ctx.obj["logger"]
	auth = AuthManager(data_dir, logger=logger, platform=ctx.obj.get("platform", "zhipin"))

	with get_platform_instance(ctx, auth) as platform:
		# 从 friend_list 查找 gid
		try:
			friend_item, friend_error = find_friend_by_security_id(platform, security_id)
		except NotImplementedError:
			handle_error_output(
				ctx, "reply",
				code="NOT_SUPPORTED",
				message="当前平台不支持沟通列表能力",
				recoverable=True,
			)
			return

		if friend_error is not None:
			code, message = platform.parse_error(friend_error)
			handle_error_output(
				ctx, "reply",
				code=code,
				message=message or "沟通列表获取失败",
				recoverable=True,
			)
			return

		if friend_item is None:
			handle_error_output(
				ctx, "reply",
				code="JOB_NOT_FOUND",
				message=f"未在沟通列表中找到 security_id={security_id}，无法发送消息",
			)
			return

		gid = str(friend_item.get("uid", ""))

		# 通过 Bridge 通道发送消息
		try:
			resp = platform.send_message(gid, security_id, message)
		except NotImplementedError:
			handle_error_output(
				ctx, "reply",
				code="NOT_SUPPORTED",
				message="当前平台不支持发送消息能力",
				recoverable=True,
			)
			return

		if not platform.is_success(resp):
			code, message = platform.parse_error(resp) if hasattr(platform, 'parse_error') else ("UNKNOWN", resp.get("message", "发送失败"))
			handle_error_output(
				ctx, "reply",
				code=code,
				message=message or "消息发送失败",
				recoverable=True,
				recovery_action="检查 Bridge 是否在线后重试",
			)
			return

	handle_output(
		ctx, "reply",
		{"security_id": security_id, "message": message},
		render=lambda d: render_message_panel(d, title="reply"),
		hints={"next_actions": ["boss chat — 返回沟通列表"]},
	)
