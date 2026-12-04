# 长视频纪录片制作 Skill · Long-form Documentary Video

用于 Codex 的有声长视频制作工作流，适用于历史编年、人物传记和知识专题。涵盖全片叙事、旁白分镜、人物一致性、动态疆域地图、分层运镜、字幕同步、电影调色、配乐与可编辑工程交付。

English summary — A Codex skill for narrated long-form documentaries, historical timelines, biographies and educational films. Includes story planning, character identity records, layered camera motion, animated maps, narration, captions, color grading, music and video QA.

## 升级功能

| 能力 | 实际输出或检查 |
| --- | --- |
| 全片结构与扩片 | 核心矛盾、人物目标、因果、转折、章节预算和最低片长 |
| 人物介绍 | 通称、可考姓名、姓名类型、身份、生卒、任期、来源与介绍覆盖 |
| 时期与地图 | 分期、城市坐标、标签避让、疆域变化和路线动画 |
| 稳定运镜 | 无字底图、透明人物、固定文字、连续坐标、首中末帧和实播检查 |
| 字幕配音 | 语音对齐、统一样式、时间重叠与语速调整后的同步 |
| 调色配乐 | 调色版本、连续场景末帧继承、剧情配乐和响度实听 |
| 修改后验收 | 素材指纹、切点检查、完整解码、工程解包重导 |
| 发布物料 | 封面、小红书、抖音、视频号标题、正文和标签 |

## 安装与使用

将完整仓库放入当前 Codex 环境的 skills 目录，目录名为 longform-documentary-video。保留 SKILL.md、references、scripts 和 agents 的相对结构。

新片示例

> 使用 $longform-documentary-video，制作约45分钟的中文历史纪录片。先核实史料，完成全片结构、人物覆盖和篇幅预算，再制作有声样片。最终交付1080p MP4和可编辑工程。

修订示例

> 使用 $longform-documentary-video，检查底图上的旧时期标注。前景人物固定，底图缓慢横移。修复片尾色差，复查全部同类镜头并导出。

对标示例

> 按我提供的参考片制作60秒有声样片，覆盖人物卡、地图推进和场景转场，按时间码登记通过、待修和未覆盖项目。

## 检查脚本

先将原生工程导出为 UTF-8 JSON 检查清单，字段和完整示例见 [项目约定与检查数据](references/project-contract.md)。帧区间左闭右开，素材路径相对清单文件解析。

```bash
python scripts/check_project.py project.json --output report.json
python scripts/contact_sheet.py project.json final.mp4 review/
```

- check_project.py 检查镜头连续性、字幕重叠、最低片长、素材存在、人物字段和介绍覆盖，列出重复素材候选。确定错误时退出码为1。需要 Python 3.10+ 标准库。
- contact_sheet.py 生成每镜首、中、末合成图及右上角放大区域。需要 Python 3.10+、Pillow 和命令行可用的 FFmpeg。输出图片需实际审阅。
- 历史正确性、地图标注避让、运动舒适度和声音听感由对应的来源核查与实际播放验证。

## 制作流程

1. 明确项目约定，完成来源、年代、全片结构、人物覆盖和时长预算。
2. 用代表性有声样片确认声线、画风、地图、人物合成及运镜。
3. 分层制作无字底图、人物、姓名卡、字幕与时期角标，保存可编辑时间线。
4. 按剧情编排配乐和调色，检查连续场景及尾声收束。
5. 修改后检查本镜、相邻切点和全片同类素材，运行脚本并审阅合成。
6. 核验实际MP4规格、完整解码与播放，并解包重导工程。

实际生图、配音和渲染使用项目可用的工具，相应服务可能需要凭据或付费配额。可沿用现有编辑器、FFmpeg 或 Remotion。

## 制作经验

约45分钟、327镜的《古罗马编年史》修订覆盖双角标、片尾变色、人物卡闪现、通称缺失、字幕修补纹理和运镜减弱等问题。对应原因与回归方式已整理到参考文档。片长、人物是否固定和角标位置按具体项目约定。[古罗马返工经验](references/roman-lessons.md)

《大秦编年史》的角色年龄、同脸不同处境、画像避让与样片对标经验继续保留在既有规范中。

## 常见问题

### 可以只修改已有视频吗？

可以。提供成片、工程和修改目标，优先追溯原始素材与图层，再检查同类镜头。

### 如何减少双角标和同场景色差？

登记素材是否烧录文字，使用无字底图和统一文字层。连续镜头共享轨迹和调色，停留继承本版末帧。

### 如何确认重要人物都介绍到了？

台账关联介绍镜头，脚本检查字段和覆盖，成片核对姓名、身份、生卒、面容和阅读停留。

### 能保证播放量或自动核实全部史实吗？

播放表现需要账号实测。史料和疆域由制作流程核查，脚本检查结构性错误和复查候选。

### 怎样判断验收完成？

分别报告媒体规格、完整解码、逐镜抽帧、实际播放、史实核查和工程重导结果，注明未覆盖内容。

## 文件导航

- [Skill入口](SKILL.md)
- [项目约定与检查数据](references/project-contract.md)
- [制作规范](references/production.md)
- [参考片与样片验收](references/reference-quality.md)
- [交付与发布](references/delivery.md)
- [古罗马返工经验](references/roman-lessons.md)
- [时间线与人物检查](scripts/check_project.py)
- [逐镜抽帧](scripts/contact_sheet.py)
- [Codex界面元数据](agents/openai.yaml)

检索主题包括纪录片制作、AI历史视频、长视频分镜、人物一致性、动态地图、字幕同步、分层运镜、电影调色与视频质量检查。
