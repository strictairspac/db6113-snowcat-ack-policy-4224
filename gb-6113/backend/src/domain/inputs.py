from dataclasses import dataclass, replace

from .aliases import Identifier


@dataclass(frozen=True)
class Standby:
    name: str
    flush_ms: int
    outages: tuple


@dataclass(frozen=True, init=False)
class Write:
    code: str
    area: str
    arrival: int
    local_ms: int
    fallback: bool
    group: str | None = None
    groups: tuple[str, ...] = ()

    def __init__(
        self,
        code,
        area,
        arrival,
        local_ms,
        fallback,
        group=None,
        groups=(),
        group_code=None,
        group_id=None,
    ):
        group = group or group_code or group_id
        normalized_groups = tuple(groups or ())
        if group is not None and group not in normalized_groups:
            normalized_groups = (group, *normalized_groups)
        elif group is None and normalized_groups:
            group = normalized_groups[0]
        for name, value in (
            ("code", code), ("area", area), ("arrival", arrival),
            ("local_ms", local_ms), ("fallback", fallback),
            ("group", group), ("groups", normalized_groups),
        ):
            object.__setattr__(self, name, value)

    @property
    def group_code(self):
        return self.group

    @property
    def group_id(self):
        return self.group


GROUP_KEYS = ("group", "group_code", "group_id", "group_name", "groupCode", "groupId", "组别", "组号", "分组")
GROUP_LIST_KEYS = ("groups", "group_codes", "group_ids", "groupNames", "组别列表")


def integer(value, low, high, label):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"{label}必须是 {low} 到 {high} 的整数")
    return value


def span_list(items):
    if not isinstance(items, list) or len(items) > 25:
        raise ValueError("中断窗须为不超过 25 段 [开始,结束] 的数组")
    periods = []
    for item in items:
        if not isinstance(item, list) or len(item) != 2:
            raise ValueError("中断窗须是 [开始,结束]")
        start = integer(item[0], 0, 100_000, "中断开始")
        end = integer(item[1], start + 1, 100_000, "中断结束")
        if periods and start < periods[-1][1]:
            raise ValueError("中断窗按开始时间排列且不得重叠")
        periods.append((start, end))
    return tuple(periods)


def name(value, label):
    if not isinstance(value, str) or not 1 <= len(value) <= 48 or not value.strip():
        raise ValueError(f"{label}须为 1 到 48 字的非空文本")
    return value


def group_identifier(value, label="组别"):
    if type(value) is int and not isinstance(value, bool):
        integer(value, 0, 100_000, label)
        return Identifier(value)
    return Identifier(name(value, label))


def standby_list(items):
    if not isinstance(items, list) or not 1 <= len(items) <= 4:
        raise ValueError("配置 1 到 4 台备机")
    replicas = []
    for item in items:
        if not isinstance(item, dict) or set(item) != {"name", "flush_ms", "outages"}:
            raise ValueError("备机字段为 name、flush_ms、outages")
        replicas.append(Standby(
            name(item["name"], "备机名"),
            integer(item["flush_ms"], 1, 500, "每条远端持久化耗时"),
            span_list(item["outages"]),
        ))
    if len({replica.name for replica in replicas}) != len(replicas):
        raise ValueError("备机名称重复")
    return replicas


def _write_groups(item):
    group = None
    for key in GROUP_KEYS:
        if key in item and item[key] is not None:
            group = group_identifier(item[key], "组别")
            break
    groups = []
    for key in GROUP_LIST_KEYS:
        if key in item and item[key] is not None:
            value = item[key]
            if not isinstance(value, list) or not 1 <= len(value) <= 20:
                raise ValueError("凭条所属组须是不超过 20 项的数组")
            groups.extend(group_identifier(entry, "组别") for entry in value)
    if group is not None:
        groups.append(group)
    # Preserve order while removing duplicates.
    groups = tuple(dict.fromkeys(groups))
    return (groups[0] if groups else None), groups


def write_list(items):
    if not isinstance(items, list) or not 1 <= len(items) <= 200:
        raise ValueError("配置 1 到 200 条班次写入")
    allowed = {
        "code", "area", "arrival", "local_ms", "fallback",
        "write_code", "voucher_code", "ticket_code", "id", "写入号", "凭条号",
        "slope", "trail", "雪道",
        *GROUP_KEYS, *GROUP_LIST_KEYS,
    }
    writes = []
    for item in items:
        if not isinstance(item, dict) or set(item) - allowed:
            raise ValueError("写入字段为 code、area、arrival、local_ms、fallback 和可选 group")
        if type(item["fallback"]) is not bool:
            raise ValueError("fallback 必须是布尔值")

        def first_value(*keys):
            for key in keys:
                if key in item and item[key] is not None:
                    return item[key]
            return None

        group, groups = _write_groups(item)
        code_value = first_value("code", "write_code", "voucher_code", "ticket_code", "id", "写入号", "凭条号")
        area_value = first_value("area", "slope", "trail", "雪道")
        writes.append(Write(
            name(code_value, "班次写入号"), name(area_value, "雪道"),
            integer(item["arrival"], 0, 100_000, "到达时间"),
            integer(item["local_ms"], 1, 500, "本机持久化耗时"),
            item["fallback"], group, groups,
        ))
    if len({item.code for item in writes}) != len(writes):
        raise ValueError("写入号重复")
    return sorted(writes, key=lambda item: item.arrival)


