# 飞跃雷区 · 规则与算法讲解视频

为[第 21 届全国大学生智能汽车竞赛飞跃雷区项目](https://github.com/ZhangStudyLife/HDUASC-SmartCar-21st-FlyOverMinefield)制作讲解视频。计划用 AI 辅助建模和三维渲染，先展示比赛场地与任务，再用俯视画面和轨迹动画解释无人机如何识别信标、车模如何规划路线并完成灭灯。

| 目录 | 内容 |
| --- | --- |
| [scripts/](scripts/) | 解说词、分镜脚本、字幕 |
| [assets/](assets/) | 可公开的图片、纹理、音频和实拍素材 |
| [models/](models/) | 车模、无人机、信标和场地模型，附建模提示词 |
| [scenes/](scenes/) | 镜头、灯光、动画和渲染工程 |
| [tools/](tools/) | 建模、动画生成与批量渲染脚本 |

## 素材管理

首次使用前运行 `git lfs install`。已克隆仓库可运行 `git lfs pull` 拉取大文件，跟踪格式见 [.gitattributes](.gitattributes)。临时渲染帧和预览片放在 `renders/`，缓存放在 `cache/`，这两个目录不提交。

分镜节奏参考《26年robocup国冠作品思路简介（一）》P1。参考视频仅供本地观看，仓库不包含原片。\n