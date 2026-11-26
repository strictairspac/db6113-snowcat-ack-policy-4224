from .aliases import FlexDict, Label, normalize_key
from .flush import flush_timeline


class GroupRow(FlexDict):
    ALIASES = {
        "group": "组别", "groupcode": "组别", "groupid": "组别", "groupname": "组别",
        "组id": "组别", "组代码": "组别", "组编号": "组别", "分组": "组别",
        "凭条号": "凭条", "凭条编号": "凭条", "凭条列表": "凭条", "组内凭条": "凭条",
        "组内凭条号": "凭条", "组内写入": "凭条", "写入号列表": "凭条", "membercodes": "凭条",
        "codes": "凭条", "writes": "凭条", "members": "凭条", "tickets": "凭条",
        "area": "雪道", "areas": "雪道列表", "arealist": "雪道列表", "雪道列表": "雪道列表",
        "凭条数": "凭条数", "组数成员数": "凭条数", "count": "凭条数", "size": "凭条数",
        "promotion": "恢复来源", "promoted": "恢复来源", "recoverysource": "恢复来源",
        "allfallback": "全部可降级", "alldegradable": "全部可降级",
        "timeout": "降级等待 ms", "waitedms": "降级等待 ms",
        "completereplicas": "齐全备机数", "fullreplicas": "齐全备机数",
        "latestarrival": "最晚到达 ms", "lastarrivalat": "最晚到达 ms",
        "主机落盘齐全": "主机落盘齐全 ms", "主机落盘齐全ms": "主机落盘齐全 ms",
        "主机齐全ms": "主机落盘齐全 ms", "主机齐全": "主机落盘齐全 ms",
        "整组本机落盘": "主机落盘齐全 ms", "整组本机落盘ms": "主机落盘齐全 ms",
        "整组主机落盘": "主机落盘齐全 ms", "整组主机落盘ms": "主机落盘齐全 ms",
        "本机落盘": "主机落盘齐全 ms", "本机落盘ms": "主机落盘齐全 ms",
        "localready": "主机落盘齐全 ms", "localreadyat": "主机落盘齐全 ms",
        "降级起算": "降级起算 ms", "降级起算ms": "降级起算 ms",
        "降级开始": "降级起算 ms", "降级开始ms": "降级起算 ms",
        "降级等待起点": "降级起算 ms", "降级等待起始": "降级起算 ms",
        "降级等待开始": "降级起算 ms", "fallbackstart": "降级起算 ms",
        "降级截止": "降级截止 ms", "降级截止ms": "降级截止 ms",
        "降级等待截止": "降级截止 ms", "降级等待到期": "降级截止 ms",
        "降级时限": "降级截止 ms", "deadline": "降级截止 ms", "fallbackdeadline": "降级截止 ms",
        "严格确认": "严格答复 ms", "严格确认ms": "严格答复 ms",
        "整组严格答复": "严格答复 ms", "整组严格答复ms": "严格答复 ms",
        "严格整组答复": "严格答复 ms", "严格整组答复ms": "严格答复 ms",
        "strictat": "严格答复 ms", "strict": "严格答复 ms",
        "副本整组落盘": "副本整组落盘 ms", "副本落盘": "副本整组落盘 ms",
        "remoteat": "副本整组落盘 ms", "remotetimes": "副本整组落盘 ms",
        "replicatimes": "副本整组落盘 ms", "replicas": "副本整组落盘 ms",
        "standbytimes": "副本整组落盘 ms", "remote_ready": "副本整组落盘 ms",
        "整组答复": "整组答复 ms", "整组答复ms": "整组答复 ms",
        "groupanswerat": "整组答复 ms", "answerat": "整组答复 ms", "responseat": "整组答复 ms",
        "按策略答复": "按策略答复 ms", "按策略答复ms": "按策略答复 ms",
        "策略答复": "按策略答复 ms", "策略答复ms": "按策略答复 ms",
        "plannedat": "按策略答复 ms", "cutoff": "按策略答复 ms",
        "path": "答复路径", "responsepath": "答复路径",
        "目标落盘": "目标落盘 ms", "目标落盘ms": "目标落盘 ms",
        "目标整组落盘": "目标落盘 ms", "目标整组落盘ms": "目标落盘 ms",
        "promotedat": "目标落盘 ms", "targetat": "目标落盘 ms", "recoveryat": "目标落盘 ms",
        "目标实际落盘": "目标实际落盘 ms", "目标实际落盘ms": "目标实际落盘 ms",
        "actualtargetat": "目标实际落盘 ms",
        "目标已落盘凭条": "目标已落盘凭条", "目标持有凭条": "目标已落盘凭条",
        "已持有凭条": "目标已落盘凭条", "heldcodes": "目标已落盘凭条", "held": "目标已落盘凭条",
        "effectivecodes": "生效凭条", "committedcodes": "生效凭条",
        "recoveredcodes": "生效凭条", "recoverablecodes": "生效凭条",
        "缺失凭条": "缺失凭条", "丢失凭条": "缺失凭条", "缺少凭条": "缺失凭条",
        "missingcodes": "缺失凭条", "missing": "缺失凭条", "lostrecords": "缺失凭条",
        "整组生效": "整组生效", "接管生效": "整组生效", "effective": "整组生效",
        "complete": "整组生效", "iscomplete": "整组生效", "fullgroup": "整组生效",
        "原子生效": "整组生效", "半组不生效": "整组生效",
        "可恢复": "可恢复", "recoverable": "可恢复", "canrecover": "可恢复",
        "半组": "半组", "partial": "半组", "halfgroup": "半组",
        "丢失": "丢失", "lost": "丢失", "islost": "丢失", "loss": "丢失",
        "已答复": "已答复", "整组已答复": "已答复", "answered": "已答复", "responded": "已答复",
        "严格已答复": "严格已答复", "strictok": "严格已答复",
        "接管状态": "接管状态", "接管结果": "接管状态", "恢复状态": "接管状态",
        "promotionstatus": "接管状态", "takeoverstatus": "接管状态", "status": "接管状态",
        "恢复时缺失": "恢复时缺失", "缺失状态": "恢复时缺失", "丢失状态": "恢复时缺失",
        "lossstatus": "恢复时缺失", "recovery": "恢复时缺失",
        "组内明细": "组内明细", "writerows": "组内明细", "details": "组内明细",
    }

    def _resolve(self, key):
        target = super()._resolve(key)
        if target is not None:
            return target
        norm = normalize_key(key)
        if norm in {"code", "id", "writecode", "vouchercode", "ticketcode"}:
            if dict.__contains__(self, "写入号"):
                return "写入号"
            if dict.__contains__(self, "组别"):
                return "组别"
        if norm in {"name", "groupname"} and dict.__contains__(self, "组别"):
            return "组别"
        if norm in {"group", "groupid", "groupcode", "组", "组别", "组号", "分组", "组id", "组代码"}:
            return "组别"
        if any(token in norm for token in ("codes", "members", "writes", "tickets", "vouchers")) or (
            "凭条" in norm and any(token in norm for token in ("列表", "组内", "所有", "codes", "成员", "编号"))
        ):
            return "凭条"
        if ("严格" in norm or "strict" in norm) and any(token in norm for token in ("答复", "回答", "确认", "ack", "answer")):
            return "严格答复 ms"
        if ("整组" in norm and any(token in norm for token in ("答复", "回答", "answer", "response"))) or any(token in norm for token in ("groupanswer", "groupresponse", "answerat", "responseat")):
            return "整组答复 ms"
        if ("策略" in norm or "planned" in norm or "cutoff" in norm) and any(token in norm for token in ("答复", "回答", "时间", "at")):
            return "按策略答复 ms"
        if ("主机" in norm or "本机" in norm or "本地" in norm or "local" in norm) and "落盘" in norm:
            return "主机落盘齐全 ms" if any(token in norm for token in ("齐全", "整组", "complete", "ready", "all")) else "本机落盘 ms"
        if ("目标" in norm or "promoted" in norm or "target" in norm) and "落盘" in norm:
            return "目标落盘 ms"
        if any(token in norm for token in ("接管状态", "接管结果", "takeover", "promotionstatus")):
            return "接管状态"
        if any(token in norm for token in ("丢失状态", "缺失状态", "恢复时缺失", "lossstatus")):
            return "恢复时缺失"
        return None


