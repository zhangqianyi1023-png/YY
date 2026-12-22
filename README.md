# <img src="assets/HT_Logo_Icon.svg" width="36" height="36" alt=""> 蘅桐智算 HENGTONG AI

企业级 AI Agent 服务官网，包含服务流程、六个行业方案、交付标准和预约咨询。首页支持在弹窗或页内填写同一份预约表单，手机端可点选行业查看方案。

**运行完整预约流程需要 Python 后端。** 静态托管可以展示网站，但单独部署到 GitHub Pages 无法保存预约或发送邮件。邮件转发尚未验证到达收件箱，上线前请完成文末的检查。

## 本地运行

使用 Python 3.10 或更高版本，仅依赖标准库。在仓库根目录执行以下命令。

```sh
python server.py
```

Windows PowerShell 也可运行 `./start.ps1`。打开 [本地首页](http://127.0.0.1:8766/) 或 [预约咨询](http://127.0.0.1:8766/#contact)，按 `Ctrl+C` 停止前台服务。服务默认只监听本机回环地址。

## 页面与交互

- **首页预约**　点击顶部、首屏或悬浮导航中的「预约咨询」打开弹窗。点击关闭按钮、弹窗外部或按 `Esc` 可退出。弹窗与页内区域共用表单，在当前页面关闭后再打开会保留输入。
- **行业详情页**　点击「预约咨询」返回首页的 `#contact` 咨询区。分享该锚点链接也能直接定位到页内表单。
- **移动端**　视口宽度不超过 900px 时，首页的三步服务流程紧凑排列，六个行业通过按钮切换，四项交付标准排成两列。小屏上的长内容可纵向滚动。

## 修改网站

| 修改内容 | 文件或目录 |
| --- | --- |
| 首页文案、行业摘要、交互动效、预约弹窗 | [index.html](index.html) |
| 页头标志、手机端公共样式及页尾公众号布局 | [css/mobile.css](css/mobile.css) |
| 行业详情页数据、模板与生成逻辑 | [build.py](build.py) |
| 行业配图 | [assets/scenes/](assets/scenes/) |
| 页头标志 | [assets/HT_Logo_HengtongAI.svg](assets/HT_Logo_HengtongAI.svg) |
| 浏览器标签和悬浮导航图标 | [assets/HT_Logo_Icon.svg](assets/HT_Logo_Icon.svg) |
| 公众号二维码 | [assets/wechat.jpg](assets/wechat.jpg) |
| 预约接口、数据存储和邮件转发 | [server.py](server.py) |
| 接口测试 | [test_server.py](test_server.py) |

### Logo 与浏览器图标

| 显示位置 | 使用的 SVG | 网页效果 |
| --- | --- | --- |
| 首页及六个行业页的页头 | `HT_Logo_HengtongAI.svg` | 浅白色图标和字标，宽度随视口在 96–126px 之间调整 |
| 首页悬浮导航 | `HT_Logo_Icon.svg` | 26 × 26px 浅白色图标，点击返回顶部 |
| 浏览器标签页（Favicon） | `HT_Logo_Icon.svg` | 保留原始彩色图标，七个页面均通过 `rel="icon"` 引用 SVG，仓库未提供单独的 `favicon.ico` |

两个 SVG 原件保留原始配色。深色页头通过 CSS 蒙版显示浅白色（`#f1f3ff`）。调整尺寸和图文间距时，在 `css/mobile.css` 的 `.brand` 中修改 `width` 和 `--logo-gap`（当前为 6px）。如果更换了不同构图的横版标志，检查 `clip-path` 的 34% 分界是否仍在图标与文字之间。

更新公共样式后，如浏览器仍显示旧版，可同步修改 `index.html` 和 `build.py` 中的样式表版本参数（当前为 `?v=ht-logo2`），再重新生成行业页。

### 行业内容与页面生成

行业详情包括 [AI 企业落地](scenarios/enterprise.html)、[AIGC](scenarios/aigc.html)、[金融](scenarios/finance.html)、[供应链](scenarios/supply-chain.html)、[电商广告](scenarios/ecommerce-ads.html) 和 [出海咨询](scenarios/global.html)。

修改 `build.py` 后运行以下命令，检查并提交生成的六个 HTML 文件。生成过程会覆盖 `scenarios/` 下的对应页面。首页的行业摘要单独维护，修改行业名称时还需同步检查后端的 `SCENES` 和 `NEEDS`。

```sh
python build.py
git diff -- scenarios
```

### 公众号与企业微信

页尾的微信公众号二维码使用 `assets/wechat.jpg`，显示尺寸为 86 × 86px，点击可查看原图。预约表单「你的需求」下方单独预留了企业微信二维码位置。取得顾问二维码后，将图片放入 `assets/`，替换 `index.html` 中 `.work-qr` 内的占位文字即可，页内表单与弹窗会同步更新。

## 预约与邮件

表单向同源的 `POST /api/consult` 提交 JSON。姓名和手机或微信必填，公司、关注场景、服务需求和补充说明选填。后端验证来源与字段，先写入 SQLite，再通过 FormSubmit 转发到 `server.py` 中的 `ADVISOR`。无需配置 SMTP 密码。

| HTTP 状态 | 含义 |
| --- | --- |
| 200 | 预约已保存，转发服务已接受请求，实际投递以收件箱为准 |
| 202 | 预约已保存，邮件待处理，访客无需重复提交 |
| 400 / 403 / 413 / 415 | 字段、来源、请求大小或内容类型校验失败 |
| 429 | 当前服务进程在 60 秒内已接受 5 次有效请求 |
| 503 | 本地存储失败，需要检查目录权限和磁盘空间 |

数据库位于仓库上一级的 `yy-consultations.sqlite3`，首次有效提交时创建。表名为 `consultations`，时间按 UTC 记录。数据库含联系人信息，请限制访问、定期清理，并避免将数据库或备份上传到仓库。

可在仓库根目录只读查询预约编号、创建时间和转发状态。

```sh
python -c "import sqlite3; db=sqlite3.connect('file:../yy-consultations.sqlite3?mode=ro',uri=True); print(db.execute('SELECT id,created,status FROM consultations ORDER BY id DESC LIMIT 20').fetchall())"
```

待处理记录不会自动重发。确认收件箱中没有对应编号的邮件、转发服务可用后，再执行批量重试。遇到第一条失败记录时命令会停止。请求超时可能发生在服务已接受邮件之后，重复执行可能造成重复通知。

```sh
python server.py --retry
```

## 测试与上线检查

```sh
python -m unittest test_server
git diff --check
```

测试使用临时数据库并模拟 FormSubmit 响应，不发送真实邮件。手动检查时可在手机和桌面打开预约弹窗，选择场景、关闭再打开，确认内容保留，并检查空表单提示。

上线前还需完成以下步骤。

1. 使用适合生产环境的服务托管接口，配置 HTTPS 和同源反向代理，确保 `/api/consult` 可用。仓库中的 Python HTTP 服务用于本地预览。
2. 将环境变量 `YY_SITE_ORIGIN` 设为网站的完整来源，例如 `https://www.example.com`，不含路径及末尾斜杠。重试时使用相同配置。
3. 给数据库配置持久化目录与访问权限，核对个人信息收集、第三方转发和保留期限的说明。
4. 用测试内容提交预约，检查 FormSubmit 激活邮件和垃圾邮件夹，按提示完成激活。再次测试并核对收件箱、预约编号及数据库状态。当前本机曾遇到转发超时和 HTTP 403，模拟测试通过不能证明邮件已送达。
