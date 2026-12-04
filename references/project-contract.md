# 项目约定与检查数据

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