def bind_top_level_groups(payload, writes):
    """Allow groups to be declared beside writes as IDs or code membership maps."""
    raw_groups = None
    for key in (
        "groups", "group_definitions", "group_plan", "grouping", "group",
        "commit_groups", "voucher_groups", "ticket_groups", "atomic_groups", "batch_groups",
    ):
        if key in payload:
            raw_groups = payload[key]
            break

    # Convenience spellings for "every write in this script is one atomic group".
    if raw_groups is None:
        for key in ("grouped", "atomic", "as_group", "whole_group", "group_writes", "atomic_writes"):
            if payload.get(key) is True:
                raw_groups = "G1"
                break

    group_by = payload.get("group_by", payload.get("groupBy"))
    if raw_groups is None and group_by in {"area", "雪道"}:
        raw_groups = {
            area: [write.code for write in writes if write.area == area]
            for area in dict.fromkeys(write.area for write in writes)
        }

    code_to_write = {write.code: write for write in writes}
    assignments = {write.code: list(write.groups) for write in writes}
    order = []

    if raw_groups is True:
        raw_groups = "G1"
    if isinstance(raw_groups, str):
        assign_all_to = raw_groups
        raw_groups = None

        def assign_all():
            group = group_identifier(assign_all_to, "组别")
            if group not in order:
                order.append(group)
            for write in writes:
                assignments[write.code].append(group)
        assign_all()
    elif raw_groups is None:
        return writes

    def assign(group, codes):
        group = group_identifier(group, "组别")
        if group not in order:
            order.append(group)
        if not isinstance(codes, list) or not 1 <= len(codes) <= 200:
            raise ValueError("组成员须是凭条号数组")
        for code in codes:
            code = name(code, "凭条号")
            if code not in code_to_write:
                raise ValueError(f"分组引用了不存在的凭条号 {code}")
            if group not in assignments[code]:
                assignments[code].append(group)

    if isinstance(raw_groups, dict):
        for group, value in raw_groups.items():
            if isinstance(value, dict):
                codes = None
                for key in ("writes", "codes", "members", "tickets", "write_codes", "member_codes", "凭条", "凭条号", "成员"):
                    if key in value:
                        codes = value[key]
                        break
                if codes is None:
                    raise ValueError(f"分组 {group} 须提供 writes 成员数组")
            else:
                codes = value
            assign(group, codes)
    elif isinstance(raw_groups, list):
        # A singular `group: [W1, W2]` is membership; plural `groups: [G1, ...]`
        # normally declares IDs, but a list containing code-like strings is also
        # accepted as one implicit group.
        singular_membership = "group" in payload and isinstance(payload.get("group"), list)
        if singular_membership and all(isinstance(item, str) and item in code_to_write for item in raw_groups):
            assign("G1", raw_groups)
        else:
            for index, item in enumerate(raw_groups):
                if isinstance(item, (str, int)) and not isinstance(item, bool):
                    # A bare ID only declares display/order; membership comes from writes.
                    group = group_identifier(item, "组别")
                    if group not in order:
                        order.append(group)
                elif isinstance(item, list):
                    assign(f"G{index + 1}", item)
                elif isinstance(item, dict):
                    group = None
                    for key in GROUP_KEYS + ("code", "id", "name"):
                        if key in item and item[key] is not None:
                            group = item[key]
                            break
                    if group is None:
                        raise ValueError("分组须提供 code 或 name")
                    codes = None
                    for key in ("writes", "codes", "members", "tickets", "write_codes", "member_codes", "凭条", "凭条号", "成员"):
                        if key in item:
                            codes = item[key]
                            break
                    if codes is None:
                        raise ValueError("分组须提供 writes 成员数组")
                    assign(group, codes)
                else:
                    raise ValueError("groups 须是组对象或组编号数组")
    elif raw_groups is not None:
        raise ValueError("groups 须是数组或对象")

    result = []
    for write in writes:
        groups = tuple(dict.fromkeys(assignments[write.code]))
        primary = groups[0] if groups else None
        if groups != write.groups or primary != write.group:
            result.append(replace(write, group=primary, groups=groups))
        else:
            result.append(write)
    return result


def parse(payload):
    if not isinstance(payload, dict):
        raise ValueError("请输入同步写入剧本")
    raw_standbys = payload.get("standbys")
    if raw_standbys is None:
        raw_standbys = payload.get("replicas")
    replicas = standby_list(raw_standbys)
    raw_writes = payload.get("writes")
    if raw_writes is None:
        for key in ("vouchers", "tickets", "records", "write_records", "凭条", "写入记录"):
            if payload.get(key) is not None:
                raw_writes = payload[key]
                break
    writes = bind_top_level_groups(payload, write_list(raw_writes))
    quorum_value = payload.get("quorum", payload.get("ack_quorum", payload.get("required_replicas")))
    crash_value = payload.get("failure_at", payload.get("crash_at", payload.get("failed_at")))
    promotion_value = None
    for key in ("promotion", "promoted", "promotion_source", "recovery_source", "takeover_replica"):
        if key in payload and payload[key] is not None:
            promotion_value = payload[key]
            break
    quorum = integer(quorum_value, 1, len(replicas), "同步确认数")
    crash = integer(crash_value, 1, 100_000, "主机故障点")
    promotion = name(promotion_value, "恢复来源")
    if promotion not in {replica.name for replica in replicas}:
        raise ValueError("恢复来源必须是已登记备机")
    return replicas, writes, quorum, crash, promotion
