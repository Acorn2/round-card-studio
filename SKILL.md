---
name: round-card-studio
description: 从自由主题、动物百科、照片或儿童涂鸦创作可单独导出的圆卡（拍卡、啪叽、Pogs）。适合家长做寓教于乐的双面翻卡、识字英语、猜成语、口算、亲子家务、故事接力，以及多画风对比、正反面进化、统一卡背、属性卡、批量切图和按编号重做。Use for designing and exporting illustrated round collectible discs, not rectangular info cards or card games.
---

# 圆卡工坊

把用户想法变成一套能分开取用的圆卡。以此文件所在目录为技能根，以下脚本路径相对该目录。输入、工作项目和交付物用用户工作区中的绝对路径，不写进已安装的 Skill。用含 Pillow 的 Python 3.10+，缺依赖时在工作区隔离环境安装本目录 requirements.txt。

## 先决定交付
- 明确要求只讨论时不执行。用户只看风格时，保持同一角色和职业，给四张正面分配不同媒介；只做样卡时按样卡数量停下。指定完整系列时按范围直接做。
- 读取 [创作主题与亲子玩法](references/themes.md)。从孩子的兴趣和家长想做的事规划内容，主题、画风和翻面方式分别选择。猜词、练习或接力优先用 flip，写清一轮玩法，按孩子的识字程度控制难度。先核对题目、答案和提示，再生图。
- 读取 [清单与画风](references/design.md)。看过用户参考图再提炼稳定身份，规划每张的编号、姿态、动作和场景。进化系列先定正反面关系。无明确反面要求的风格探索用 front，角色升级用 evolution。
- 在工作区写 UTF-8 设计清单。执行 `python3 scripts/studio.py plan DESIGN.json NEW_PROJECT`。先检查提示词、批数、参考图授权和费用范围。不要把示例里的二七带进其他主题。

## 生成与配对
1. 使用宿主可用的生图工具。每个 prompts/front-NN.txt 对应一张透明 PNG 原稿，不要把整份清单当成绘图文字。有参考图时传入真正的角色参考图，显式要求透明背景。按同名保存至 raw/front-NN.png，不覆盖现有原稿。没有可用生图或读取能力时交付已有的清单和提示，说明缺口，不能假报完成。
2. 执行 `python3 scripts/studio.py build PROJECT --fronts-only`。看输出目录的 preview-front.png 和每枚卡的编号、姓名、边缘及角色特征。label 与 flip 两次构建都加 --font 并提供包含所需字形的字体路径。仅正面项目至此交付。
3. 每批 evolution 或 custom 必须先确认格位对应，给背面绘图工具传入这一批已通过的正面图与身份参考图。单批可用正面预览，跨批按清单顺序提供该批单图。读取对应 prompts/back-NN.txt，保留编号位置。shared 只做一次 back-shared.png。attributes 和 flip 由脚本排背面，无需生成背面图片。
4. 执行 `python3 scripts/studio.py build PROJECT`。attributes 也要传 --font。按 [验收与修正](references/review.md) 看实际输出。错字重排或单卡替换后重新验收，无授权不追加付费批次。只传递最终版单图、预览、必要的设计数据，告知未处理的警告及有效像素。有 play 时把玩法直接告诉家长，提醒先看正面、翻面再核对。默认不外传用户源照片。

## 继续创作
重做单张用 overrides。扩展一套时保留旧编号和设计，给新增角色分配新编号，使用原版角色和画风参考。先单独规划增量，不要求重绘全部卡。若需合并交付，按清单顺序把原始单卡或旧稿对应格位传给新项目，避免对成品重复渲染文字与多次缩放。保留旧版本。
