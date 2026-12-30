# 从想法到设计清单

参考 [冒险小队](../examples/erqi/adventure.json)、[同职业四画风](../examples/erqi/styles.json)、[彩铅职业进化](../examples/erqi/careers.json)。提交给 plan 的最小双面示例：

```json
{
  "series": "林间奇遇",
  "identity": "红松鼠，左耳一撮白毛，蓝色邮包，圆形黄铜扣",
  "style": "pencil",
  "mode": "evolution",
  "cards": [
    {"id":"01","title":"邮差","scene":"抱着信封奔跑在松枝上",
     "back":{"title":"御风信使","scene":"邮包化作双翼，松针组成风道，俯冲投信"}}
  ]
}
```

- id 为唯一的 2–4 位数字字符串。顺序是排版合同，按数组排，不按文件名排序。正反面共用 id。用多个简短词描述动作、道具、配色和场景，让插画能讲清身份。
- identity 保存全套不变的特征。照片明确毛色、眼睛、衣着或标志物。儿童画保留原来的比例和独特点，避免自动修正为普通吉祥物。用真实参考图约束身份。设定与用户要求冲突时修订清单。
- style 可在系列、单卡、单卡的 back 中设置，后者优先。默认 pencil。内置 paper 叠纸、crayon 蜡笔、anime 动漫、toy 潮玩、mecha 黑金、pixel 像素、pencil 彩铅、chibi 萌系、ink 国潮、comic 美漫、fantasy 魔法、realistic 写实。自定义可写一段完整风格描述，同时规定材质、轮廓、光影和边框。pixel 采用近邻缩放。
- mode 可选 front 仅正面，evolution 进化，custom 自定义逐卡背面，shared 统一卡背，attributes 文字属性，flip 亲子翻卡。进化和自定义每卡写 back.title 与 back.scene。进化保留一个具体道具线索，至少改变两个视觉要素，如动作与装备。可用职业升级、幼体成长、机械觉醒等。共用卡背在顶层另写 `"shared":{"scene":"对称铜扣与松果徽章","style":"ink"}`。属性模式每张写 stats 字符串，换行符分隔 1–4 行。
- layout 默认 art，AI 画完整短标题和边框。label 让模型留空，脚本绘制编号和标题。label 与 attributes 需要 --font 指向有对应字形的 TTF、OTF 或 TTC。中文宜用 2–6 字短名。长短和字体会影响可读性。
- batch 默认 4，尾批剩 2 或 3 枚保留空格，剩 1 枚就生成独立圆卡。精品模式用 1。以 diameter_mm 默认 45 和 300 DPI 计算，需要至少 532 个有效像素。若宫格单枚不足，优先换单张，不能依靠放大补细节。
- 一套可用不同边框，避免同职业不同画风退化成仅换背景。探索画风需要固定其余变量。普通、银、金、黑金和镭射效果在 scene 或 identity 内声明，作为视觉材质。

## 主题和翻面

所有模式可填 `theme`（创作主题）和 `play`（一轮玩法）。主题会写入生图提示，玩法只保存在清单和导出记录中。题材不限，见[主题与玩法](themes.md)。

```json
{
  "series": "森林识字",
  "theme": "看图识字",
  "play": "指着图说出名字，翻面认字，再用这个字组词。",
  "identity": "清晨的森林，一张图只画一个主要对象",
  "mode": "flip",
  "style": "crayon",
  "cards": [
    {"id":"01","title":"这是什么","scene":"一棵枝叶茂盛的大树","answer":"树","hint":"再说一个带树的词"}
  ]
}
```

- flip 必填 theme、play 和每张的 title、scene、answer、hint。title 是正面题签，answer 是背面主文，hint 是解释、追问或下一步。开放式玩法用 answer 写一个接力动作。系列名建议 4 字，题签约 5 字，主文约 6 字，补充约 10 字。不要换行。
- 只生成无字正面。正面题签默认在下方，线索在画面下方时用顶层 `"position": "top"`。省略 layout 和 back。题签、主文、补充均由脚本排版，build 需带 `--font`。脚本不把这些字段拼进提示，场景照常描述可见线索。
- 修改题目或答案时保留原稿，改工作目录 design.json，再 build。改画面时同步更新 scene 和对应原稿。仅有题签修改时不使用 --retitle。完整示例见[11 套亲子卡](../examples/family/README.md)。
