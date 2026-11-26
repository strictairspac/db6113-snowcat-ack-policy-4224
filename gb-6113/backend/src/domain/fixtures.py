BASE = {
    "quorum": 2,
    "failure_at": 105,
    "promotion": "北坡机房",
    "standbys": [
        {"name": "北坡机房", "flush_ms": 8, "outages": [[40, 120]]},
        {"name": "山脚机房", "flush_ms": 13, "outages": [[59, 76]]},
    ],
    "writes": [
        {"code": "SN-107", "area": "松槽道", "arrival": 12, "local_ms": 4, "fallback": False},
        {"code": "SN-108", "area": "石岭道", "arrival": 42, "local_ms": 4, "fallback": True},
        {"code": "SN-109", "area": "北坡道", "arrival": 57, "local_ms": 5, "fallback": False},
        {"code": "SN-110", "area": "松槽道", "arrival": 72, "local_ms": 3, "fallback": True},
        {"code": "SN-111", "area": "山脚道", "arrival": 93, "local_ms": 6, "fallback": True},
    ],
}
FIXTURES = [
    {
        "code": "SN-1124-BREAK",
        "title": "北坡机房线路维护",
        "description": "北坡接收链路恰在首条完结后断开；比较严格确认与允许降级的班次写入。",
        "payload": BASE,
    },
    {
        "code": "SN-1124-DURABLE",
        "title": "山脚机房恢复来源",
        "description": "故障时从山脚机房恢复，验证降级确认是否能由另一条副本链路保留。",
        "payload": {**BASE, "promotion": "山脚机房"},
    },
]

GROUP_PAYLOAD = {
    **BASE,
    "writes": [
        {**BASE["writes"][0], "fallback": True, "group": "SN-1124-G1"},
        {**BASE["writes"][1], "group": "SN-1124-G1"},
        {**BASE["writes"][2], "group": "SN-1124-G2"},
        {**BASE["writes"][3], "group": "SN-1124-G2"},
        {**BASE["writes"][4], "group": "SN-1124-G3"},
    ],
}
FIXTURES.append({
    "code": "SN-1124-GROUP",
    "title": "改派雪道凭条成组生效",
    "description": "迟到凭条不阻塞前面的顺序落盘；严格答复等待凑齐整组的备机，半组接管不生效。",
    "payload": GROUP_PAYLOAD,
})