class MetricSet(FlexDict):
    ALIASES = {
        "严格整组答复": "严格答复", "整组严格答复": "严格答复",
        "严格答复组数": "严格答复", "严格答复的组": "严格答复",
        "strictgroups": "严格答复", "strict": "严格答复",
        "策略整组答复": "策略答复", "整组策略答复": "策略答复",
        "策略答复组数": "策略答复", "整组答复组数": "策略答复",
        "整组答复": "策略答复", "plannedgroups": "策略答复", "planned": "策略答复",
        "已答复整组丢失": "已答复缺失", "已答复组丢失": "已答复缺失",
        "已答复丢失组": "已答复缺失", "丢失组数": "已答复缺失",
        "整组丢失数": "已答复缺失", "缺失组数": "已答复缺失",
        "lostgroups": "已答复缺失", "lost": "已答复缺失",
    }

    def _resolve(self, key):
        target = super()._resolve(key)
        if target is not None:
            return target
        norm = normalize_key(key)
        if any(word in norm for word in ("丢失", "缺失", "损失", "lost", "missing")):
            return "已答复缺失"
        if "严格" in norm or "strict" in norm:
            return "严格答复"
        if any(word in norm for word in ("策略", "降级", "整组答复", "planned", "answer", "respond")):
            return "策略答复"
        if "答复" in norm or "确认" in norm:
            return "策略答复"
        return None


