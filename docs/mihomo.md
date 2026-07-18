# Mihomo 系客户端

`templates/mihomo.example.yaml` 是第一份完整策略骨架，适用于 Mihomo 内核客户端，例如 Clash Verge Rev、Mihomo Party、FlClash 和 OpenClash。不同客户端可能会覆盖端口、局域网、DNS 或 TUN 设置，但节点 provider、策略组和规则 provider 的组合方式一致。

## 私有化配置

公开模板故意使用：

```text
https://substore.example.com/share/col/all?token=SUB_STORE_TOKEN
```

请在仓库之外复制模板，然后替换主机和 Token。不要将真实订阅地址提交到公开仓库。

## Sub-Store 兼容性

Mihomo 默认发送的 User-Agent 可能使 Sub-Store 返回 Base64 URI 列表，而 `proxy-providers` 需要包含 `proxies:` 的 YAML。模板通过下面的请求头固定输出格式：

```yaml
header:
  User-Agent:
    - clash.meta
```

不要移除该请求头，否则 provider 可能解析失败。

## 流量路径

```text
Sub-Store all 组合
        ↓ proxy-provider
节点选择 / 自动选择 / 故障转移
        ↑
AI / 开发服务 / 流媒体 / 广告拦截
        ↑
dist/mihomo/*.yaml
```

## 规则优先级

模板按以下顺序匹配：

1. `reject`
2. `ai`
3. `developer`
4. `streaming`
5. `direct`
6. `proxy`
7. `MATCH`

同一条规则不能存在于多个分类；构建器会拒绝跨分类冲突。
