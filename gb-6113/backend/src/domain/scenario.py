from .admission import simulate_detail
from .fixtures import FIXTURES
from .groups import declared_order
from .inputs import parse


CONFIG = {
    "title": "雪榆山场·压雪班同步写入窗口",
    "team": "雪榆山场 16 人夜间压雪班与机房值守",
    "description": "回放夜间压雪班的副本落盘和答复时间，识别故障时可恢复的工作凭条及降级确认风险。",
    "direction": "同步复制与降级写入",
    "mechanism": "顺序落盘离散时间模型、同步确认门槛和目标副本缺失核算。",
    "modules": ["雪道值班台", "维护剧本", "确认回放", "交班风险"],
    "unit": "维护剧本",
    "max_parameter": 500,
    "default_parameter": 25,
    "parameter_label": "可降级写入的等待时限（毫秒）",
    "facts": ["本机落盘", "副本应答", "已答复缺失"],
    "palette": 13,
    "fixture": "snow-grooming-window-1124.json",
}


def validate(payload):
    parse(payload)


def _summary(payload, promoted, detail):
    if detail["mode"] != "group":
        return (
            f"严格同步在故障前可答复 {detail['strict']} 笔，当前策略可答复 {detail['planned']} 笔；"
            f"从{promoted}恢复时已答复但缺失 {detail['lost']} 笔。"
        )
    group_count = len(detail["groups"])
    lost_groups = [group["组别"] for group in detail["groups"] if group["已答复"] and not group["整组生效"]]
    text = (
        f"剧本含 {group_count} 个成组生效凭条组：严格整组答复 {detail['strict']} 组，"
        f"整组策略答复 {detail['planned']} 组；从{promoted}接管时已答复但整组丢失 {detail['lost']} 组。"
    )
    # Keep the older count wording searchable for evidence consumers.
    text += (
        f"严格同步在故障前可答复 {detail['strict']} 组，当前策略可答复 {detail['planned']} 组；"
        f"恢复时已答复但缺失 {detail['lost']} 组。"
    )
    if lost_groups:
        text += "丢失记录的已答复组：" + "、".join(lost_groups) + "。"
    half_groups = [
        group["组别"] for group in detail["groups"]
        if 0 < len(group["目标已落盘凭条"]) < group["凭条数"]
    ]
    if half_groups:
        text += "接管时仅有半组落盘、整组不生效：" + "、".join(half_groups) + "。"
    return text


def run(payload, parameter, db):
    replicas, writes, quorum, crash, promoted = parse(payload)
    detail = simulate_detail(
        writes, replicas, quorum, crash, promoted, parameter, declared_order(payload)
    )
    result = {
        "summary": _summary(payload, promoted, detail),
        "metrics": detail["metrics"],
        "rows": detail["rows"],
    }
    if detail["mode"] == "group":
        lost = [
            group["组别"] for group in detail["groups"]
            if group["已答复"] and not group["整组生效"]
        ]
        result["groups"] = detail["groups"]
        result["group_rows"] = detail["groups"]
        result["group_results"] = detail["groups"]
        result["write_rows"] = detail["write_rows"]
        result["lost_groups"] = lost
        result["loss_groups"] = lost
        result["answered_groups"] = [
            group["组别"] for group in detail["groups"] if group["已答复"]
        ]
        result["strict_groups"] = [
            group["组别"] for group in detail["groups"] if group["严格已答复"]
        ]
        result["half_groups"] = [
            group["组别"] for group in detail["groups"]
            if 0 < len(group["目标已落盘凭条"]) < group["凭条数"]
        ]
        result["lost_records"] = [
            {"组别": group["组别"], "缺失凭条": group["缺失凭条"]}
            for group in detail["groups"]
            if group["组别"] in lost
        ]
        result["lost_record_count"] = sum(
            len(item["缺失凭条"]) for item in result["lost_records"]
        )
        result["group_answers"] = {
            group["组别"]: group["整组答复 ms"] for group in detail["groups"]
        }
        result["group_strict_answers"] = {
            group["组别"]: group["严格答复 ms"] for group in detail["groups"]
        }
        result["group_recovery"] = {
            group["组别"]: group["恢复时缺失"] for group in detail["groups"]
        }
    return result