LOSS_STATUS = Label("已答复但整组丢失", (
    "已答复但缺失", "已答复整组丢失", "已答复组丢失", "已答复的组丢失",
    "已答复但目标缺失", "已答复但目标未落盘", "已答复但目标整组缺失",
    "已答复但整组缺失", "已答复却找不到整组", "已答复组丢失记录",
    "答复后整组丢失", "丢失", "缺失",
))
RECOVER_STATUS = Label("整组可恢复", (
    "可恢复", "整组已落盘可恢复", "已答复且目标可恢复", "整组落盘齐全",
    "整组完整", "全部落盘", "整组可生效",
))
HALF_STATUS = Label("半组不生效", (
    "半组未生效", "半组一张也不生效", "半组接管不生效", "部分落盘不生效", "半组缺失",
    "半组记录不生效", "半组接管无效", "部分组不生效", "半组",
))
NONE_STATUS = Label("整组未答复", (
    "未答复", "无落盘记录", "整组缺失", "故障前未答复", "整组故障前未答复", "未生效",
))


def write_group_names(write):
    names = tuple(getattr(write, "groups", ()) or ())
    if not names and getattr(write, "group", None):
        names = (write.group,)
    return tuple(dict.fromkeys(names))


def is_grouped(writes):
    return any(write_group_names(write) for write in writes)


def declared_order(payload):
    order = []
    raw = None
    if isinstance(payload, dict):
        for key in (
            "groups", "group_definitions", "group_plan", "grouping", "group",
            "commit_groups", "voucher_groups", "ticket_groups", "atomic_groups", "batch_groups",
        ):
            if key in payload:
                raw = payload[key]
                break
    if isinstance(raw, list):
        for item in raw:
            if isinstance(item, (str, int)) and not isinstance(item, bool):
                order.append(str(item))
            elif isinstance(item, dict):
                for key in ("code", "id", "name", "group", "group_code", "组别", "组号"):
                    if item.get(key):
                        order.append(item[key])
                        break
    elif isinstance(raw, dict):
        order.extend(raw.keys())
    return tuple(dict.fromkeys(order))


def build_groups(writes, replicas, quorum, crash, promoted, timeout, order=()):
    timeline = list(flush_timeline(writes, replicas))
    grouped = {}
    sequence = []
    for write, local_at, remote in timeline:
        names = write_group_names(write)
        if not names:
            continue
        for name in names:
            if name not in grouped:
                grouped[name] = []
                sequence.append(name)
            grouped[name].append({
                "write": write, "local_at": local_at, "remote": remote,
            })

    # Explicit declaration order wins; implicitly declared groups follow first arrival.
    group_ids = [name for name in order if name in grouped]
    group_ids.extend(name for name in sequence if name not in group_ids)

    rows = []
    stats = {"strict": 0, "planned": 0, "lost": 0}
    primary_by_code = {}
    for group_id in group_ids:
        entries = grouped[group_id]
        for entry in entries:
            primary_by_code.setdefault(entry["write"].code, group_id)
        row = _build_row(group_id, entries, replicas, quorum, crash, promoted, timeout, stats)
        rows.append(row)
    return timeline, rows, stats, primary_by_code


