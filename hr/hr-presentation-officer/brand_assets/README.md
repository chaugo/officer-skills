# brand_custom 品牌资源说明

## 当前资源

- `brand_config.json`：品牌定制配置（配色、文案、品牌名等）。
  - 公开发布版本已移除所有 Logo 图片，`logo_path` / `logo_dark_path` / `logo_light_path` / `icon_path` 均为空。
  - 生成脚本 `get_logo_path()` 对空路径与不存在文件有容错，Logo 插图自动跳过，PPT 生成不受影响。

## 使用自有 Logo

如需在自己的环境中使用品牌 Logo：

1. 将你的 Logo 图片放到本目录（如 `logo_system_standard.png`）。
2. 在 `brand_config.json` 中把对应 `*_path` 字段改为该图片路径。
3. 重新运行生成脚本即可自动插入；不配置则无 Logo，其余版式正常。

## 说明

原品牌 Logo 含第三方品牌标识，公开发布版本不随包分发。配色与文案配置可自由复用。
