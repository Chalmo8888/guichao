# 归潮

**海走了一万年，铃还在等。**

[![一枚系着铁链的浮标搁浅在干涸的港湾，环带横过天空](01_归潮/剧照/索引/横版海报.jpg)](https://github.com/Chalmo8888/guichao/releases/download/v1.0.0/guichao-full.mp4)

[**下载 4K 片头完整版**](https://github.com/Chalmo8888/guichao/releases/download/v1.0.0/guichao-full.mp4)　·　[高清正片](https://github.com/Chalmo8888/guichao/releases/download/v1.0.0/guichao-hd.mp4)　·　[分镜手册](01_归潮/归潮%20·%20分镜手册.pdf)　·　[全部成片与工程](发行/下载与还原.md)

一万年前，最后一艘船离开了海港。岸上还剩一条规矩，谁也不许摘下浮标上的铜铃。后来连海也走了。直到有一天，悬在天上的冰环裂开了一道口子。

| 干港 | 火雨 | 水下 |
|:---:|:---:|:---:|
| ![搁浅的船只与浮标](01_归潮/剧照/索引/M02.jpg) | ![碎裂的星环落向浮标](01_归潮/剧照/索引/M11.jpg) | ![从水下望向浮标底部](01_归潮/剧照/索引/M19.jpg) |

## 放映

第一次观看推荐带 12 秒片头的完整版，普通话旁白，固定中文字幕。正片 25 个镜头，共 3,120 帧。播放器请保留原始的 40∶17 画幅。正片约第 94 秒有短暂的闪电和雷声。

| 版本 | 时长 | 画面和声音 |
| --- | --- | --- |
| [片头完整版](https://github.com/Chalmo8888/guichao/releases/download/v1.0.0/guichao-full.mp4) | 2 分 22 秒 | 3840 × 1632，片头、字卡与正片连续播放 |
| [4K 中文字幕](https://github.com/Chalmo8888/guichao/releases/download/v1.0.0/guichao-4k-cn.mp4) | 2 分 10 秒 | 固定字幕，适合直接放映 |
| [4K 可选字幕](https://github.com/Chalmo8888/guichao/releases/download/v1.0.0/guichao-4k.mp4) · [高清版](https://github.com/Chalmo8888/guichao/releases/download/v1.0.0/guichao-hd.mp4) | 2 分 10 秒 | 中英文字幕可开关 |
| [10 位家庭影院版](https://github.com/Chalmo8888/guichao/releases/download/v1.0.0/guichao-cinema.mkv) | 2 分 10 秒 | HEVC，25 章，FLAC 立体声与 5.1 声道 |

## 制作

[镜头本](01_归潮/镜头本.md)　·　[三维与声音制作说明](发行/制作说明.md)　·　[交付检查](01_归潮/交付检查.md)　·　[片头核验](01_归潮/工作区/开场/核验.txt)

从建模、镜头到声音，按以下几处读源码就能走完一次制作过程。

- [港口与浮标](01_归潮/三维工程/port.py)和[海面](01_归潮/三维工程/ocean.py)建立场景。[摄影机](01_归潮/三维工程/film.py)安排运镜，[最终渲染](studio.py)与 [GLSL](01_归潮/三维工程/surface.glsl) 处理光照、水面和材质。
- [乐谱](01_归潮/三维工程/score.py)、[拟音与对白](sound.py)和[环绕声](surround.py)分别处理配乐、五段旁白和声场。
- [片头](01_归潮/三维工程/开场/prologue.py)单独制作。剪辑工程、时码表和 10 位母版对应 130 秒正片，需要完整版时另接前 12 秒。

## 还原工程

[下载本版源码](https://github.com/Chalmo8888/guichao/archive/refs/tags/v1.0.0.zip)并解压，在含有 `restore.py` 的目录运行下方命令。还原工具只用 Python 3.10 以上版本的标准库，大文件按需从 [GitHub Releases](https://github.com/Chalmo8888/guichao/releases/tag/v1.0.0) 下载并校验。

```shell
python restore.py edit
```

完成后用 Blender 5.2 打开 `01_归潮/三维工程/归潮 · 剪辑.blend`。执行 `python restore.py theater` 后，可在本地打开 `01_归潮/归潮 · 放映室.html`，切换画质、字幕和镜头。要拿到 10 位 ProRes 母版、早期版本及完整素材，请看[下载与还原](发行/下载与还原.md)。

## 声音署名

中文旁白由 ElevenLabs 合成，使用 Pangge 声线。部分音效取自 Oculus VR, LLC 的 [Oculus Audio Pack 01](https://developers.meta.com/vr/downloads/package/oculus-audio-pack-1/)，按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 使用，经过剪辑、变调、滤波和混音。转发时请保留[发布署名](01_归潮/发布署名.txt)。影片、工程与所用外部素材各自保留原有权利和许可。

另一部短片 [《碎海》](https://github.com/Chalmo8888/suihai) 讲的是一只碗从桌沿落地的时间里，一艘纸船的航程。
