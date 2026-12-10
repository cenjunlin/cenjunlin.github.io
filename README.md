# FR3 曲面喷涂覆盖路径规划研究网站

中文研究展示网站，按专题汇报的五章结构完整呈现：IKFlow / CppFlow 原理、FR3 迁移、四工件几何前端、覆盖与验收公式、MX 方法取舍、配对结果、失败前缀、姿态修复、法兰轨迹长度分解和分阶段耗时。

## 本地查看

在仓库根目录运行 `python -m http.server 8000`，访问 `http://localhost:8000`，也可直接打开 `index.html`。原生 HTML/CSS 与 MathML，无构建依赖及运行时 CDN。数学公式使用原生 MathML 排版，上下标、分式、求和和根式均可选择与缩放；请使用支持 MathML 的现代浏览器。

## 页面与资源

- `index.html`：完整研究主页，含章节导航、可横向滚动的数据表、数学公式及动画入口。
- `report.html`：详细阅读版，保留已有在线阅读地址。
- `replay/index.html`：四工件交互动画，约 19 MB，自带 Three.js、FR3 模型、轨迹和覆盖数据。支持播放、暂停、拖动进度、切换工件及视角。首页按需加载。
- `replay/*LICENSE.txt`、`replay/FRANKA-NOTICE.txt`：Three.js 与机器人模型许可及声明，动画 HTML 中也保留内嵌版本。
- `assets/table-data.json`：汇报前三张统计表的源数据，网页另提供 HTML 表格及原图对照。
- `assets/path-length-data.json`、`assets/images/table4_flange_path_length.png`：新增表 4 的数据与原图。统计保存的加密法兰 FK 轨迹，区间按终点 processing 标记分类，包含失败前缀。
- `scripts/build_content.py`：只读解析用户提供的 DOCX，重建两份详细页面；不复制或修改原文档。

更新内容时在仓库根目录执行：

```bash
python scripts/build_content.py /path/to/FR3机器人曲面喷涂覆盖路径规划_专题汇报.docx
```

统计数据与图片应同步更新至 `assets/`。脚本输出包含源文档 SHA256，用于确认输入文件未被改动。

## 数据边界与来源

正式四工件结果属于**数值辅助 CppFlow**，MX 为 McGovern–Xiao 启发实现。正文三种子正式复测与动画采用的集成测试轨迹应分别理解。动画按路点索引演示，不是执行时间参数化；虚拟足迹不代表实际漆膜或流量模型。

正文、方法图和统计表来自本地最新版专题汇报；机器人截图及自包含动画来自 `FR3-IKFlow-CppFlow/results/flange_visualization/`。论文方法图保留作者、原图位置和 DOI/arXiv 标注，权利归原作者所有。

网站当前版本不提供 DOCX 下载，也不包含 DOCX 文件。旧版本文件仍可能存在于 Git 历史中。本次更新不修改托管设置。

正文末尾仅保留参考文献，不展示本地实验数据与代码路径索引。
