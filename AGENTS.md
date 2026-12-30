# Round Card Studio
- 仓库根即 Skill。SKILL.md 是宿主入口，references/ 放详细规则，scripts/studio.py 是本地入口。examples/erqi/ 放角色系列，examples/family/ 放亲子系列。示例目录只放脱敏创作清单和经过审核的示例。
- 原始输入、参考照片、临时生图和本地工作目录不入库。新示例不能引入本机绝对路径。编号是正背面的配对键，禁止用文件排序猜测。
- 用 python3 -m unittest discover -s tests 运行回归。改布局或裁切还要检查实际 PNG 的轮廓、标题和配对预览。生图和模型审核需要真实宿主，纯脚本测试不能替代。
