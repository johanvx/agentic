# Zotero：笔记同步，PDF 链接

目标：Zotero 只同步元数据、笔记、标注。PDF 不进 Zotero 服务器，作为 linked file 放在 `files/reference/papers/`，由 Syncthing 和 restic 管理。

Zotero 的同步分两层。数据同步管元数据、笔记、标注、标签，免费无限。文件同步管 PDF，免费 300 MB。数据同步里还有一个“同步全文内容”开关，打开会上传 PDF 抽取的文本。见 [Syncing](https://www.zotero.org/support/sync) 和 [Sync 设置](https://www.zotero.org/support/preferences/sync)。

## 设置

1. **数据同步**：开启。
2. **同步全文内容**（Sync full-text content）：关闭。否则 PDF 的文字仍会上传，linked file 也挡不住。代价是跨设备全文搜索只能在本地有 PDF 的设备上做。
3. **文件同步**：开启 Zotero 文件同步，但下载设为“按需”（As needed）。这样只有临时 promote 的 PDF 上传，日常 PDF 不占配额。
4. **链接附件根目录**（Linked Attachment Base Directory）：设为 `~/files/reference`。每台设备都设，Zotero 存相对路径，macOS、Windows、Linux 才能解析同一个链接。见 [Advanced](https://www.zotero.org/support/preferences/advanced)。
5. **添加 PDF**：用“Link to File”，不要“Store Copy of File”。用 ZotMoov 自动移动、改名到 `papers/<author>-<year>-<shorttitle>.pdf`（命名见 `naming.md`）；ZotFile 是旧插件，Zotero 7 后不要再用。
6. **先清 `Zotero/storage`**：旧的 stored PDF、网页快照、图片都会占 300 MB。先看它有多大；不敏感的可以保留（保留就会上传），敏感的转成 linked。

文件同步是全局开关，不能按条目挑。linked 不上传，stored 全上传。所以“只同步一部分”靠 linked/stored 的区分，不靠开关。

**不要把 `~/Zotero` 放进 Syncthing 或 iCloud。** Zotero 官方明确说，把数据目录放在云同步文件夹里极可能损坏数据库。它只由 restic 备份，见 `restic.md`。见 [Syncing](https://www.zotero.org/support/sync) 的 Alternative Syncing Solutions。

## iPad

目前 Zotero iOS 只支持 stored files，不支持 linked files。官方在 [论坛回复](https://forums.zotero.org/discussion/109693/how-to-open-linked-files-in-ios-apps) 里明确说过；2026 年的 [iPad 工作流讨论](https://forums.zotero.org/discussion/129056/ipad-for-reading-annotating-pdf-books-then-sync-back) 仍按这个限制设计。

- 要在这台 iPad 读某篇：临时把它转成 stored（promote），同步，阅读并标注，再转回 linked（demote）。ZotMoov 可以双向；Zotero 内置的“Convert Linked Files to Stored Files”是单向。
- 一次只 promote 1-2 篇，读完就 demote。300 MB 够用。
- 标注在 Zotero 数据库里，不在 PDF 文件里；promote/demote 不会丢标注。
- 完全不想让 PDF 上线：关闭文件同步，iPad 用 Files/SMB 或外部 PDF 阅读器读；Zotero iOS 只看元数据和笔记，不能打开 PDF。外部阅读器的标注不会进 Zotero。

## 敏感文献

- linked file 不上传 PDF，但元数据、笔记、标注仍会同步。标题本身敏感时，不要放进同步的 Zotero 库。
- 敏感 PDF 放 `hub:/private/reference`，不参与 Syncthing，只在中枢链接；条目用一份本地 Zotero 配置（独立数据目录、关闭同步），或者干脆不进 Zotero，在 `private/reference/README.md` 手工记条目。
- `files/reference/papers` 是普通文献，`hub:/private/reference` 是敏感文献。两者不要混。

## 为什么不用 WebDAV

WebDAV 仍然是另一个文件同步仓库，iOS 打开 PDF 也仍要求 stored 文件。它不解决“不想自建仓库”和“不想 PDF 上网”，只多一套凭据要维护。除非你已经有现成的 WebDAV，否则不用。

## 参考

- [Zotero Syncing](https://www.zotero.org/support/sync)
- [Sync preferences](https://www.zotero.org/support/preferences/sync)
- [Advanced preferences](https://www.zotero.org/support/preferences/advanced)
- [iOS linked files](https://forums.zotero.org/discussion/109693/how-to-open-linked-files-in-ios-apps)
- [iPad promote/demote workflow](https://forums.zotero.org/discussion/129056/ipad-for-reading-annotating-pdf-books-then-sync-back)
