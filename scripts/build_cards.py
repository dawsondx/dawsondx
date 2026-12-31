#!/usr/bin/env python3
"""Build animated WebP previews from real project screenshots and embed them into 4 bespoke SVG cards."""

from __future__ import annotations

import argparse
import base64
import math
import os
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
SOURCE_DIR = ASSETS / "source"
ASSETS.mkdir(parents=True, exist_ok=True)
SOURCE_DIR.mkdir(parents=True, exist_ok=True)

RAW_BASE = Path(os.environ.get("PROFILE_RAW_BASE", str(ROOT / "raw-assets")))
RAW_REPOS = RAW_BASE / "repos"
RAW_DSH = RAW_BASE / "dsh-renders"
DOC2EXAM_DEFAULT_DIR = Path(
    os.environ.get("DOC2EXAM_SCREENSHOTS_DIR", str(SOURCE_DIR / "doc2exam-frames"))
)
RADAR_DEFAULT_DIR = Path(
    os.environ.get("RADAR_SCREENSHOTS_DIR", str(SOURCE_DIR / "radar-frames"))
)
CHECKUP_DEFAULT_DIR = Path(
    os.environ.get("CHECKUP_SCREENSHOTS_DIR", str(SOURCE_DIR / "checkup-frames"))
)

FONT_SANS = '-apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif'
FONT_MONO = 'ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace'
FONT_SERIF = 'Georgia, "Times New Roman", "Songti SC", serif'

# Local TTF fonts for crisp step caption pills inside the animated WebP
PIL_FONT_ZH = r"C:\Windows\Fonts\msyhbd.ttc"
PIL_FONT_MONO = r"C:\Windows\Fonts\consolab.ttf"

