# NAS 空间体检助手

一个面向本地文件夹和已挂载 NAS 目录的只读空间盘点工具。它生成重复文件、大文件和空文件报告，帮助用户在整理之前了解空间占用。

> 本项目为绿联 AI NAS 黑客松作品原型，尚未在绿联 AI NAS 实机上验证。脚本不会删除、移动或重命名源文件。

## 功能

- **重复内容识别**：先按文件大小筛选，再用 SHA-256 比较非空文件的内容。
- **空间概览**：统计文件数量、总大小和重复内容理论可节省空间。
- **快速排查**：列出最大的 20 个文件、空文件和扫描异常。
- **双格式报告**：生成可在浏览器打开的 HTML 和便于进一步处理的 JSON。

## 环境要求

- Python 3，无需安装第三方依赖。
- Windows、macOS 或 Linux；NAS 路径需要事先挂载，并且当前用户具有读取权限。
- 报告输出目录必须位于扫描目录之外。

## 快速开始

克隆仓库并进入目录：

```bash
git clone https://github.com/tupac901/nas-space-audit.git
cd nas-space-audit
```

扫描指定目录并生成报告：

```bash
python scripts/scan.py "待扫描目录" --output "报告输出目录"
```

例如，在 Windows PowerShell 中：

```powershell
python scripts/scan.py "Z:\资料" --output "C:\nas-audit-report"
```

在 macOS 或 Linux 中：

```bash
python3 scripts/scan.py "/mnt/nas/documents" --output "$HOME/nas-audit-report"
```

运行完成后，打开输出目录中的 `report.html`，或读取 `report.json`。报告输出路径若不存在，脚本会尝试创建；同名报告文件会被覆盖。

## 作为 Skill 使用

将本仓库中的 Skill 文件按照宿主工具的安装方式加载，入口文件为 [`SKILL.md`](SKILL.md)。向助手指定需要检查的目录以及扫描目录之外的报告目录。具体安装步骤取决于所使用的助手环境。

## 使用边界

- **重复不等于可删除**：同内容文件可能是有意保留的备份或不同项目的副本。报告仅供人工核对。
- 脚本跳过符号链接；空文件单独列出，不计入重复节省空间。
- 无法读取或扫描期间发生变化的文件会记录为异常，结果可能不完整；报告是扫描时的快照。
- 大目录和大文件需要读取磁盘内容，扫描可能耗时。报告可能包含敏感文件路径，分享前请检查。

## 运行测试

```bash
python -m unittest discover -s tests -v
```

当前测试使用临时目录验证重复文件与空文件统计，并不代表已覆盖所有文件系统或 NAS 设备。

## 项目结构

```text
├── SKILL.md             # Skill 触发条件、工作流和约束
├── scripts/scan.py      # 只读扫描与报告生成
└── tests/test_scan.py   # 基础功能测试
```

本项目使用 Python 标准库；Python 本身的许可信息见 [Python 许可说明](https://docs.python.org/3/license.html)。
