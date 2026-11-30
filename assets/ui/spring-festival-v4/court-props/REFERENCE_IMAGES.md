# 春灯道场障碍逐图参考

内置图像工具使用同一次左右双格生成，透明母图为 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v4/court-props/master-v1.png`。两件成图按真实 Alpha 范围拆取，同占宽缩放到 256×256 透明方图，地面锚点为 `[128, 220]`。

## 青玉镇坛石

成图 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v4/court-props/ward-stone.png` 用于春灯道场的固定障碍，厚底和矮宽圆润的轮廓便于在角色旁辨认。

- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/arena/master-v1.png` 是实际传入的第一张图，用于读取青白地砖、暖金云纹和道场整体明度，便于选择比地砖更深的青玉。
- `E:/work/qqtang-daoist-remake/assets/maps/desert/pieces/1004-cloud-stone-block.png` 是实际传入的第二张图，用于读取固定障碍格宽、视角与近侧材质层级。新镇坛石采用卧式圆轮廓和深青玉，绘制新的浮雕云纹。
- `E:/work/qqtang-daoist-remake/assets/maps/pig/pieces/9012-wooden-crate-v3.png` 是实际传入的第三张图，用于为同一画布上的两件道具保持占格尺度和近侧水平边一致。
- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/ornaments/lantern.png` 是实际传入的第四张图，用于把暖金云纹和春节道具的手绘金属边调入同一光照。

## 朱砂礼匣

成图 `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v4/court-props/gift-crate.png` 用于可破坏障碍，保留清晰的箱盖接缝、盒底和铜扣。

- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/arena/master-v1.png` 是实际传入的第一张图，用于选择能与春灯道场浅色地砖区分的朱砂、暖金配色。
- `E:/work/qqtang-daoist-remake/assets/maps/desert/pieces/1004-cloud-stone-block.png` 是实际传入的第二张图，用于同画布两件道具的观察角度、格宽及正面朝向对照。
- `E:/work/qqtang-daoist-remake/assets/maps/pig/pieces/9012-wooden-crate-v3.png` 是实际传入的第三张图，用于读取可破坏箱类的结构、箱边和原有尺度。新箱面改为闭合朱砂漆礼匣，带本体铜扣和贴盖绳结。
- `E:/work/qqtang-daoist-remake/assets/ui/spring-festival-v1/ornaments/lantern.png` 是实际传入的第四张图，用于选择朱砂手绘材质、暖金云纹以及收束的手工挂饰质感。

两件在 32、48、64 像素的地砖对照中可区分。预览中左列至右列分别为这三个尺寸，上排为镇坛石，下排为礼匣。地砖取自上述第一张参考，预览 PNG 本身不提供给运行时。 [尺寸对照](scale-preview.png) · [内置工具实际提交](submission-v1.json) · [准确提示词](prompt-v1.txt) · [出图与运行图校验记录](manifest.json)
