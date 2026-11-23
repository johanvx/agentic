# SMB：从零开始

SMB 是 Windows 的文件夹共享协议。macOS、Linux、iPad 都能挂载。文件留在中枢，笔记本不保存副本。它适合 `archive`、`private`、`data` 的按需只读访问，不适合日常编辑。

SMB 不是同步，也不是备份。

## 先建共享

### 中枢 Windows

1. 建一个本地用户 `fsuser`，只用来访问共享。不要用微软账户。
   Settings → Accounts → Other users → Add account → “I don't have this person's sign-in information” → “Add a user without a Microsoft account”。
   或者在管理员 PowerShell 里：

   ```powershell
   net user fsuser "换成一个强密码" /add
   ```

2. 建目录：`H:\hub\archive`、`H:\hub\private`、`H:\hub\data`。
3. 共享 `archive`：右键 → Properties → Sharing → Advanced Sharing → 勾选 Share this folder。Share name 写 `archive`。
4. Permissions → Add → `fsuser` → 只给 Read。把 `Everyone` 删掉。
5. Security 标签 → Edit → `fsuser` → Read & execute、List folder contents、Read。不要给 Write。`Users` 的写权限也去掉，管理员保留。
6. `private` 和 `data` 同样处理。Share name 分别写 `private`、`data`，都只读。

### 网络和防火墙

1. 当前网络设为 Private。Settings → Network & Internet → 当前连接 → Network profile type → Private。
2. Control Panel → Network and Sharing Center → Advanced sharing settings → 打开 network discovery 和 file and printer sharing（Private）。
3. Windows Defender Firewall → Allow an app → 勾选 File and Printer Sharing。
4. 用 Tailscale 时，Tailscale 网卡可能被标成 Public，445 会被挡。给 Tailscale 接口加一条入站规则，或把该网络设为 Private。
5. 记下主机名和 IP：`hostname`、`ipconfig`。Tailscale 用 `tailscale ip -4`。

在另一台 Windows 上测试：资源管理器打开 `\\hub\archive`，用 `fsuser` 登录。能看，不能写。

## MacBook

1. Finder → Go → Connect to Server。
2. 输入 `smb://hub/archive`，或 `smb://100.x.y.z/archive`（Tailscale IP）。
3. 选 Registered User，用户名 `fsuser`，密码是刚才设的。
4. 挂载后出现在 `/Volumes/archive`。
5. 终端也可以：

   ```bash
   open "smb://fsuser@hub/archive"
   ```

6. 测试只读：

   ```bash
   touch /Volumes/archive/test
   ```

   应该失败。成功说明权限没设对。

需要 `private` 时重复一次，地址换成 `smb://hub/private`。

不要长期自动挂载。按需连接，用完在 Finder 里推出。macOS 会把凭据存进 Keychain；换密码后先删旧条目。

## Linux

```bash
sudo apt install cifs-utils
```

建一个凭据文件 `~/.smbcredentials`：

```
username=fsuser
password=换成一个强密码
```

```bash
chmod 600 ~/.smbcredentials
sudo mkdir -p /mnt/archive
sudo mount -t cifs //hub/archive /mnt/archive \
  -o credentials=$HOME/.smbcredentials,uid=$(id -u),gid=$(id -g),ro,vers=3.0
```

`ro` 是只读。`vers=3.0` 不行就试 `3.1.1` 或 `2.1`。

要开机自动挂载，写 `/etc/fstab`：

```
//hub/archive /mnt/archive cifs credentials=/home/johan/.smbcredentials,uid=1000,gid=1000,ro,vers=3.0,nofail,x-systemd.automount 0 0
```

然后 `sudo mount -a`。

不要把密码写在命令行里，会进 shell 历史。

## iPad

1. Files app → Browse → 右上角 ... → Connect to Server。
2. 输入 `smb://hub/archive`，或 Tailscale IP。
3. 选 Registered User，用户名 `fsuser`。
4. 只读浏览，点开 PDF 用 PDF 阅读器看。不要编辑。

外网先开 Tailscale，再用 100.x 的 IP。

## 测试

1. 在中枢的 `archive` 里放一个 `README.md`。
2. 在 MacBook 的 `/Volumes/archive` 里能看到它。
3. 在 MacBook 里新建文件，应该失败。
4. 在 iPad 的 Files 里打开同一个文件夹，能看到并打开 PDF。
5. 断开 Tailscale，确认外网访问失败，而不是落到别的共享。

## 安全

- 不要把 445 端口映射到公网。远程访问用 Tailscale 或 WireGuard。
- 关闭 SMB1，关闭 guest。只用 SMB2/3。
- `fsuser` 只读，只访问 `archive`、`private`、`data`，不给管理员。
- 中枢开 BitLocker。共享目录在加密盘上。
- `private` 可以打开共享的 “Encrypt data access”，让 SMB 流量也加密。
- 定期检查共享权限，确认没有多出 `Everyone` 的写权限。

## 常见问题

- **macOS 看不到共享**：`smbutil view -g //fsuser@hub` 看列表；`nc -vz hub 445` 看端口。
- **拒绝访问**：共享权限和 NTFS 权限是两层，两层都要给 `fsuser` Read。用 `fsuser` 登录测试，不要用管理员账户。
- **Windows 凭据缓存**：macOS Keychain 里删掉旧密码，再连。
- **网络是 Public**：防火墙挡住 445。改成 Private，或给 Tailscale 接口加入站规则。
- **主机名不解析**：用 IP，尤其是 Tailscale 下用 100.x。
- **很慢或断线**：SMB 不适合跨公网编辑大文件。复制到本地，或在中枢上做。
- **iPad 连不上**：确认 SMB2/3、用户名密码、同一网络或 Tailscale。

## 第一周

1. 中枢建 `archive` 共享，只读。
2. MacBook 挂载，测试只读。
3. iPad Files 连接，打开一个 PDF。
4. 再建 `private`，确认只读。
5. `data` 最后，按需。

## 不要做

- 不要在 SMB 上直接编辑 Office 文件或数据库。
- 不要把 SMB 当同步或备份。
- 不要给 `private` 写权限。
- 不要把 445 暴露到公网。
