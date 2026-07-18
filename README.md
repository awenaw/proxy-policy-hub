# proxy-policy-hub

统一维护代理分流规则，并为多个客户端生成稳定的远程规则文件。

这个仓库只管理“流量属于哪个分类”，不保存节点、订阅 Token、密码或其他凭据。节点由 Sub-Store 等订阅管理工具提供，客户端模板负责把节点、策略组和规则组合起来。

## 工作方式

```text
rules/source/*.list
        ↓ python3 scripts/build.py
dist/{mihomo,quantumult-x,surge,loon,shadowrocket}/*
        ↓ 客户端定时更新
策略组选择对应节点
```

人工只修改 `rules/source`。`dist` 是自动生成产物，不应直接编辑。

## 初始分类

| 分类 | 用途 | 建议策略 |
| --- | --- | --- |
| `ai` | AI 服务 | AI / 节点选择 |
| `developer` | GitHub、软件包和容器服务 | 开发者 / 节点选择 |
| `streaming` | 视频和音乐流媒体 | 流媒体 |
| `proxy` | 通用代理站点 | 节点选择 |
| `direct` | 本地网络和常用国内服务 | DIRECT / direct |
| `reject` | 明确需要阻止的域名 | REJECT / reject |

`reject` 默认留空。拦截规则的误判影响较大，应按自己的需求逐步添加。

## 编辑规则

统一规则源使用简单的逗号分隔格式：

```text
DOMAIN,api.example.com
DOMAIN-SUFFIX,example.com
DOMAIN-KEYWORD,example
IP-CIDR,192.0.2.0/24
IP-CIDR6,2001:db8::/32
```

支持空行和以 `#` 开头的注释。构建器会检查格式、IP 网段、重复项以及跨分类冲突。

```bash
python3 scripts/build.py
python3 scripts/build.py --check
```

## 客户端产物

- Mihomo / Clash Meta / Stash：`dist/mihomo/*.yaml`
- Quantumult X：`dist/quantumult-x/*.list`
- Surge：`dist/surge/*.list`
- Loon：`dist/loon/*.list`
- Shadowrocket：`dist/shadowrocket/*.list`

完整的组合示例见 [`templates`](templates)。把示例中的 `SUB_STORE_TOKEN` 替换为自己的 Token；不要将包含真实 Token 的配置提交到公开仓库。

Mihomo 系客户端的组合方式、Sub-Store User-Agent 兼容处理和规则优先级见 [`docs/mihomo.md`](docs/mihomo.md)。

## 更新流程

1. 修改一个或多个 `rules/source/*.list`。
2. 运行 `python3 scripts/build.py`。
3. 提交源文件与生成后的 `dist`。
4. GitHub Actions 会验证生成结果是否与规则源一致。
5. 客户端按自己的更新间隔自动获取新规则。

## 安全说明

- 仓库公开时，不要提交订阅链接中的真实 Token。
- 规则命中顺序由客户端模板决定；一般建议采用 `reject → 特殊业务 → direct → proxy → final`。
- 引入第三方规则前，应检查其许可证、数据来源及误判风险。
