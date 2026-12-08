#!/usr/bin/env python3
"""生成《PageIndex》封面：深色底 + 右侧文档树示意 + 左侧标题。

用法：
    python3 make-cover.py --out ../../../PageIndex/cover.jpg
"""
from __future__ import annotations

import argparse
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT = "/System/Library/Fonts/Hiragino Sans GB.ttc"
W, H = 1600, 900


def font(size: int, weight: int = 0) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT, size, index=weight)


def vgrad(size, top, bottom) -> Image.Image:
    w, h = size
    base = Image.new("RGB", (1, h))
    d = ImageDraw.Draw(base)
    for y in range(h):
        t = y / max(1, h - 1)
        d.point((0, y), tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    return base.resize((w, h), Image.BILINEAR)


def draw_tree(pane: Image.Image, origin, box_w, box_h, root_words):
    """在给定区域里画一棵三层的文档树。"""
    d = ImageDraw.Draw(pane, "RGBA")
    x0, y0 = origin
    cx = x0 + box_w // 2

    amber = (246, 178, 92)
    teal = (96, 196, 190)
    dim = (120, 138, 168)

    # 根节点
    root = (cx - 150, y0 + 40, cx + 150, y0 + 116)
    d.rounded_rectangle(root, radius=14, fill=(30, 40, 58, 235), outline=amber + (200,), width=2)
    d.text((cx, y0 + 78), root_words, font=font(28, 1), fill=(240, 244, 250), anchor="mm")

    level2 = 5
    gapx = box_w // (level2 + 1)
    nodes2 = []
    for i in range(level2):
        x = x0 + gapx * (i + 1)
        y = y0 + 250
        box = (x - 96, y, x + 96, y + 66)
        nodes2.append((box, x))
        d.line([(cx, root[3]), (x, y)], fill=dim + (150,), width=2)
        d.rounded_rectangle(box, radius=12, fill=(26, 35, 52, 235), outline=teal + (150,), width=2)
        d.text((x, y + 33), f"{i + 1}. 章节", font=font(20), fill=(198, 210, 228), anchor="mm")

    # 第三层只给中间两个节点长出子节点
    for idx in (1, 3):
        box, x = nodes2[idx]
        for j in range(3):
            y = y0 + 400 + j * 74
            child = (x - 78, y, x + 78, y + 52)
            d.line([(x, box[3]), (x, y)], fill=dim + (110,), width=2)
            d.rounded_rectangle(child, radius=10, fill=(22, 30, 46, 225), outline=dim + (120,), width=1)
            d.text((x, y + 26), "小节", font=font(17), fill=(150, 165, 190), anchor="mm")

    # 高亮一条“推理路径”
    box, x = nodes2[1]
    d.rounded_rectangle(box, radius=12, fill=(236, 168, 84, 70), outline=amber + (255,), width=3)
    d.line([(cx, root[3]), (x, box[1])], fill=amber + (255,), width=3)
    d.text((x, box[1] - 26), "推理选中", font=font(19, 1), fill=amber, anchor="mm")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="../../../PageIndex/cover.jpg")
    ap.add_argument("--quality", type=int, default=88)
    args = ap.parse_args()

    img = vgrad((W, H), (13, 18, 28), (26, 36, 52))

    # 右侧一层柔光，避免纯黑死板
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((820, -180, 1700, 760), fill=(60, 110, 140, 60))
    glow = glow.filter(ImageFilter.GaussianBlur(140))
    img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")

    # 右侧的树
    pane = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_tree(pane, (860, 150), 700, 700, "10-K 年报")
    img = Image.alpha_composite(img.convert("RGBA"), pane).convert("RGB")

    d = ImageDraw.Draw(img)
    # 左侧文案
    d.text((110, 210), "知识库  ·  RAG  ·  长文档", font=font(26), fill=(246, 178, 92))

    title_lines = ["PageIndex", "不用向量库，", "让模型翻目录"]
    y = 280
    d.text((108, y), title_lines[0], font=font(96, 1), fill=(248, 250, 253))
    y += 132
    d.text((108, y), title_lines[1], font=font(64, 1), fill=(248, 250, 253))
    y += 92
    d.text((108, y), title_lines[2], font=font(64, 1), fill=(248, 250, 253))

    d.text((110, 700), "树索引 + 推理式检索：为什么在长文档上反而更准", font=font(28), fill=(168, 184, 208))
    d.text((110, 760), "FinanceBench 98.7%  ·  无 embedding  ·  无分块", font=font(24), fill=(120, 138, 168))

    # 底部细线
    d.line([(110, 812), (1490, 812)], fill=(58, 72, 96), width=2)

    out = Path(args.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, "JPEG", quality=args.quality, optimize=True, progressive=True)
    print(f"{out} {out.stat().st_size} bytes")


if __name__ == "__main__":
    main()
