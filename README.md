# FR3 曲面喷涂覆盖路径规划研究网站

以最新版《FR3机器人曲面喷涂覆盖路径规划_专题汇报.docx》为依据的中文研究展示网站，包含方法迁移、四工件几何任务、独立验收、配对对照、失败前缀、姿态修复及耗时分析。

## 本地查看

直接用浏览器打开 `index.html`，或在仓库根目录运行：

```bash
python -m http.server 8000
```

浏览器访问 `http://localhost:8000`。站点为原生 HTML/CSS，无构建步骤、无 CDN、无运行时外部依赖。适配桌面与移动端，数据表可横向滚动，图片可点击查看原图。

## 文件

- `index.html`：研究展示主页。
- `report.html`：完整汇报文字存档；原始排版、表格及插图见 DOCX。
- `assets/style.css`：响应式样式、键盘焦点和打印样式。
- `assets/images/`：汇报图表及本地 FR3 离线回放截图。
- `downloads/FR3-surface-coverage-report.docx`：本次采用的最新版完整汇报。
- `.nojekyll`：为后续静态托管准备。

## 内容与来源

正式四工件结果属于**数值辅助 CppFlow**，MX 属于 McGovern–Xiao 启发实现；两者与论文原方法的复用边界在网页中说明。实验是法兰和虚拟足迹的离线规划，不代表实机喷涂或漆膜验证。

图表与数据来自用户本地专题汇报；机器人截图来自 `FR3-IKFlow-CppFlow/results/flange_visualization/preview_case1_v3.png`。论文方法图在页面中保留作者、原图位置和 DOI/arXiv 标注，权利归原作者所有。

本次仅提交网站源文件，**未启用 GitHub Pages，也未配置部署工作流**。