STAGE_W, STAGE_H = 576, 324


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def fit_screenshot(img_path: Path, bg_rgb: tuple[int, int, int], mode: str = "top_cover") -> Image.Image:
    im = Image.open(img_path).convert("RGB")
    sw, sh = im.size
    target_ratio = STAGE_W / STAGE_H
    src_ratio = sw / sh

    if mode == "contain":
        scale = min(STAGE_W / sw, STAGE_H / sh)
        nw, nh = int(round(sw * scale)), int(round(sh * scale))
        resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
        canvas = Image.new("RGB", (STAGE_W, STAGE_H), bg_rgb)
        canvas.paste(resized, ((STAGE_W - nw) // 2, (STAGE_H - nh) // 2))
        return canvas

    if mode == "paper_card":
        # Present wide/document sample inside a clean white paper sheet well above the 46px bottom scrim
        canvas = Image.new("RGBA", (STAGE_W, STAGE_H), (*bg_rgb, 255))
        draw = ImageDraw.Draw(canvas)
        pad_x, top_y, bottom_clearance = 26, 20, 56
        card_w = STAGE_W - pad_x * 2
        card_h = STAGE_H - top_y - bottom_clearance
        # Soft drop shadow
        draw.rounded_rectangle(
            [pad_x + 2, top_y + 4, pad_x + card_w + 2, top_y + card_h + 4],
            radius=10,
            fill=(0, 0, 0, 95),
        )
        # Crisp white Word paper surface with warm hairline border
        draw.rounded_rectangle(
            [pad_x, top_y, pad_x + card_w, top_y + card_h],
            radius=10,
            fill=(255, 255, 255, 255),
            outline=(232, 218, 206, 255),
            width=1,
        )
        inner_w = card_w - 24
        inner_h = card_h - 20
        scale = min(inner_w / sw, inner_h / sh)
        nw, nh = int(round(sw * scale)), int(round(sh * scale))
        resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
        px = pad_x + (card_w - nw) // 2
        py = top_y + (card_h - nh) // 2
        canvas.paste(resized, (px, py))
        return canvas.convert("RGB")

    # Gentle top-aligned cover (trims only bottom margin so topbar is never sliced)
    if src_ratio < target_ratio:
        scale = STAGE_W / sw
        nw = STAGE_W
        nh = int(round(sh * scale))
        resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
        crop_y = 0 if mode == "top_exact" else min(max(0, (nh - STAGE_H) // 5), max(0, nh - STAGE_H))
        return resized.crop((0, crop_y, STAGE_W, crop_y + STAGE_H))
    else:
        scale = STAGE_H / sh
        nw = int(round(sw * scale))
        nh = STAGE_H
        resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
        crop_x = max(0, (nw - STAGE_W) // 2)
        return resized.crop((crop_x, 0, crop_x + STAGE_W, STAGE_H))


def add_caption_overlay(base_img: Image.Image, step_idx: int, total: int, label: str, accent_hex: str, progress: float) -> Image.Image:
    """Overlay a subtle bottom gradient bar with step pill and smooth progress line."""
    img = base_img.convert("RGBA")
    overlay = Image.new("RGBA", (STAGE_W, STAGE_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Bottom scrim (only bottom 44px so UI stays completely unobstructed)
    scrim_h = 46
    for dy in range(scrim_h):
        alpha = int(195 * ((dy / scrim_h) ** 1.35))
        draw.line([(0, STAGE_H - scrim_h + dy), (STAGE_W, STAGE_H - scrim_h + dy)], fill=(10, 13, 20, alpha))

    # Accent RGB
    ah = accent_hex.lstrip("#")
    ar, ag, ab = int(ah[0:2], 16), int(ah[2:4], 16), int(ah[4:6], 16)

    # Step badge pill bottom-left
    f_mono = load_font(PIL_FONT_MONO, 12)
    f_zh = load_font(PIL_FONT_ZH, 13)
    tag = f"{step_idx + 1:02d}/{total:02d}"
    draw.rounded_rectangle([12, STAGE_H - 31, 56, STAGE_H - 11], radius=5, fill=(ar, ag, ab, 235))
    draw.text((19, STAGE_H - 28), tag, font=f_mono, fill=(255, 255, 255, 255))
    draw.text((64, STAGE_H - 29), label, font=f_zh, fill=(244, 246, 250, 245))

    # Step indicator dots bottom-right
    dot_y = STAGE_H - 21
    start_x = STAGE_W - 14 - total * 14
    for i in range(total):
        cx = start_x + i * 14
        if i == step_idx:
            draw.rounded_rectangle([cx - 5, dot_y - 3, cx + 5, dot_y + 3], radius=3, fill=(ar, ag, ab, 255))
        else:
            draw.ellipse([cx - 2.5, dot_y - 2.5, cx + 2.5, dot_y + 2.5], fill=(255, 255, 255, 105))

    # Thin progress bar along the very bottom edge
    bar_w = int(STAGE_W * max(0.0, min(1.0, progress)))
    draw.rectangle([0, STAGE_H - 3, STAGE_W, STAGE_H], fill=(255, 255, 255, 40))
    if bar_w > 0:
        draw.rectangle([0, STAGE_H - 3, bar_w, STAGE_H], fill=(ar, ag, ab, 240))

    return Image.alpha_composite(img, overlay).convert("RGB")


def ease_in_out(t: float) -> float:
    return 0.5 - 0.5 * math.cos(math.pi * t)


def make_animated_webp(
    slug: str,
    slides: list[tuple[Path, str, str]],
    bg_rgb: tuple[int, int, int],
    accent_hex: str,
    fps: int = 12,
    hold_sec: float = 2.0,
    trans_sec: float = 0.42,
    quality: int = 74,
) -> Path:
    """Create a smooth looping animated WebP with calm holds and eased slide-crossfade transitions."""
    prepared = [fit_screenshot(p, bg_rgb, mode) for p, _, mode in slides]
    n = len(prepared)
    hold_frames = max(1, int(round(hold_sec * fps)))
    trans_frames = max(1, int(round(trans_sec * fps)))
    out_webp = SOURCE_DIR / f"preview-{slug}.webp"

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        frame_idx = 0
        for i in range(n):
            cur = prepared[i]
            nxt = prepared[(i + 1) % n]
            cur_arr = np.asarray(cur, dtype=np.float32)
            nxt_arr = np.asarray(nxt, dtype=np.float32)
            label = slides[i][1]

            # Still hold frames (only tiny progress bar tick every few frames -> ultra compact WebP!)
            for hf in range(hold_frames):
                prog = (i + (hf / hold_frames) * 0.85) / n
                frame = add_caption_overlay(cur, i, n, label, accent_hex, prog)
                frame.save(tmp_path / f"f_{frame_idx:04d}.png")
                frame_idx += 1

            # Smooth eased crossfade + subtle 14px slide transition
            for tf in range(1, trans_frames + 1):
                t = ease_in_out(tf / (trans_frames + 1))
                shift_out = int(round(-14 * t))
                shift_in = int(round(14 * (1.0 - t)))

                # Shift via roll with edge clamping
                a = np.roll(cur_arr, shift_out, axis=1)
                if shift_out < 0:
                    a[:, shift_out:] = cur_arr[:, -1:]
                b = np.roll(nxt_arr, shift_in, axis=1)
                if shift_in > 0:
                    b[:, :shift_in] = nxt_arr[:, :1]

                blended = np.clip(a * (1.0 - t) + b * t, 0, 255).astype(np.uint8)
                blended_im = Image.fromarray(blended, mode="RGB")
                prog = (i + 0.85 + 0.15 * (tf / trans_frames)) / n
                show_idx = i if t < 0.5 else (i + 1) % n
                show_label = slides[show_idx][1]
                frame = add_caption_overlay(blended_im, show_idx, n, show_label, accent_hex, prog)
                frame.save(tmp_path / f"f_{frame_idx:04d}.png")
                frame_idx += 1

        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-framerate", str(fps),
            "-i", str(tmp_path / "f_%04d.png"),
            "-c:v", "libwebp_anim",
            "-loop", "0",
            "-q:v", str(quality),
            "-compression_level", "5",
            "-pix_fmt", "yuv420p",
            str(out_webp),
        ]
        subprocess.run(cmd, check=True)

    return out_webp


def ambient_dots(accent: str, light_dot: str, seed_offset: int) -> str:
    coords = [
        (522, 42, 1.3, -0.4), (558, 128, 0.9, -1.7), (534, 246, 1.4, -2.5),
        (574, 308, 1.0, -1.1), (1228, 54, 1.4, -0.9), (1264, 142, 1.0, -2.1),
        (1240, 238, 1.3, -1.5), (1272, 312, 1.1, -2.9), (586, 68, 0.9, -2.3),
        (1216, 294, 1.2, -0.6),
    ]
    out = []
    for i, (cx, cy, r, delay) in enumerate(coords):
        fill = accent if (i + seed_offset) % 3 == 0 else light_dot
        out.append(f'<circle class="st" style="animation-delay:{delay:.2f}s" cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"/>')
    return "".join(out)


def render_card_svg(spec: dict, webp_path: Path) -> str:
    b64 = base64.b64encode(webp_path.read_bytes()).decode("ascii")
    is_light_left = spec["left_theme"] == "light"

    left_bg = spec["left_bg"]
    right_bg = spec["right_bg"]
    accent = spec["accent"]
    accent_soft = spec["accent_soft"]
    title_color = spec["title_color"]
    sub_color = spec["sub_color"]
    en_color = spec["en_color"]
    eyebrow_color = spec["eyebrow_color"]

    # Bottom section: either metric trio OR pill chips
    bottom_svg = ""
    if spec["bottom_mode"] == "metrics":
        cols = spec["metrics"]
        parts = []
        xs = [44, 186, 326]
        for (val, unit), x in zip(cols, xs):
            parts.append(
                f'<text x="{x}" y="294" font-family=\'{FONT_SANS}\' font-size="30" font-weight="800" fill="{title_color}">{val}</text>'
                f'<text x="{x}" y="317" font-family=\'{FONT_MONO}\' font-size="13" fill="{sub_color}">{unit}</text>'
            )
        bottom_svg = "".join(parts)
    else:
        pills = spec["pills"]
        parts = []
        cx = 44
        for text, width in pills:
            bg = "rgba(255,255,255,0.06)" if not is_light_left else "rgba(15,23,42,0.05)"
            stroke = accent_soft
            txt_c = accent_soft if not is_light_left else title_color
            parts.append(
                f'<rect x="{cx}" y="280" width="{width}" height="32" rx="16" fill="{bg}" stroke="{stroke}" stroke-width="1.2"/>'
                f'<text x="{cx + width/2}" y="300.5" text-anchor="middle" font-family=\'{FONT_MONO}\' font-size="12" font-weight="600" letter-spacing="0.5" fill="{txt_c}">{text}</text>'
            )
            cx += width + 12
        bottom_svg = "".join(parts)

    # Subtle grid on dark left panels or hairline accent on light left panels
    left_decor = ""
    if not is_light_left:
        left_decor = f'<path d="M0 72H500M0 144H500M0 216H500M0 288H500M100 0V360M200 0V360M300 0V360M400 0V360" stroke="rgba(255,255,255,0.032)" stroke-width="1"/>'
    else:
        left_decor = (
            f'<circle cx="430" cy="54" r="3.2" fill="{accent}" opacity="0.28"/>'
            f'<circle cx="456" cy="78" r="2.2" fill="{accent}" opacity="0.20"/>'
            f'<circle cx="446" cy="108" r="1.8" fill="{accent}" opacity="0.16"/>'
        )

    # Subtitle line split support (1 or 2 lines)
    zh_lines = spec["zh_lines"]
    zh_svg = ""
    if len(zh_lines) == 1:
        zh_svg = f'<text x="44" y="198" font-family=\'{FONT_SANS}\' font-size="22" font-weight="700" fill="{title_color}">{zh_lines[0]}</text>'
        en_y = 232
    else:
        zh_svg = (
            f'<text x="44" y="192" font-family=\'{FONT_SANS}\' font-size="21" font-weight="700" fill="{title_color}">{zh_lines[0]}</text>'
            f'<text x="44" y="222" font-family=\'{FONT_SANS}\' font-size="21" font-weight="700" fill="{title_color}">{zh_lines[1]}</text>'
        )
        en_y = 254

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1300 360" width="1300" height="360" role="img" aria-labelledby="ct cd">
  <title id="ct">{spec["name"]}：{"".join(zh_lines)}</title>
  <desc id="cd">{spec["en_line"]}</desc>
  <style>
    @keyframes rec {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.28; }}
    }}
    .rec {{ animation: rec 1.4s ease-in-out infinite; }}
    @keyframes st {{
      0%, 100% {{ opacity: 0.16; }}
      50% {{ opacity: 0.85; }}
    }}
    .st {{ opacity: 0.16; animation: st 3.4s ease-in-out infinite; }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <clipPath id="card-clip"><rect width="1300" height="360" rx="20"/></clipPath>
    <clipPath id="win"><rect x="612" y="18" width="576" height="324" rx="12"/></clipPath>
    <radialGradient id="neb" cx="0.5" cy="0.52" r="0.62">
      <stop offset="0" stop-color="{accent}" stop-opacity="0.30"/>
      <stop offset="1" stop-color="{right_bg}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <g clip-path="url(#card-clip)">
    <!-- Left Panel -->
    <rect width="500" height="360" fill="{left_bg}"/>
    {left_decor}

    <!-- Right Cinema Stage -->
    <rect x="500" width="800" height="360" fill="{right_bg}"/>
    <rect x="500" width="800" height="360" fill="url(#neb)"/>
    {ambient_dots(accent, "#E5E7EB", spec["seed"])}

    <!-- Live Preview Indicator Pill -->
    <g transform="translate(520, 22)">
      <circle class="rec" cx="6" cy="6" r="3.6" fill="{accent}"/>
      <text x="16" y="10" font-family='{FONT_MONO}' font-size="10.5" font-weight="600" letter-spacing="1.2" fill="#9CA3AF">LIVE</text>
    </g>

    <!-- Framed Animated Real UI Viewport -->
    <rect x="608" y="14" width="584" height="332" rx="15" fill="none" stroke="{accent}" stroke-width="1.5" opacity="0.55"/>
    <image clip-path="url(#win)" x="612" y="18" width="576" height="324" preserveAspectRatio="xMidYMid slice" href="data:image/webp;base64,{b64}"/>

    <!-- Left Content Hierarchy -->
    <text x="44" y="54" font-family='{FONT_MONO}' font-size="12.5" font-weight="600" letter-spacing="1.6" fill="{eyebrow_color}">№ {spec["num"]}  ·  {spec["category"]}</text>

    <!-- Bespoke Vector Project Icon + Title -->
    <g transform="translate(44, 96)">
      {spec["icon_svg"]}
      <text x="64" y="34" font-family='{FONT_SANS}' font-size="{spec.get('name_size', 36)}" font-weight="800" letter-spacing="-0.6" fill="{title_color}">{spec["name"]}</text>
    </g>

    {zh_svg}
    <text x="44" y="{en_y}" font-family='{FONT_SERIF}' font-size="{spec.get('en_size', 15.5)}" font-style="italic" fill="{en_color}">{spec["en_line"]}</text>

    {bottom_svg}
  </g>
</svg>
'''


CARDS = [
    {
        "slug": "radar",
        "num": "01",
        "category": "AGENT SKILLS RADAR",
        "name": "dawson-skills-radar",
        "name_size": 28,
        "en_size": 14.5,
        "zh_lines": ["337 张开源 Skill 精选，", "网页逛目录，也能装进 AI 选型。"],
        "en_line": "Browse 337 curated skills online, or install to compare in chat.",
        "left_theme": "dark",
        "left_bg": "#0D1628",
        "right_bg": "#070C17",
        "accent": "#4C8DFF",
        "accent_soft": "#93C5FD",
        "title_color": "#F3F6FC",
        "sub_color": "#94A3B8",
        "en_color": "#8BA4C7",
        "eyebrow_color": "#60A5FA",
        "bottom_mode": "pills",
        "pills": [("337 SKILLS", 108), ("11 CATEGORIES", 136), ("WEB + CHAT", 112)],
        "seed": 1,
        "bg_rgb": (11, 18, 32),
        "icon_svg": '''
          <rect x="0" y="0" width="48" height="48" rx="12" fill="rgba(76,141,255,0.16)" stroke="#4C8DFF" stroke-width="1.6"/>
          <circle cx="24" cy="24" r="13" fill="none" stroke="#93C5FD" stroke-width="1.6"/>
          <polygon points="24,13 28.5,24 24,35 19.5,24" fill="#4C8DFF"/>
          <circle cx="24" cy="24" r="2.4" fill="#F0B429"/>
        ''',
        "slides": [
            (RADAR_DEFAULT_DIR / "hero-home.webp", "首页 · 场景搜索、双版安装入口与本周热度榜", "contain"),
            (RADAR_DEFAULT_DIR / "install-workbuddy.webp", "装进 AI · WorkBuddy / 通用版 ZIP 对话选型", "contain"),
            (RADAR_DEFAULT_DIR / "gallery.webp", "画廊视图 · 11 类交付物，原图与示意图清晰标注", "contain"),
            (RADAR_DEFAULT_DIR / "drawer.webp", "详情抽屉 · 效果预览、源码透视与安装指引", "contain"),
            (RADAR_DEFAULT_DIR / "dark.webp", "暗色纸墨模式 · D 键一键切换主题", "contain"),
        ],
    },
    {
        "slug": "checkup",
        "num": "02",
        "category": "SKILL DIAGNOSTICS",
        "name": "dawson-skill-checkup",
        "name_size": 28,
        "zh_lines": ["把臃肿的上下文，", "一键瘦身 84%。"],
        "en_line": "Audit hidden configs &amp; real usage, hand fixes back to AI.",
        "left_theme": "light",
        "left_bg": "#F7F3EA",
        "right_bg": "#15120E",
        "accent": "#0F5F58",
        "accent_soft": "#5FB3A3",
        "title_color": "#17130E",
        "sub_color": "#57503F",
        "en_color": "#0F5F58",
        "eyebrow_color": "#D9553A",
        "bottom_mode": "metrics",
        "metrics": [("-84%", "context tokens"), ("7", "AI tools scanned"), ("0", "dependencies")],
        "seed": 2,
        "bg_rgb": (21, 18, 14),
        "icon_svg": '''
          <rect x="0" y="0" width="48" height="48" rx="12" fill="#0F5F58"/>
          <path d="M12 25H18L21.5 16L26.5 32L30 25H36" fill="none" stroke="#FFFFFF" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
        ''',
        "slides": [
            (CHECKUP_DEFAULT_DIR / "screen-overview.png", "第 1 步 · 暖纸健康分仪表盘与膨胀源诊断", "top_exact"),
            (CHECKUP_DEFAULT_DIR / "screen-reenable.png", "第 2 步 · 隐藏关闭排查与一键恢复", "top_exact"),
            (CHECKUP_DEFAULT_DIR / "screen-triage.png", "第 3 步 · 逐项决策勾选与批量瘦身", "top_exact"),
            (CHECKUP_DEFAULT_DIR / "screen-handoff.png", "第 4 步 · 一键复制自然语言指令交回 AI", "top_exact"),
            (CHECKUP_DEFAULT_DIR / "screen-dark.png", "暗房墨色模式 · D 键圆形扩散一键切换", "top_exact"),
        ],
    },
    {
        "slug": "doc2exam",
        "num": "03",
        "category": "DETERMINISTIC AI",
        "name": "dawson-doc2exam",
        "name_size": 28,
        "zh_lines": ["制度文档进，可追溯的", "双版 Word 试卷出。"],
        "en_line": "Programmatic SourceBlock provenance + human review gate.",
        "left_theme": "dark",
        "left_bg": "#2A1216",
        "right_bg": "#13090B",
        "accent": "#E86A4A",
        "accent_soft": "#F2C97D",
        "title_color": "#FAF3EC",
        "sub_color": "#C9ADA7",
        "en_color": "#E2B49A",
        "eyebrow_color": "#F2A07B",
        "bottom_mode": "pills",
        "pills": [("3-STAGE FLOW", 124), ("SOURCEBLOCK", 122), ("BYOK + DEMO", 122)],
        "seed": 3,
        "bg_rgb": (20, 10, 12),
        "icon_svg": '''
          <rect x="0" y="0" width="48" height="48" rx="12" fill="rgba(232,106,74,0.18)" stroke="#E86A4A" stroke-width="1.6"/>
          <rect x="13" y="11" width="22" height="26" rx="3" fill="none" stroke="#F2C97D" stroke-width="1.8"/>
          <line x1="18" y1="18" x2="30" y2="18" stroke="#FAF3EC" stroke-width="1.8" stroke-linecap="round"/>
          <line x1="18" y1="24" x2="27" y2="24" stroke="#FAF3EC" stroke-width="1.8" stroke-linecap="round"/>
          <path d="M19 30L22 33L29 27" fill="none" stroke="#E86A4A" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
        ''',
        "slides": [
            (DOC2EXAM_DEFAULT_DIR / "01-prepare-final.png", "准备出卷 · 载入文档，支持一键出题或先审考点", "top_cover"),
            (DOC2EXAM_DEFAULT_DIR / "02-points-final.png", "先审考点 · 勾选候选考点，随时展开对照原文", "top_cover"),
            (DOC2EXAM_DEFAULT_DIR / "03-review-final.png", "人工复核门禁 · 逐题对照 SourceBlock 原文定稿", "top_cover"),
            (DOC2EXAM_DEFAULT_DIR / "04-export-final.png", "双版交付 · 复核全过，一键导出题目版与答案版", "top_cover"),
            (DOC2EXAM_DEFAULT_DIR / "05-word-answer.png", "成卷样张 · 答案版自带解析、段落出处与原文", "paper_card"),
        ],
    },
    {
        "slug": "dsh",
        "num": "04",
        "category": "DEEPSEEK HARNESS ECOSYSTEM",
        "name": "DSH Plugins",
        "name_size": 35,
        "zh_lines": ["四款零构建实用插件，", "补齐 DSH 工作流最后一公里。"],
        "en_line": "Token heatmap, report export, auto-open &amp; custom branding.",
        "left_theme": "light",
        "left_bg": "#ECEFFA",
        "right_bg": "#0B0F1C",
        "accent": "#4D6BFE",
        "accent_soft": "#818CF8",
        "title_color": "#111827",
        "sub_color": "#4B5563",
        "en_color": "#3B52D9",
        "eyebrow_color": "#435EE8",
        "bottom_mode": "metrics",
        "metrics": [("4", "open plugins"), ("npm", "1-line install"), ("0", "build steps")],
        "seed": 4,
        "bg_rgb": (11, 15, 28),
        "icon_svg": '''
          <rect x="0" y="0" width="48" height="48" rx="12" fill="#4D6BFE"/>
          <rect x="12" y="12" width="10" height="10" rx="2.5" fill="#FFFFFF"/>
          <rect x="26" y="12" width="10" height="10" rx="2.5" fill="rgba(255,255,255,0.55)"/>
          <rect x="12" y="26" width="10" height="10" rx="2.5" fill="rgba(255,255,255,0.55)"/>
          <rect x="26" y="26" width="10" height="10" rx="2.5" fill="#F0B429"/>
        ''',
        "slides": [
            (RAW_DSH / "01-token-data.png", "dsh-token-data · 每日用量热力图与供应商余额", "contain"),
            (RAW_DSH / "02-doc-share.png", "dsh-doc-share · 对话重排报告，导出 PNG/HTML/PDF", "contain"),
            (RAW_DSH / "03-web-open.png", "dsh-web-open · 启动就绪自动打印链接并开页", "contain"),
            (RAW_DSH / "04-custom-logo.png", "dsh-custom-logo · 上传两张图替换全套品牌标识", "contain"),
        ],
    },
]


def parse_args() -> argparse.Namespace:
    slugs = [c["slug"] for c in CARDS]
    parser = argparse.ArgumentParser(
        description="Build animated WebP previews and embed them into GitHub profile SVG cards."
    )
    parser.add_argument(
        "--only",
        choices=slugs,
        help="Rebuild only a single card by slug without touching the other cards.",
    )
    parser.add_argument(
        "--radar-dir",
        type=Path,
        default=None,
        help="Directory containing dawson-skills-radar 5-frame WebP screenshots (overrides RADAR_SCREENSHOTS_DIR).",
    )
    parser.add_argument(
        "--checkup-dir",
        type=Path,
        default=None,
        help="Directory containing dawson-skill-checkup 5-frame PNG screenshots (overrides CHECKUP_SCREENSHOTS_DIR).",
    )
    parser.add_argument(
        "--doc2exam-dir",
        type=Path,
        default=None,
        help="Directory containing dawson-doc2exam 5-frame PNG screenshots (overrides DOC2EXAM_SCREENSHOTS_DIR).",
    )
    parser.add_argument(
        "--reuse-webp",
        action="store_true",
        help="Reuse existing assets/source/preview-<slug>.webp without rebuilding animated WebP frames.",
    )
    parser.add_argument(
        "--quality",
        type=int,
        default=74,
        help="WebP encoding quality (default: 74).",
    )
    parser.add_argument(
        "--fps",
        type=int,
        default=12,
        help="Animated WebP frame rate (default: 12).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    targets = [c for c in CARDS if args.only is None or c["slug"] == args.only]
    for spec in targets:
        slides = spec["slides"]
        if spec["slug"] == "radar" and args.radar_dir is not None:
            src_dir = args.radar_dir.resolve()
            slides = [(src_dir / p.name, label, mode) for p, label, mode in slides]
        elif spec["slug"] == "checkup" and args.checkup_dir is not None:
            src_dir = args.checkup_dir.resolve()
            slides = [(src_dir / p.name, label, mode) for p, label, mode in slides]
        elif spec["slug"] == "doc2exam" and args.doc2exam_dir is not None:
            src_dir = args.doc2exam_dir.resolve()
            slides = [(src_dir / p.name, label, mode) for p, label, mode in slides]
        if args.reuse_webp:
            webp = SOURCE_DIR / f"preview-{spec['slug']}.webp"
            if not webp.exists():
                raise FileNotFoundError(f"Expected existing WebP preview at {webp}")
        else:
            webp = make_animated_webp(
                slug=spec["slug"],
                slides=slides,
                bg_rgb=spec["bg_rgb"],
                accent_hex=spec["accent"],
                fps=args.fps,
                quality=args.quality,
            )
        svg_text = render_card_svg(spec, webp)
        out_svg = ASSETS / f"card-{spec['slug']}.svg"
        out_svg.write_text(svg_text, encoding="utf-8")
        print(
            f"Built {out_svg.name}: webp={webp.stat().st_size / 1024:.1f} KB, "
            f"svg={out_svg.stat().st_size / 1024:.1f} KB"
        )


if __name__ == "__main__":
    main()
