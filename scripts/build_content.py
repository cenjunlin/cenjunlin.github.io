"""Build the detailed research article from the source DOCX without changing it.
Usage: python scripts/build_content.py /path/to/source.docx
"""
from pathlib import Path
import sys, zipfile, xml.etree.ElementTree as ET, html, re, json, hashlib
ROOT=Path(__file__).resolve().parents[1]
source=Path(sys.argv[1]); original_hash=hashlib.sha256(source.read_bytes()).hexdigest()
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
NS={'w':W,'a':'http://schemas.openxmlformats.org/drawingml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
z=zipfile.ZipFile(source); body=ET.fromstring(z.read('word/document.xml')).find('w:body',NS)
rels={e.attrib['Id']:e.attrib['Target'] for e in ET.fromstring(z.read('word/_rels/document.xml.rels'))}
H=html.escape
# Native MathML keeps mathematics local, selectable and readable without a CDN.
def tag(t,*a): return '<'+t+'>'+''.join(a)+'</'+t+'>'
def v(s):return tag('mi',H(s))
def num(s):return tag('mn',str(s))
def op(s):return tag('mo',H(s))
def txt(s):return tag('mtext',H(s))
def row(*a):return tag('mrow',*a)
def sub(a,b):return tag('msub',a,b)
def sup(a,b):return tag('msup',a,b)
def frac(a,b):return tag('mfrac',a,b)
def norm(a):return sub(row(op('‖'),a,op('‖')),num(2))
def par(a):return row(op('('),a,op(')'))
def summ(a,idx='i'):return row(sub(op('∑'),v(idx)),a)
def fun(name,a):return row(v(name),par(a))
def eq(a,b):return row(a,op('='),b)
def var(s,i):return sub(v(s),v(i))
def hat(s,i):return sub(tag('mover',v(s),op('^')),v(i))
def math(label,*expr):
 return '<div class="equation"><p class="equation-label">'+H(label)+'</p>'+''.join('<math xmlns="http://www.w3.org/1998/Math/MathML" display="block">'+e+'</math>' for e in expr)+'</div>'
I=var('I','ik');wi=var('w','j');hj=var('H','j');bj=var('B','j');dq=var('Δq','ij')
formulas={}
formulas[34]=math('单点逆解的两种成功率',eq(txt('候选合格率'),frac(summ(summ(I,'k')),row(v('G'),op('·'),v('K')))),eq(txt('目标有解率'),frac(summ(row(sub(v('max'),v('k')),par(I))),v('G'))))
formulas[53]='<p>取活动三角面 <i>f</i>，面积为 <i>A<sub>f</sub></i>，最长边为 ℓ。覆盖半径 <i>r</i> = 20 mm。先确定基础细分数，再加倍细分；每面产生 <i>n</i>² 个等面积子三角形，取其重心为采样点，并赋予面积权重。大、小三角面对覆盖率的贡献均按真实面积计算。</p>'+math('三角面细分与采样权重',eq(var('n','0'),fun('max',row(num(1),op(','),op('⌈'),frac(v('ℓ'),frac(v('r'),num(2))),op('⌉')))),eq(v('n'),row(num(2),var('n','0'))),eq(wi,frac(var('A','f'),sup(v('n'),num(2)))))
formulas[55]=math('轴向深度与横向距离',eq(v('d'),row(var('x','j'),op('−'),v('o'))),eq(v('s'),row(v('d'),op('·'),v('a'))),eq(v('ρ'),norm(row(v('d'),op('−'),v('s'),v('a')))))
formulas[58]=math('活动面覆盖率',eq(txt('活动面覆盖率'),row(num(100),op('%'),op('×'),frac(summ(row(wi,hj),'j'),summ(wi,'j')))))
formulas[60]=math('特征带覆盖率',eq(txt('特征带覆盖率'),row(num(100),op('%'),op('×'),frac(summ(row(wi,bj,hj),'j'),summ(row(wi,bj),'j')))))
formulas[68]=math('节点跟踪误差',eq(fun('eₚ',v('i')),norm(row(hat('p','i'),op('−'),var('p','i')))),eq(fun('eᵣ',v('i')),fun('angle',row(sup(var('R','i'),v('T')),hat('R','i')))))
relrot=row(sup(var('R','i'),v('T')),hat('R','i'))
formulas[69]=math('完整姿态旋转误差',eq(fun('angle',relrot),fun('arccos',fun('clip',row(frac(row(fun('tr',relrot),op('−'),num(1)),num(2)),op(','),num(-1),op(','),num(1))))))+'<p>angle 表示相对旋转的最小旋转角。clip 将浮点结果限制在 [−1, 1]，避免反余弦因数值误差超出定义域。代码用相对旋转的 magnitude() 返回弧度，节点表再乘 180/π 转为度。每条路径的最大误差取全部节点的最大值；均值为算术平均，P95 为节点误差的 0.95 分位数。</p>'
formulas[70]=math('法兰路径长与关节路径长',eq(var('L','p'),row(summ(norm(row(var('p','i+1'),op('−'),var('p','i')))),txt('  (m)'))),eq(var('L','q'),row(summ(norm(row(var('q','i+1'),op('−'),var('q','i')))),txt('  (rad)'))))
formulas[71]=math('有限转角直接相减，不采用绕圈最短角差',eq(var('Δq','i'),row(var('q','i+1'),op('−'),var('q','i'))),eq(txt('最大单轴步长'),row(frac(num(180),v('π')),sub(v('max'),v('i,j')),op('|'),dq,op('|'),txt('  (°)'))))
formulas[72]='<p>法兰长度包含转移段。最大单轴步长在所有相邻路点、七个关节中取最坏值，对有限转角直接相减。逐次数据另外保存关节总变差和单轴增量均方根。下式中 <i>N</i> 为轨迹路点数。</p>'+math('补充关节连续性指标',eq(txt('关节总变差'),row(summ(row(op('|'),dq,op('|')),'i,j'),txt('  (rad)'))),eq(txt('单轴增量均方根'),row(frac(num(180),v('π')),tag('msqrt',frac(summ(sup(dq,num(2)),'i,j'),row(num(7),par(row(v('N'),op('−'),num(1)))))),txt('  (°)'))))
formulas[75]=math('相邻节点之间的加密段数',eq(var('n','i'),fun('max',row(num(1),op(','),op('⌈'),frac(row(sub(v('max'),v('j')),op('|'),dq,op('|')),row(num('0.01'),txt(' rad'))),op('⌉'),op(','),op('⌈'),frac(norm(row(var('p','i+1'),op('−'),var('p','i'))),row(num('0.0025'),txt(' m'))),op('⌉')))))
formulas[102]=math('整任务成功率与跨种子统计',eq(txt('整任务成功率'),row(num(100),op('%'),op('×'),frac(summ(var('S','k'),'k'),v('K')))),eq(v('μ'),frac(summ(var('x','k'),'k'),v('K'))),eq(v('s'),tag('msqrt',frac(summ(sup(par(row(var('x','k'),op('−'),v('μ'))),num(2)),'k'),row(v('K'),op('−'),num(1))))))
formulas[109]='<p>原目标处理轴为 <i>a<sub>0</sub></i>，修复后实际 FK 的轴为 <i>a</i>、位置为 <i>p</i>，原任务保存的表面锚点为 <i>b</i>。分别计算轴偏转角与应用点偏差，取处理段最大值，与 15° 和 0.3 mm 的门槛比较。</p>'+math('姿态修复的验收指标',eq(v('θ'),fun('arccos',fun('clip',row(var('a','0'),op('·'),v('a'),op(','),num(-1),op(','),num(1))))),eq(v('e'),row(norm(row(v('p'),op('+'),num('0.100'),v('a'),op('−'),v('b'))),txt('  (m)'))))+'<p>这里考察喷涂轴指向；固定任务的节点姿态误差还考察绕该轴的旋转。</p>'
formulas[114]='<div class="timing-def"><p><b>CppFlow 规划时间</b> = 候选生成 + DP 及连接认证 + LM + 窗口内其余时间。</p><p><b>MC 完整流程时间</b> = 固定搜索 + 全部修复搜索 + 流程其余时间。</p></div>'
formulas[122]=math('候选生成内部运算占比',eq(txt('运算占比'),row(num(100),op('%'),op('×'),frac(summ(txt('该类运算的互斥耗时'),'工件'),summ(txt('候选生成重放总耗时'),'工件')))))
def text(e):return ''.join(t.text or '' for t in e.findall('.//w:t',NS))
def prose(s):
 s=H(s)
 s=re.sub(r'DOI (10\.[\w./-]+)',lambda m:'DOI <a href="https://doi.org/'+m[1]+'">'+m[1]+'</a>',s)
 return s
headings={11:('approach',2),27:('transfer',2),39:('geometry',2),50:('evaluation',3),77:('backend',3),83:('mx',2),94:('results',2),99:('prefix',3),113:('timing',3),119:('cost',3),125:('resources',2)}
subheads={12,19,28,31,32,44,52,57,66,73,84,92,100,107,108}
captions={16:17,23:24,40:41,88:89}
skip=set(captions.values())
titles={30:'FR3 迁移的复用边界',37:'单点逆解精度与目标有解率',42:'正式工件模型与尺寸',63:'理想覆盖与回放覆盖',65:'完整路径验收门槛',81:'数值辅助 CppFlow 正式复测结果',93:'MX 与原论文机制的对应关系',96:'固定任务的配对结果',111:'失败子集的姿态修复结果'}
def render_table(rows,title):
 return '<div class="table-scroll" role="region" aria-label="'+H(title)+'，可横向滚动" tabindex="0"><table><caption>'+H(title)+'</caption><thead><tr>'+''.join('<th scope="col">'+prose(c)+'</th>' for c in rows[0])+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<th scope="row">'+prose(c)+'</th>' if j==0 else '<td>'+prose(c)+'</td>' for j,c in enumerate(r))+'</tr>' for r in rows[1:])+'</tbody></table></div>'
stat=json.loads((ROOT/'assets/table-data.json').read_text())
statistics={105:[('table1',['工件','方法','活动面覆盖 %（均值 ± 标准差）','特征带覆盖 %（均值 ± 标准差）','整任务成功数'],'失败前缀覆盖与整任务成功')],117:[('table2_CPP',['工件','候选生成 s','DP 与连接认证 s','LM s','其余 s','合计 s'],'CppFlow 分阶段平均规划时间'),('table2_MC',['工件','固定搜索 s','全部修复搜索 s','其余 s','完整流程 s'],'MX 分阶段平均耗时')],121:[('table3',['运算类别','工件一 s','工件二 s','工件三 s','工件四 s','加权占比 %'],'数值候选生成内部运算耗时')]}
article=[]; current_section=False; paragraph_count=0
for i,e in enumerate(body):
 if i<11 or i in skip:continue
 if i in headings:
  ident,level=headings[i]
  if level==2:
   if current_section:article.append('</section>')
   article.append('<section id="'+ident+'" class="chapter">');current_section=True
  article.append(f'<h{level}'+(' id="'+ident+'"' if level==3 else '')+'>'+H(text(e))+f'</h{level}>');continue
 if i in formulas:article.append(formulas[i]);continue
 if e.tag=='{'+W+'}tbl':
  rows=[['\n'.join(text(p) for p in c.findall('w:p',NS)) for c in tr.findall('w:tc',NS)] for tr in e.findall('w:tr',NS)]
  article.append(render_table(rows,titles[i]));continue
 images=e.findall('.//a:blip',NS)
 if images:
  if i in statistics:
   for key,header,title in statistics[i]:
    article.append(render_table([header]+stat[key],title))
   article.append('<p class="note">数据对应专题汇报表 '+{105:'1',117:'2',121:'3'}[i]+'；MC参考即正文 MX，接缝邻域即特征带。以下原图供对照。</p><details class="original-table"><summary>查看汇报中的原始统计表图</summary>')
  for im in images:
   target=rels[im.attrib['{'+NS['r']+'}embed']]; name=Path(target).name
   caption=text(body[captions[i]]) if i in captions else {105:'失败前缀覆盖与成功数',117:'分阶段耗时',121:'候选生成运算分解'}.get(i,'研究插图')
   article.append('<figure><a href="assets/images/'+name+'" target="_blank" rel="noopener"><img loading="lazy" decoding="async" src="assets/images/'+name+'" alt="'+H(caption)+'"></a><figcaption>'+prose(caption)+'</figcaption></figure>')
  if i in statistics:article.append('</details>')
  continue
 s=text(e)
 if not s:continue
 if i in subheads:article.append('<h4>'+H(s)+'</h4>')
 else:
  article.append('<p'+(' class="reference-entry"' if s.startswith(('[1]','[2]','[3]','[4]','[5]')) else '')+'>'+prose(s)+'</p>');paragraph_count+=1
if current_section:article.append('</section>')
old=(ROOT/'index.html').read_text(); head=old.split('<body>')[0]
header='''<a class="skip" href="#main">跳至正文</a><header><a class="brand" href="index.html"><span class="mark">FR3</span> CENJUNLIN <span class="brand-sub">/ ROBOTICS</span></a><nav aria-label="主导航"><a href="#approach">方法</a><a href="#geometry">任务与指标</a><a href="#results">实验对照</a><a href="#animation">交互回放</a></nav></header>'''
hero='''<main id="main"><section class="hero"><div class="hero-copy"><p class="eyebrow">FR3 · SURFACE COVERAGE PLANNING</p><h1>FR3 机器人<br><em>曲面喷涂覆盖路径规划</em></h1><p class="lead">从生成式逆运动学到四种工件的离线对照实验</p><p>从单点逆解出发，连接全路径选路、表面覆盖和独立回放验收。逐章呈现方法机制、FR3 迁移边界、覆盖公式与配对实验。</p><div class="actions"><a class="button" href="#approach">阅读完整研究内容</a><a class="button secondary" href="replay/">打开交互动画</a></div><p class="meta">研究专题 · 依据最新版专题汇报完整整理 · 2026.12.10</p></div><div class="hero-visual"><a href="replay/" aria-label="打开 FR3 四工件交互动画"><img src="assets/images/robot-replay.png" alt="FR3 沿工件执行离线覆盖路径的回放截图" fetchpriority="high"></a><p>点击进入交互回放。截图为中途进度，非最终覆盖成绩。</p></div></section><div class="metrics"><div><strong>4</strong><span>参数化研究工件</span></div><div><strong>12 / 12</strong><span>数值辅助 CppFlow 完整通过</span></div><div><strong>4 / 12</strong><span>MX 固定任务完整通过</span></div><div><strong>≥99.8861%</strong><span>CppFlow 最低回放面积覆盖</span></div></div>'''
intro='<section id="overview"><p class="eyebrow">RESEARCH OVERVIEW</p><h2>先看清问题，再逐层验证。</h2>'+''.join('<p>'+prose(text(body[i]))+'</p>' for i in (2,3))+'<aside>'+prose(text(body[10]))+'</aside><nav class="toc" aria-label="研究内容目录"><a href="#approach">单点逆解与连续轨迹</a><a href="#transfer">FR3 迁移与验证</a><a href="#geometry">四工件与条带生成</a><a href="#evaluation">覆盖、误差与插值公式</a><a href="#backend">数值辅助 CppFlow</a><a href="#mx">McGovern–Xiao 方法及取舍</a><a href="#results">配对实验与失败前缀</a><a href="#timing">规划耗时分析</a><a href="#resources">文献与实验数据索引</a></nav></section>'
animation='''<section id="animation"><p class="eyebrow">INTERACTIVE REPLAY</p><h2>亲自查看机械臂如何沿工件扫掠。</h2><p>切换四种工件，播放或暂停动画，拖动进度观察覆盖累积。可旋转、缩放视角，查看目标与实际法兰轨迹、表面覆盖变色、虚拟覆盖域及七轴关节角。</p><div class="actions"><a class="button" href="replay/">启动四工件交互动画</a><button type="button" class="button secondary" id="loadReplay" aria-controls="replayFrame" aria-expanded="false">在本页加载动画</button></div><p class="note">动画约 19 MB，含内嵌 FR3 模型、轨迹、覆盖数据及渲染引擎；按需加载，首次打开可能稍慢，需要支持 WebGL 的浏览器。桌面端查看更方便。</p><div id="replayFrame" class="replay-frame" hidden></div><div class="columns"><div><h3>操作方式</h3><p>鼠标拖动旋转，滚轮缩放，Shift + 拖动或右键平移。空格控制播放；进度条支持回退；视角按钮可切换全局、工件近景与俯视。</p></div><div><h3>数据与演示边界</h3><p>动画使用 numerical_cppflow_integration 的已验收 LM 轨迹，属于集成测试数据；正文误差、步长及耗时采用三个种子的正式复测统计，两组数值不应混用。演示按路点进度播放，速度档位不代表机器人执行速度；虚拟粒子不代表漆膜沉积。</p></div></div></section>'''
footer='<footer><span>CENJUNLIN / ROBOTICS RESEARCH</span><a href="#main">返回顶部</a><a href="https://github.com/cenjunlin/cenjunlin.github.io">网站源码</a></footer>'
(ROOT/'index.html').write_text(head+'<body>'+header+hero+intro+animation+''.join(article)+'</main>'+footer+'<script src="assets/replay-loader.js" defer></script></body></html>')
# Keep previously shared online reading URL, with the same detailed article and formulas.
(ROOT/'report.html').write_text(head.replace('<title>FR3 曲面喷涂覆盖路径规划 | Cenjunlin</title>','<title>详细专题汇报 | FR3 研究</title>')+'<body>'+header.replace('href="#animation"','href="index.html#animation"')+'<main id="main" class="report"><h1>FR3 机器人曲面喷涂覆盖路径规划</h1><p class="lead">从生成式逆运动学到四种工件的离线对照实验</p><p><a href="index.html">返回研究主页与交互动画</a></p>'+intro+''.join(article)+'</main>'+footer+'</body></html>')
for page in ('index.html','report.html'):
 p=ROOT/page
 p.write_text(p.read_text().replace('><', '>\n<'))
assert hashlib.sha256(source.read_bytes()).hexdigest()==original_hash
print('Built detailed pages:',len(article),'blocks;',paragraph_count,'source paragraphs;',len(formulas),'typeset equation groups. Source DOCX unchanged:',original_hash)
