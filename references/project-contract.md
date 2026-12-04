# 项目约定与检查数据

## 通用要求与项目配置

身份、年代和来源有依据，时间线连续，字幕同步，成片可读，可编辑工程可重导属于通用要求。

以下内容登记为当次项目配置并持续继承。画幅、目标与最低时长、声线、字幕样式及数字格式、人物是否固定、角标位置和显示方式、地图画风、调色强度与配乐取向。用户修改配置后记录版本及受影响范围。

## 全片规划

制作前登记题材、受众、叙事起止、目标时长与最低时长、输出规格、参考片、声线、字幕、时期角标、画像与运镜规则。历史编年按时间顺序组织主线，明确传说、考古、传统纪年和制度分期。钩子完成后回到主线。尾声回扣问题，说明历史影响及代价。

每章写出核心矛盾、人物目标、事件因果、转折、结果和时长预算。重要人物的覆盖依据历史作用、叙事相关性及总篇幅确定。扩片时重新分配全片篇幅，把新增事件接入前后因果，逐句重核分镜。按实读估算时长，最低片长通过内容预算和最终媒体探测落实。

## 可复用检查格式

沿用工程原生时间线。运行脚本时导出一份 UTF-8 JSON 检查清单，帧区间统一为左闭右开。所有帧值都是整数，fps 为正数，路径相对清单目录解析。

```json
{
  "fps": 24,
  "total_frames": 240,
  "minimum_seconds": 10,
  "shots": [
    {"id": "s1", "start": 0, "end": 240, "asset": "assets/room.png",
     "scene": "court", "era": "republic", "introduces": ["caesar"]}
  ],
  "captions": [{"start": 12, "end": 120, "text": "盖乌斯·尤利乌斯·凯撒"}],
  "people": [
    {"id": "caesar", "display_name": "凯撒", "attested_name": "盖乌斯·尤利乌斯·凯撒",
     "name_type": "可考姓名", "role": "罗马独裁官", "life": "前100–前44年",
     "tenure": "前44年获终身独裁官称号", "source": "项目史料目录中的来源条目",
     "important": true}
  ]
}
```

shots 必填，至少一镜。asset、scene、era、introduces 按工程可用信息填写。填写 asset 时脚本核验文件存在。captions、people 可以省略，省略时报告未覆盖对应检查。重要人物需登记姓名类型、身份、生卒、任期或活动年代、来源及介绍镜头。介绍镜头还应记录参考脸、年龄与处境版本。

`python scripts/check_project.py project.json --output report.json` 检查帧区间、连续性、最低时长、字幕重叠、素材存在、人物覆盖及重复素材候选。重复素材作为人工复查项，合法的同场景延续应在报告中说明。

`python scripts/contact_sheet.py project.json final.mp4 review/` 对每镜首、中、末抽帧，并提供右上角放大图。需要 Python 3.10+、FFmpeg、Pillow。字幕切点还需另按语音时间检查前后相邻帧。此工具只生成核对图，图片内容需实际审阅。

素材检查按文件路径及SHA-256内容哈希列出重复候选，能识别内容相同但改名的文件。重新编码、裁切或风格相似的画面需要视觉比对；当前脚本未实现感知相似度、标签碰撞或人物遮挡检测。

## 可选扩展字段

- minimum_intro_seconds 为全局最短阅读秒数，人物条目可同名覆盖。人物 introductions 数组登记真实显示区间，每项含 start 和 end，需落在对应 introduces 镜头内。缺少区间时报告待核对，不按整镜时长推断身份卡时长。
- chapters 数组使用 start、end，登记后检查从0到全片结束的连续覆盖。
- 镜头 scene、era、grade、motion 使用字符串。相邻同 scene 的 era 或 grade 变化进入人工复查列表，motion 保存轨迹引用供实播核对。
- people 省略时，镜头 introduces 保留但人物覆盖报告为未检查。台账存在时，未知人物ID作为错误。
- --content-hash 显式启用内容查重，默认只检查同路径重复，避免每次读取全部视频资产。

精确抽帧命令

```bash
python scripts/contact_sheet.py project.json final.mp4 review/ --mode all --region 0.66 0 1 0.16
```

mode 为 shots、boundaries 或 all。boundaries 覆盖字幕开始结束、镜头及停留切点的前一帧、当前帧与后一帧。region 为归一化的左、上、右、下坐标。图像保持比例，index.json 记录每图的确切帧号。工具先核对帧率及可用帧数，再从头解码按帧号选择；可变帧率素材应先生成恒定帧率检查母版。长片可按受影响片段导出使用本地帧号的清单和母版，记录全片偏移。
