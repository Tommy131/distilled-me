# 项目 UI 约束与实现

## 权威来源与现有实现

先从当前仓库读取，不将本文件当 token 数值的永久真相：

- `docs/guides/design-system.md`、`lib/core/theme/brand_tokens.dart`：品牌语义、
  间距、圆角、平面层级；Flutter 的实现不直接复制成 Web API。
- `admin/src/style.css`：后台语义 CSS 变量及共享组件布局。
- `admin/src/theme.ts`、`admin/src/theme-provider.tsx`、`admin/public/theme-init.js`：
  Web 初始主题、用户选择和系统监听。核实当前文件位置。
- `admin/src/components/ui.tsx`、`app-shell.tsx`：现有按钮、状态标记、导航骨架。
- `admin/src/pages/marketing.css`：公开站点有自己的内容/翻页约束；不得把后台
  表单规则全局灌入营销站点。公开状态页也须沿用共享色彩与可访问导航。
- `resource-upload.tsx/.css` 是一次局部修复实例，不是所有页面必须套用的模板。

若文档与代码冲突，指出具体差异并选择最小兼容修复；需要调整设计系统时明确说明，
不要悄悄复制第三套色值。项目当前采用蓝白/深蓝、扁平表面，不为“高级感”增加
装饰渐变、任意卡片阴影或无目的动画。

## 色彩：配对设计，检查全部状态

优先使用 `--ink`、`--muted`、`--line`、`--border-strong`、`--surface`、
`--surface-raised`、`--surface-subtle`、`--canvas`、`--blue` 等当前存在的 token。
新增语义 token 时同时定义浅/深值；不要给每个页面重复起一套同义变量。

- 背景和文字成对选取。深色主色可能更亮，白字未必有足够对比度；需要可读的
  on-action 色时在统一主题层定义配对 token，并实测普通/悬停/聚焦状态。
- 检查 `.topbar`、侧栏、选中行、tab、表单、原生 select/file selector、弹层、
  tooltip、通知、状态徽章、图表坐标/图例。不要只扫 JSX 中的白色值。
- 清理该组件的实际白底/深字来源：cascade、specificity、继承、inline style、
  浏览器原生控件及第三方图表主题。禁止全站 `* { color: ... !important }`。
- 成功/警告/错误/信息/未知用现有状态语义，并附文字或图标；不能全部灰色，
  也不能仅凭色相区分。选中、悬停和键盘焦点必须可区分。
- 默认跟随系统；用户明确选择优先，刷新保持，跨标签同步沿用现有机制。
  `theme-init.js` 与 React theme provider 的属性名和存储键一致，避免首屏闪白。
- 普通文本对比度至少 4.5:1，大文本至少 3:1；交互边界/焦点等适用的非文本
  对比度至少 3:1。记录实际前景、合成背景和状态；禁用控件虽有 WCAG 例外，
  仍需能理解其含义。不能用低透明度掩盖未适配文字。

## 布局：明确谁负责 inset 和 gap

项目间距级别为 4/8/16/24/32；常见面板内边距 24px，窄屏 16px，
字段间距 16px，标签与输入间距 8px。这是当前项目的优先起点，具体组件可按
文档与密度调整，但必须一致且验收，不能宣称是 IEEE 规定的像素值。

1. 先画出 page → section → body → form/grid → field → actions 的层级。
   页面负责区块间距，panel body 负责内容内边距，grid 负责字段间距。
2. `<details>` 的 summary 与 body 各有合理 inset。祖先 `.panel > p` 选择器
   不会作用于 `.panel > details > div > p`；这正是上传区文本贴边的历史根因。
3. 使用限定组件前缀的样式；若改共享规则，列出所有消费者并回归。
   避免多轮在大 CSS 尾部追加覆盖，不确定来源时先看 computed styles。
4. Flex/grid 子项使用适当 `min-width: 0`；列采用 `minmax(0, 1fr)`。
   等宽字段与长路径/SHA/文件输入可分别采用双列与跨列，不能套用筛选条的布局。
5. 长路径、UUID、错误正文在展示区可换行；输入框保留正常水平编辑行为。
   需要省略的内容应可展开或复制；表格可局部横向滚动，不让整个页面溢出。
6. 操作区按任务分组，遵循 DOM 阅读顺序；按钮自动换行/单列，文字不可被
   `.page-actions` 等移动端“图标化”规则误隐藏。共享 class 先检查所有断点。
7. 不用固定高度截断卡片。可滚动区域提供可见边界，底部动作可到达。
   固定顶栏/底栏应留占位、安全区和 scroll padding，焦点不被遮住。

示意（变量名应改用当前项目 token，不能机械复制为第二套设计系统）：

```css
.feature-panel { container-type: inline-size; min-width: 0; }
.feature-panel__body { padding: 24px; }
.feature-panel__grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
}
.feature-panel__field { display: grid; gap: 8px; min-width: 0; }
.feature-panel__wide { grid-column: 1 / -1; }
@container (max-width: 560px) {
  .feature-panel__body { padding: 16px; }
  .feature-panel__grid { grid-template-columns: minmax(0, 1fr); }
}
```

560px 是该内容结构的示例断点，不是全站标准。container query 要有真实祖先
container；不能指望容器用自身宽度查询规则给自己重新布局。需要兼容旧浏览器时
按项目支持矩阵设计媒体查询回退。

## 自适应与 HMI

- 导航分组与实际路由/tab 功能分类一致；显示当前页，保留角色权限过滤与键盘顺序。
  移动端不能把新增功能变成不可到达页面，也不要把所有菜单项硬塞进底栏。
- 每块区域有清晰用途、主要动作和合理层级。恢复会话与创建会话分开，避免误提交。
- label 与控件关联；表单用有名称的 form/fieldset；Enter、Tab/Shift+Tab、Escape
  按语义工作；图标按钮有可访问名称。placeholder 不能代替 label。
- 操作状态覆盖空、加载、失败、禁用、处理中、成功；进度使用适当 live region，
  避免轮询把整页重复播报。错误留在操作上下文，保留用户输入并给可行恢复路径。
- 本项目常用操作目标至少 48×48 CSS px 作为触控设计目标（原文 Flutter 为 dp），
  不是声称 WCAG AA 或 Apple 必须采用这个值。密集表格例外需检查目标间距与可用性。
- 允许 200% 字体放大，并做 400% 浏览器缩放/等效 320 CSS px 重排检查；
  文字缩放、浏览器 zoom 与窄 viewport 是不同测试，不互相冒充。
- 中文/英文的长度变化、长文件名、空内容、动态报错均不能改变可操作性。
  `prefers-reduced-motion` 下关闭不必要动效；不以 hover 作为唯一操作入口。

## 规范与交互原理的使用边界

- Apple HIG：[布局指导](https://developer.apple.com/design/human-interface-guidelines/layout)。
- Google Material：[自适应设计](https://m3.material.io/foundations/layout/applying-layout/window-size-classes)。
- W3C：[WCAG 2.2](https://www.w3.org/TR/WCAG22/)。
- IEEE 29148/29119 等工程标准用于需求/测试可追溯，而非规定本页 padding。
  需要正式合规分析时另行核实适用版本、条款与范围，不把参考链接当认证证据。

将 HMI 原则变成可检查行为：邻近/共同区域体现字段分组；一致性减少重新学习；
Fitts 原理支持合理的可点击面积与动作距离；Hick 原理支持任务分组和渐进披露，
但不能靠隐藏必要功能减少选项。状态可见、及时反馈和可恢复错误优先于装饰。
已用熟悉组件就不要为了“遵循某品牌规范”替换成另一套完整 UI 风格。
