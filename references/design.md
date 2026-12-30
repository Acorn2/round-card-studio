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
- style 可在系列、单卡、单卡的 back 中设置，后者优先。默认 pencil。内置 anime 动漫、toy 潮玩、mecha 黑金、pixel 像素、pencil 彩铅、chibi 萌系、ink 国潮、comic 美漫、fantasy 魔法、realistic 写实。自定义可写一段完整风格描述，同时规定材质、轮廓、光影和边框。pixel 采用近邻缩放。
- mode 可选 front 仅正面，evolution 进化，custom 自定义逐卡背面，shared 统一卡背，attributes 文字属性。进化和自定义每卡写 back.title 与 back.scene。进化保留一个具体道具线索，至少改变两个视觉要素，如动作与装备。可用职业升级、幼体成长、机械觉醒等。共用卡背在顶层另写 `"shared":{"scene":"对称铜扣与松果徽章","style":"ink"}`。属性模式每张写 stats 字符串，换行符分隔 1–4 行。
- layout 默认 art，AI 画完整短标题和边框。label 让模型留空，脚本绘制编号和标题。label 与 attributes 需要 --font 指向有对应字形的 TTF、OTF 或 TTC。中文宜用 2–6 字短名。长短和字体会影响可读性。
- batch 默认 4，尾批剩 2 或 3 枚保留空格，剩 1 枚就生成独立圆卡。精品模式用 1。以 diameter_mm 默认 45 和 300 DPI 计算，需要至少 532 个有效像素。若宫格单枚不足，优先换单张，不能依靠放大补细节。
- 一套可用不同边框，避免同职业不同画风退化成仅换背景。探索画风需要固定其余变量。普通、银、金、黑金和镭射效果在 scene 或 identity 内声明，作为视觉材质。
