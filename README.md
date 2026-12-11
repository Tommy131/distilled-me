# destilled-me

个人 skill 集合，布局与 [anthropics/skills](https://github.com/anthropics/skills) 相同：每个 skill 是 `skills/<name>/SKILL.md`。本仓库是唯一源，各工具的 skills 目录里按 skill 逐个链接过来。

## Skills

| Skill | 用途 |
|---|---|
| `skills/software-engineering/` | 语言无关的工程基线：脚手架、架构、编码、测试、安全、发布、AI 协作边界 |
| `skills/ui-ux-design/` | OwO 设计系统：token、布局壳、组件、WCAG 2.2 AA、动效 |
| `skills/owo-frontend-ui-release/` | OwO! TravelAI Web UI 设计、修复、视觉验收与授权发布 |
| `skills/safe-deploy/` | 通用安全部署：目标机器、备份、演练、自动回滚、公网验证与只读校验脚本 |

## 新增一个 skill

1. 建 `skills/<skill-name>/SKILL.md`，带 `name` 与 `description` frontmatter。
2. 参考文档放 `skills/<skill-name>/docs/`，脚本放 `scripts/`，模板和静态资源放 `assets/`。
3. 按下面的「链接到各工具」建链接，然后提交。

## 目录约定

```
destilled-me/
├── README.md
└── skills/
    ├── software-engineering/
    │   ├── SKILL.md
    │   ├── docs/
    │   ├── scripts/
    │   └── evals/
    ├── ui-ux-design/
    │   ├── SKILL.md
    │   ├── docs/
    │   └── assets/
    ├── owo-frontend-ui-release/
    │   ├── SKILL.md
    │   ├── agents/
    │   └── references/
    └── safe-deploy/
        ├── SKILL.md
        ├── references/
        └── scripts/
```

`SKILL.md` 只做路由入口，按任务加载对应子文档，不要把全部文档一次性塞进上下文。

## 本机私有信息

服务器信息只放在开发机的 `~/.owo/deploy/<仓库名>.local.md`，不进任何仓库。

## 链接到各工具

目标目录：`~/.agents/skills`、`~/.claude/skills`、`~/.codex/skills`。Windows 上用 junction（不需要管理员权限）。在仓库根执行，已存在的同名项会跳过：

```powershell
foreach ($d in "$HOME\.agents\skills", "$HOME\.claude\skills", "$HOME\.codex\skills") {
  foreach ($s in Get-ChildItem -Directory .\skills) {
    $link = Join-Path $d $s.Name
    if (-not (Test-Path $link)) { New-Item -ItemType Junction -Path $link -Target $s.FullName | Out-Null }
  }
}
```

移动仓库后 junction 会失效，需删除旧链接后重建。
