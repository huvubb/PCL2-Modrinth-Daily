# -*- coding: utf-8 -*-
"""Modrinth 每日精选 - PCL2 主页 XAML 生成器
从 Modrinth API 拉取当日热门 Mod/资源包/光影，生成 PCL2 联网主页 XAML。
"""
import json, urllib.request, urllib.parse, html, os, sys
from datetime import datetime, timezone, timedelta

UA = "PCL2-ModrinthDailyHomepage/1.0 (contact: github issue)"
TZ8 = timezone(timedelta(hours=8))

CAT_ZH = {
    "adventure": "冒险", "cursed": "诅咒", "decoration": "装饰", "economy": "经济",
    "equipment": "装备", "food": "食物", "game-mechanics": "游戏机制", "gameplay": "玩法",
    "library": "库", "magic": "魔法", "mobs": "生物", "optimization": "优化",
    "storage": "存储", "technology": "科技", "transportation": "运输", "utility": "实用",
    "worldgen": "世界生成", "fabric": "Fabric", "forge": "Forge", "neoforge": "NeoForge",
    "quilt": "Quilt", "vanilla-like": "原版风格", "realistic": "写实", "fantasy": "幻想",
    "8x-": "低分辨率", "16x": "16x", "32x": "32x", "64x": "64x", "128x": "128x",
    "512x+": "高分辨率", "colored lighting": "彩色光照", "pbr": "PBR", "path tracing": "路径追踪",
    "cartoon": "卡通", "simplistic": "简约", "semi-realistic": "半写实", "traditional": "传统",
    "potato": "极速", "low": "低", "medium": "中", "high": "高", "cinematic": "电影级",
}

def fetch(index, ptype, limit):
    facets = urllib.parse.quote(json.dumps([["project_type:%s" % ptype]]), safe=":")
    url = "https://api.modrinth.com/v2/search?limit=%d&index=%s&facets=%s" % (limit, index, facets)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)["hits"]

def fmt_n(n):
    if n >= 1_000_000:
        v = n / 1_000_000
        return ("%dM" % v) if v >= 10 else ("%.1fM" % v)
    if n >= 1_000:
        v = n / 1_000
        return ("%dK" % v) if v >= 100 else ("%.1fK" % v)
    return str(n)

def esc(s):
    return html.escape(s, quote=True)

def cats_zh(cats, ptype):
    out = []
    for c in cats:
        z = CAT_ZH.get(c)
        if z and c not in ("fabric", "forge", "neoforge", "quilt"):
            out.append(z)
        elif c in ("fabric", "forge", "neoforge", "quilt"):
            out.append(CAT_ZH[c])
    return "/".join(out[:3]) if out else ptype

def item(hit, ptype_url):
    title = esc(hit["title"])
    author = esc(hit["author"])
    desc = esc(hit["description"][:72] + ("…" if len(hit["description"]) > 72 else ""))
    dl = fmt_n(hit["downloads"])
    cats = esc(cats_zh(hit.get("display_categories") or hit.get("categories") or [], ptype_url))
    icon = hit.get("icon_url") or ""
    if not icon or icon.lower().endswith(".webp"):
        fallback = {"mod": "Grass", "resourcepack": "GoldBlock", "shader": "RedstoneLampOn"}
        icon = "pack://application:,,,/images/Blocks/%s.png" % fallback.get(ptype_url, "Grass")
    url = "https://modrinth.com/%s/%s" % (ptype_url, hit["slug"])
    return ('        <local:MyListItem Margin="-5,2,-5,8" Type="Clickable" '
            'Logo="%s" Title="%s · %s" Info="%s | %s 次下载 | %s" '
            'EventType="打开网页" EventData="%s" ToolTip="点击打开 Modrinth 页面" />\n'
            % (esc(icon), title, author, desc, dl, cats, esc(url)))

def card(title, items, swap=True):
    head = ('<local:MyCard Title="%s" Margin="0,0,0,15" CanSwap="%s" IsSwapped="False">\n'
            '    <StackPanel Margin="25,40,23,15">\n' % (esc(title), "True" if swap else "False"))
    return head + "".join(items) + "    </StackPanel>\n</local:MyCard>\n"

def main(out_path):
    now = datetime.now(TZ8).strftime("%Y-%m-%d %H:%M")
    mods = fetch("downloads", "mod", 8)
    rps = fetch("downloads", "resourcepack", 6)
    shaders = fetch("downloads", "shader", 5)

    parts = []
    parts.append("<!-- Modrinth 每日精选 - 由 GitHub Action 每 6 小时自动生成，数据来源 api.modrinth.com -->\n")
    parts.append('<local:MyCard Title="Modrinth 每日精选" Margin="0,0,0,15" CanSwap="False">\n'
                 '    <StackPanel Margin="25,40,23,15">\n'
                 '        <TextBlock TextWrapping="Wrap" Margin="0,0,0,6" '
                 'Text="数据来自 Modrinth 下载量排行，每日自动更新。点击任意条目即可跳转对应页面下载。" />\n'
                 '        <local:MyHint Theme="Blue" Text="Modrinth 是国际主流的 Mod / 资源包 / 光影平台，访问需要网络环境支持。&#xA;更新时间：%s" />\n'
                 '        <TextBlock TextWrapping="Wrap" Margin="0,8,0,0" FontSize="11" Foreground="#888888" '
                 'Text="生成时间：%s（北京时间）| 数据源：api.modrinth.com downloads 榜" />\n'
                 '    </StackPanel>\n</local:MyCard>\n' % (now, now))

    parts.append(card("热门 Mod（当日趋势）", [item(h, "mod") for h in mods]))
    parts.append(card("热门资源包（当日趋势）", [item(h, "resourcepack") for h in rps]))
    parts.append(card("热门光影（当日趋势）", [item(h, "shader") for h in shaders]))

    parts.append('<local:MyCard Title="快捷入口" Margin="0,0,0,15" CanSwap="False">\n'
                 '    <StackPanel Margin="25,40,23,15">\n'
                 '        <Grid>\n'
                 '            <Grid.ColumnDefinitions>\n'
                 '                <ColumnDefinition Width="1*" />\n'
                 '                <ColumnDefinition Width="1*" />\n'
                 '                <ColumnDefinition Width="1*" />\n'
                 '            </Grid.ColumnDefinitions>\n'
                 '            <local:MyButton Grid.Column="0" Margin="0,0,8,0" Height="35" ColorType="Highlight" '
                 'Text="打开 Modrinth" EventType="打开网页" EventData="https://modrinth.com/" />\n'
                 '            <local:MyButton Grid.Column="1" Margin="0,0,8,0" Height="35" '
                 'Text="浏览 Mod" EventType="打开网页" EventData="https://modrinth.com/mods" />\n'
                 '            <local:MyButton Grid.Column="2" Height="35" '
                 'Text="浏览光影" EventType="打开网页" EventData="https://modrinth.com/shaders" />\n'
                 '        </Grid>\n'
                 '        <TextBlock TextWrapping="Wrap" Margin="0,10,0,0" FontSize="11" Foreground="#888888" '
                 'Text="主页投稿项目 | 若条目未显示图标或内容为空，可能是网络环境暂时无法访问 Modrinth，稍后重试即可" />\n'
                 '    </StackPanel>\n</local:MyCard>\n')

    xaml = "".join(parts)
    out_dir = os.path.dirname(out_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(out_path, "w", encoding="utf-8-sig") as f:
        f.write(xaml)
    print("OK:", out_path, len(xaml), "chars")
    print("mods:", [h["title"] for h in mods][:3], "...")

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else r"Z:\pcl\homepage\Custom.xaml"
    main(out)
