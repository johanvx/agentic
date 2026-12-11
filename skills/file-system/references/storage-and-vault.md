# 冷存储、随身盘与加密隐私库（`archive` / `data` / `private`）

冷存储与隐私库围绕**多块移动硬盘（含随身加密盘）+ 可选端到端加密容器 + 可选局域网/Tailscale SMB** 组合运作，确保在家、在办公室、在出差途中都能顺畅访问。

---

## 1. 随身盘与冷存储布局（推荐主力方案）

在你的常驻外置盘与出差随身盘上使用统一的顶层目录：

```text
<drive>/
├── archive/
│   ├── dev/<area>/<project>/    # 由 fs.py archive 整体归档
│   └── files/...                # 归档的旧集合
├── data/
│   └── <project>/               # 大体量不可再生数据（仓库内仅留 data/README.md）
├── private/                     # 仅放在已开启整盘加密的盘上（或使用 Cryptomator 容器）
└── backups/
    └── restic/                  # restic 加密仓库（hub / private / laptop）
```

### 离线搜索冷存储（Hot Catalog）

冷存储不必一直插在电脑上：
- 每次用 `fs.py archive` 归档项目时，会自动把项目摘要、结果、Git 远程、数据路径与归档位置写入 `~/files/_catalog/archive.jsonl` 和 `CATALOG.md`（通过 Syncthing 同步到所有设备）。
- 出差未插硬盘时，执行 `fs.py catalog search "<关键词>"` 即可秒查历史归档。
- 接上外置盘后，可随时用 `fs.py catalog rebuild --archive-root "<drive>/archive"` 从冷存储反向重建完整索引。

### 整盘加密要求

- **macOS 专用盘**：磁盘工具格式化为 **APFS（加密）**。
- **macOS / Windows / Linux 跨平台随身盘**：文件系统用 **exFAT**（放普通 `archive/`、`data/`、`restic/` 加密库），敏感目录 `private/` 用 **Cryptomator** 或 **VeraCrypt** 加密容器包裹，避免裸明文存盘。

---

## 2. 敏感库 `private` 的两种安全访问模式

按个人使用频率任选其一或混用：

### 模式 A：随身加密盘 + 中枢加密卷（零云、零后台服务）
- 明文只在解锁后的中枢加密卷或随身加密盘里读取；用完推出硬盘。
- 适合低频访问证件、税单、合同的场景。

### 模式 B：Cryptomator / gocryptfs 加密容器同步到个人主力机（离线随时可用）
- 如果经常需要在 MacBook 上离线查阅护照、合同或学生成绩：
  1. 在 Syncthing 里建一个**独立共享**（例如 `vault-enc`，存放 Cryptomator 密文目录），**只共享给中枢与个人信任设备（MacBook），绝不勾选办公机**。
  2. 在 MacBook 上按需解锁容器挂载为虚拟卷读写，锁上即无明文落地。
- 相比 SMB，它在无网/飞机上同样可用，且无需维护 Windows 445 端口与防火墙。

> 无论哪种模式，**办公设备严禁出现 `~/private` 或学生成绩副本**（跑 `fs.py doctor --role office` 可自动审计）。

---

## 3. 可选：中枢只读 SMB 共享（家庭局域网 / Tailscale / iPad 访问）

当你在家里或通过 Tailscale 需要从 iPad / 笔记本临时只读浏览中枢硬盘上的 `archive` 或 `data` 时，可按需开启 SMB（**SMB 不是同步，也不是备份**）：

### 中枢 Windows 设置
1. 创建专用本地只读账户 `fsuser`（不要用微软账户）：
   ```powershell
   net user fsuser "<强密码>" /add
   ```
2. 分别右键 `archive`、`private`、`data` → **Properties → Sharing → Advanced Sharing**，删除 `Everyone`，仅给 `fsuser` 勾选 **Read**。
3. 在 **Security（NTFS）** 标签中同样仅给 `fsuser` 读权限（Read & execute / List / Read），去掉 `Users` 写权限。
4. 网络类型设为 **Private**，防火墙允许 File and Printer Sharing；使用 Tailscale 时确保 Tailscale 网卡未拦截 445 端口。**严禁把 445 端口暴露到公网**。

### 客户端挂载约定

由于分别共享了独立目录，各平台按需挂载对应共享名：

- **macOS**：Finder → `⌘K` → `smb://fsuser@<hub-or-tailscale-ip>/archive`，挂载点为 `/Volumes/archive`（用完即推出，不长期自动挂载）。
- **Linux**：安装 `cifs-utils`，凭据放 `~/.smbcredentials`（`chmod 600`），只读挂载到 `/mnt/archive`：
  ```bash
  sudo mount -t cifs //<hub-or-tailscale-ip>/archive /mnt/archive \
    -o credentials="$HOME/.smbcredentials",uid="$(id -u)",gid="$(id -g)",ro,vers=3.0
  ```
- **iPad**：Files app → Connect to Server → `smb://<hub-or-tailscale-ip>/archive`，只读浏览 PDF，不直接编辑。

### SMB 安全底线
- 关闭 SMB1 与 guest；只用 SMB2/3；`private` 共享建议开启 “Encrypt data access”。
- 绝不在 SMB 上直接编辑 Office 文件或数据库；需要修改时先拷贝到本地加密卷或直接在中枢操作。
