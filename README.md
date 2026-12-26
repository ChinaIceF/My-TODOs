<p align="center">  
  
  <a href="#">
    <img src="https://github.com/ChinaIceF/My-TODOs/blob/main/assets/readme/my-todos.png?raw=true" alt="head-image"  >
  </a>
  
  <h2 align="center">My-TODOs</h2>
  <p align="center">基于 <a href="https://github.com/ChinaIceF/PyQt-SiliconUI/">PyQt-SiliconUI</a> 编写的跨平台桌面待办小工具</p>


### 如何使用
* 在右侧下载最新的 Release，解压并运行即可
* 如果你需要开机自启，请参照网上的方法将本应用添加到自启

#### 窗口和系统托盘
* 主窗口打开时也不占用任务栏，点击顶部的「－」可隐藏窗口并保留托盘图标。单击托盘里的日历图标，或重新打开快捷方式，即可唤回同一窗口。如果系统托盘不可用，窗口会最小化到任务栏。
* 点击「×」或右键托盘图标选择「退出 My-TODOs」即可结束程序。Windows 可能将图标放在任务栏右侧的「显示隐藏的图标」菜单中。

#### 任务总览与每日回顾
* 点击顶部的主页图标展开「任务总览」，查看待办、今日完成和累计完成数。点击卡片右上角的日历选择日期，任务按完成时间倒序显示。再次点击主页图标可返回待办列表。
* 勾选后任务会加上删除线，当天可取消勾选。点击右侧垃圾桶，再选择「删除任务及完成记录」可永久删除，点击菜单外可取消。按电脑本地日期跨天后，已完成任务自动从主列表移除，未完成任务继续保留。
* 新增、勾选和撤销会立即保存。首次修改时，旧版 `todos.ini` 会转为 JSON 格式，文件名不变。完成记录和待办都保存在这个文件中。如需回退旧版，请提前备份原文件。

#### Windows 启动与打包

* **免安装版**：双击 `My-TODOs.exe`。请放在可写目录。设置与任务保存在程序旁的 `options.ini` 和 `todos.ini`，升级时请保留这两个文件。
* **从源码启动**：使用 64 位 Python 3.12，双击 `run.cmd`。首次运行需联网安装 `requirements.txt` 中的依赖。脚本使用独立环境 `%LOCALAPPDATA%\My-TODOs\venv`，避免中文项目路径造成 Qt 插件定位异常。项目已包含所需的 SiUI 代码。
* **检查环境**：在 PowerShell 中运行 `.\run.cmd --check`。程序会初始化 Windows 图形界面并自动退出，不修改任务或设置。
* **重新打包**：在 PowerShell 中运行 `.\build.cmd`，脚本安装打包依赖并在项目根目录生成 `My-TODOs.exe`，包含 Qt 插件和图标资源。打包前请退出正在使用的同名程序。

### 第三方资源
本项目使用了部分来自 [FlatIcon](https://flaticon.com) 的图标。 

### License
本项目采用 GPL v3.0 license，转载时需注明项目链接

