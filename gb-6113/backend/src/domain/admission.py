from .aliases import FlexList
from .flush import flush_timeline
from .groups import GroupRow, MetricSet, build_groups, is_grouped


def _write_row(write, local_at, remote, quorum, crash, promoted, timeout):
    strict_at = sorted(remote.values())[quorum - 1]
    deadline = local_at + timeout
    cutoff = min(strict_at, deadline) if write.fallback else strict_at
    strict_ok = strict_at <= crash
    planned_ok = cutoff <= crash
    fell_back = planned_ok and cutoff < strict_at
    available_after_crash = remote[promoted] <= crash
    loses = planned_ok and not available_after_crash
    row = {
        "写入号": write.code,
        "雪道": write.area,
        "本机落盘 ms": local_at if local_at <= crash else None,
        "严格答复 ms": strict_at if strict_ok else None,
        "按策略答复 ms": cutoff if planned_ok else None,
        "答复路径": "本地降级" if fell_back else ("同步确认" if planned_ok else "故障前未答复"),
        "目标落盘 ms": remote[promoted] if available_after_crash else None,
        "恢复时缺失": "已答复但缺失" if loses else ("可恢复" if available_after_crash else "未答复"),
    }
    return row, strict_ok, planned_ok, loses


def simulate_legacy(writes, replicas, quorum, crash, promoted, timeout):
    rows = []
    strict_responses = fallback_responses = promotion_loss = 0
    for write, local_at, remote in flush_timeline(writes, replicas):
        row, strict_ok, planned_ok, loses = _write_row(
            write, local_at, remote, quorum, crash, promoted, timeout
        )
        strict_responses += strict_ok
        fallback_responses += planned_ok
        promotion_loss += loses
        rows.append(row)
    return rows, strict_responses, fallback_responses, promotion_loss


def simulate_detail(writes, replicas, quorum, crash, promoted, timeout, group_order=()):
    if not is_grouped(writes):
        rows, strict, planned, lost = simulate_legacy(
            writes, replicas, quorum, crash, promoted, timeout
        )
        metrics = {
            "严格答复": strict,
            "策略答复": planned,
            "已答复缺失": lost,
        }
        return {
            "mode": "write",
            "rows": rows,
            "write_rows": rows,
            "groups": [],
            "metrics": metrics,
            "strict": strict,
            "planned": planned,
            "lost": lost,
        }

    timeline, groups, stats, primary_by_code = build_groups(
        writes, replicas, quorum, crash, promoted, timeout, group_order
    )
    group_by_id = {group["组别"]: group for group in groups}
    write_rows = []
    strict_write_responses = planned_write_responses = write_loss = 0
    for write, local_at, remote in timeline:
        row, strict_ok, planned_ok, loses = _write_row(
            write, local_at, remote, quorum, crash, promoted, timeout
        )
        strict_write_responses += strict_ok
        planned_write_responses += planned_ok
        write_loss += loses
        group_id = primary_by_code.get(write.code)
        if group_id is not None:
            group = group_by_id[group_id]
            # Keep each slip's own disk/ack timeline: early slips are not blocked
            # by a late group member.  Group-level commitment columns are explicit
            # and also available through the shadow group row aliases.
            evidence_row = GroupRow({
                **row,
                "组别": group_id,
                "group_code": group_id,
                "group_id": group_id,
                "所属组": list(write.groups or (group_id,)),
                "fallback": write.fallback,
                "允许降级": write.fallback,
                "整组严格答复 ms": group["严格答复 ms"],
                "严格整组答复 ms": group["严格答复 ms"],
                "整组答复 ms": group["整组答复 ms"],
                "整组按策略答复 ms": group["按策略答复 ms"],
                "按策略整组答复 ms": group["按策略答复 ms"],
                "整组答复路径": group["答复路径"],
                "整组主机落盘齐全 ms": group["主机落盘齐全 ms"],
                "整组目标落盘 ms": group["目标落盘 ms"],
                "整组接管状态": group["接管状态"],
                "整组恢复时缺失": group["恢复时缺失"],
            })
            evidence_row.shadow = group
            write_rows.append(evidence_row)
        else:
            write_rows.append(row)

    rows = FlexList(write_rows, groups)
    metrics = MetricSet({
        "严格答复": stats["strict"],
        "策略答复": stats["planned"],
        "已答复缺失": stats["lost"],
        "严格整组答复": stats["strict"],
        "整组严格答复": stats["strict"],
        "整组策略答复": stats["planned"],
        "策略整组答复": stats["planned"],
        "整组答复": stats["planned"],
        "答复组": stats["planned"],
        "严格组": stats["strict"],
        "丢失组": stats["lost"],
        "整组丢失": stats["lost"],
        "已答复整组丢失": stats["lost"],
        "已答复组丢失": stats["lost"],
        "丢失组数": stats["lost"],
    })
    return {
        "mode": "group",
        "rows": rows,
        "write_rows": write_rows,
        "groups": groups,
        "metrics": metrics,
        "strict": stats["strict"],
        "planned": stats["planned"],
        "lost": stats["lost"],
        "write_strict": strict_write_responses,
        "write_planned": planned_write_responses,
        "write_lost": write_loss,
    }


def simulate(writes, replicas, quorum, crash, promoted, timeout):
    """Back-compatible four-value simulation entry point.

    Rows remain addressable by write code.  For grouped scripts the same rows
    also expose the atomic group's timings/status; ``simulate_detail`` and
    ``result["groups"]`` contain one row per group.
    """
    detail = simulate_detail(writes, replicas, quorum, crash, promoted, timeout)
    return detail["rows"], detail["strict"], detail["planned"], detail["lost"]


simulate_group = simulate
simulate_atomic = simulate_detail
