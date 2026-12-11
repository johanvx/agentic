# Zotero：笔记同步，PDF 链接

目标：Zotero 只同步元数据、笔记与标注；PDF 不进 Zotero 服务器，作为 linked file 平铺在 `~/files/reference/papers/`，由 Syncthing 和 restic 管理。

Zotero 同步分两层：数据同步（元数据、笔记、标注、标签）免费无限；文件同步（PDF）免费 300 MB。数据同步里另有“同步全文内容”开关，打开会上传 PDF 抽取文本。见 [Zotero Syncing](https://www.zotero.org/support/sync) 与 [Sync 设置](https://www.zotero.org/support/preferences/sync)。

## 设置

1. **数据同步**：开启。
2. **同步全文内容**（Sync full-text content）：关闭。否则 linked PDF 的正文仍会上传。
3. **文件同步**：开启并把下载设为“按需”（As needed），以便只同步临时 promote 给 iPad 的少量 PDF。
4. **链接附件根目录**（Linked Attachment Base Directory）：在每台桌面设备都设为 `~/files/reference`（见 [Advanced 设置](https://www.zotero.org/support/preferences/advanced)），让 macOS / Windows / Linux 共享同一套相对路径。
5. **添加 PDF**：使用“Link to File”，配合 **ZotMoov** 自动移动并改名为 `papers/<surname>-<year>-<shorttitle>.pdf`（见 `references/naming.md`）。Zotero 7 及之后不要使用已淘汰的 ZotFile。
6. **清理旧 `Zotero/storage`**：已有非敏感 PDF 尽量转为 linked file，敏感 PDF 迁出到 `private/reference/`。

**红线：绝不要把 `~/Zotero` 数据目录放进 Syncthing 或 iCloud。** Zotero 使用 SQLite 数据库，云/文件同步极易损坏库文件；它只由 restic 定期备份（见 `references/restic.md`）。

## iPad 工作流

Zotero iOS 仅支持 stored files，不支持 linked files。

- 需要在 iPad 阅读并标注某篇文献：在桌面端用 ZotMoov 临时转为 stored（promote）→ 同步到 iPad 阅读标注 → 读完转回 linked（demote）。
- 一次只 promote 1–2 篇，300 MB 免费配额足够用；标注保存在 Zotero 数据库里，promote/demote 不会丢失。
- 若完全不想让 PDF 走 Zotero 服务器：关闭文件同步，改用 Files app 打开随身盘 / SMB / 导出 PDF 阅读（但外部阅读器的标注不会回写 Zotero）。

## 敏感文献

- linked file 不上传 PDF，但条目标题与笔记仍会同步到 Zotero 服务器。标题本身涉密时，不要放入联网同步的 Zotero 库。
- 敏感 PDF 放 `private/reference/`，在本地独立未同步配置或 `private/reference/README.md` 中索引，不与 `~/files/reference/papers/` 混放。

## 为什么不用 WebDAV

WebDAV 仍是额外一套需维护凭据的存储服务，且 iOS 仍要求 stored 模式。除非已有现成 WebDAV，否则直接用 Syncthing + ZotMoov 即可。
