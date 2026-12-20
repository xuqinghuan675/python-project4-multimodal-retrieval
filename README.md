# 图文检索最终项目

本项目使用课程提供的图文编码模型和十组演示数据，实现文字找图片、图片找文字与相似度图。图像编码参考第一项目，按照课程步骤实现文字编码和图文匹配。

## 安装与运行

模型文件使用 Git 大文件存储。克隆仓库前请安装 Git LFS；也可以将课程附件中的 `openclip.npz` 复制到项目目录。

在本目录安装网页所需依赖：

```bash
python -m pip install -r web_requirements.txt
```

双击 `启动网页.cmd`，等待模型和图库加载完成，然后在浏览器打开 `http://127.0.0.1:8000`。关闭启动窗口即可停止网页服务。首次加载需要一定时间。

文字检索可以输入 `a panda`；图片检索可选择 `demo_data/images` 中的任意图片。网页展示最接近的五条结果和十条图库记录的相似度。相似度是用于排序的分数，不是概率。

## 课程检查

```bash
python -B test.py --check
python -B test.py --text "a panda"
python -B test.py --image "demo_data/images/n24_017ea726-ccc3-5ace-840d-11dac408bbea.jpg"
```

`--check` 对照教师参考检查图像与文本特征，并检查十组示例；本次十组均通过。示例图库只有十组，根目录的原始数据表有 20,000 行，但本包没有提供完整图库图片和特征，十组结果不能当作全数据集准确率。

## 文件

- `image_encoder.py`、`text_encoder.py`、`clip.py` 是课程要求的编码和匹配实现。
- `test.py` 是课程提供的命令行检查与交互入口。
- `web_app.py`、`web/index.html` 实现网页检索和结果展示。
- `openclip.npz` 与 `demo_data` 是课程提供的模型和演示数据，需要保留在原位置。