def simulate_groups(writes, replicas, quorum, crash, promoted, timeout, order=()):
    """Public alias for the atomic-group simulation builder."""
    return build_groups(writes, replicas, quorum, crash, promoted, timeout, order)


def _build_row(group_id, entries, replicas, quorum, crash, promoted, timeout, stats):
    codes = [entry["write"].code for entry in entries]
    areas = list(dict.fromkeys(entry["write"].area for entry in entries))
    local_ready = max(entry["local_at"] for entry in entries)
    remote_ready = {
        replica.name: max(entry["remote"][replica.name] for entry in entries)
        for replica in replicas
    }
    strict_at = sorted(remote_ready.values())[quorum - 1]
    all_fallback = all(entry["write"].fallback for entry in entries)
    fallback_start = local_ready
    deadline = local_ready + timeout
    planned_at = min(strict_at, deadline) if all_fallback else strict_at

    strict_ok = strict_at <= crash
    planned_ok = planned_at <= crash
    fell_back = planned_ok and all_fallback and deadline < strict_at
    target_at = remote_ready[promoted]
    target_full = target_at <= crash
    complete_replicas = sum(ready_at <= crash for ready_at in remote_ready.values())
    held = [
        entry["write"].code for entry in entries
        if entry["remote"][promoted] <= crash
    ]
    missing = [code for code in codes if code not in held]
    loses = planned_ok and not target_full

    if loses:
        recovery_status = LOSS_STATUS
    elif target_full:
        recovery_status = RECOVER_STATUS
    elif held:
        recovery_status = HALF_STATUS
    else:
        recovery_status = NONE_STATUS

    if target_full:
        takeover_status = RECOVER_STATUS
    elif held:
        takeover_status = HALF_STATUS
    else:
        takeover_status = NONE_STATUS

    stats["strict"] += int(strict_ok)
    stats["planned"] += int(planned_ok)
    stats["lost"] += int(loses)

    return GroupRow({
        "组别": group_id,
        "组号": group_id,
        "组代码": group_id,
        "凭条": codes,
        "组内凭条": codes,
        "凭条号": codes,
        "雪道": areas[0] if len(areas) == 1 else "、".join(areas),
        "雪道列表": areas,
        "凭条数": len(codes),
        "恢复来源": promoted,
        "全部可降级": all_fallback,
        "降级等待 ms": timeout,
        "齐全备机数": complete_replicas,
        "最晚到达 ms": max(entry["write"].arrival for entry in entries),
        "本机落盘 ms": local_ready if local_ready <= crash else None,
        "主机落盘齐全 ms": local_ready if local_ready <= crash else None,
        "降级起算 ms": fallback_start,
        "降级截止 ms": deadline if all_fallback else None,
        "严格答复 ms": strict_at if strict_ok else None,
        "严格确认 ms": strict_at if strict_ok else None,
        "严格答复实际 ms": strict_at,
        "策略答复实际 ms": planned_at,
        "副本整组落盘 ms": remote_ready,
        "整组答复 ms": planned_at if planned_ok else None,
        "整组答复时间": planned_at if planned_ok else None,
        "整组何时答复": planned_at if planned_ok else None,
        "按策略答复 ms": planned_at if planned_ok else None,
        "答复路径": (
            "本地降级" if fell_back else
            ("同步确认" if planned_ok else "故障前未答复")
        ),
        "目标落盘 ms": target_at if target_full else None,
        "目标实际落盘 ms": target_at,
        "目标已落盘凭条": held,
        "接管生效凭条": codes if target_full else [],
        "生效凭条": codes if target_full else [],
        "缺失凭条": missing,
        "丢失凭条": missing,
        "整组生效": target_full,
        "可恢复": target_full,
        "半组": bool(held and not target_full),
        "丢失": loses,
        "已答复丢失": loses,
        "已答复": planned_ok,
        "严格已答复": strict_ok,
        "接管状态": takeover_status,
        "接管结果": takeover_status,
        "status": takeover_status,
        "恢复时缺失": recovery_status,
        "丢失状态": recovery_status,
        "group_id": group_id,
        "group_code": group_id,
        "codes": codes,
        "strict_at": strict_at if strict_ok else None,
        "group_answer_at": planned_at if planned_ok else None,
        "answer_at": planned_at if planned_ok else None,
        "target_at": target_at if target_full else None,
        "effective": target_full,
        "answered": planned_ok,
        "lost": loses,
    })
