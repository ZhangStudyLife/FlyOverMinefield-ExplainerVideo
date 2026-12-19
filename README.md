# 飞跃雷区 · 全国冠军开源

杭州电子科技大学飞跃雷区三队 ｜ 89.4 秒 ｜ 1080 × 1920 ｜ 60 fps

## 导出视频

Windows 10/11 x64，Python 3.12，支持 OpenGL 3.3 和 4× MSAA 的显卡驱动。将 MinGW-w64 的 `gcc` 和带 libx264 的 `ffmpeg` 加入 PATH。中文使用 HarmonyOS Sans SC Bold 和 Regular，缺少时使用系统微软雅黑。

```powershell
git clone https://github.com/ZhangStudyLife/FlyOverMinefield-ExplainerVideo.git
cd FlyOverMinefield-ExplainerVideo
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r tools/requirements.txt
.venv\Scripts\python.exe tools/relay.py
```

输出到 `previews/Chase60fps.mp4`。仅检查分镜时，在最后一条命令后加 `--test`，预览图保存在 `cache/`。

## 重建模型（可选）

仓库已包含成片使用的 GLB。修改零件或建模代码后，在仓库根目录运行：

```powershell
.venv\Scripts\python.exe tools/relay_models.py
.venv\Scripts\python.exe tools/race_models.py
```
